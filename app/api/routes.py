import os
from typing import List, Optional
from fastapi import APIRouter, HTTPException, BackgroundTasks
from app.api.models import (
    AudioFileResponse,
    AudioFileUpdate,
    WorkInfoResponse,
    ProcessResponse,
    ConfigUpdate,
)
from app.core.database import db
from app.core.audio_tagger import AudioTagger
from app.core.dlsite_scraper import DLsiteScraper
from app.core.translator import Translator
from app.core.config import settings

router = APIRouter()
scraper = DLsiteScraper()
translator = Translator()


@router.get("/files", response_model=List[AudioFileResponse])
async def get_files():
    files = db.get_all_files()
    return files


@router.get("/files/{file_id}", response_model=AudioFileResponse)
async def get_file(file_id: str):
    file_record = db.get_file_by_id(file_id)
    if not file_record:
        raise HTTPException(status_code=404, detail="File not found")
    return file_record


@router.put("/files/{file_id}", response_model=AudioFileResponse)
async def update_file(file_id: str, update: AudioFileUpdate):
    file_record = db.get_file_by_id(file_id)
    if not file_record:
        raise HTTPException(status_code=404, detail="File not found")

    update_data = update.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(file_record, key, value)

    db.add_or_update_file(
        file_id=file_id,
        filepath=file_record.filepath,
        filename=file_record.filename,
        **{
            k: v
            for k, v in file_record.__dict__.items()
            if k not in ["_sa_instance_state", "id", "filepath", "filename"]
        },
    )

    AudioTagger.write_tags(
        filepath=file_record.filepath,
        title=update.translated_title or file_record.translated_title,
        artist=update.artist or file_record.artist,
        album=update.album or file_record.album,
    )

    return db.get_file_by_id(file_id)


@router.delete("/files/{file_id}")
async def delete_file(file_id: str):
    file_record = db.get_file_by_id(file_id)
    if not file_record:
        raise HTTPException(status_code=404, detail="File not found")

    db.delete_file(file_id)
    return {"success": True, "message": "File record deleted"}


@router.get("/dlsite/{rj_code}", response_model=WorkInfoResponse)
async def get_dlsite_info(rj_code: str):
    info = await scraper.fetch_work_info(rj_code)
    if not info:
        raise HTTPException(status_code=404, detail="Work not found on DLsite")
    return info


@router.post("/process/{file_id}", response_model=ProcessResponse)
async def process_file(file_id: str, background_tasks: BackgroundTasks):
    file_record = db.get_file_by_id(file_id)
    if not file_record:
        raise HTTPException(status_code=404, detail="File not found")

    background_tasks.add_task(_process_file_task, file_id)

    return ProcessResponse(success=True, message="Processing started", file_id=file_id)


async def _process_file_task(file_id: str):
    file_record = db.get_file_by_id(file_id)
    if not file_record:
        return

    try:
        rj_code = scraper.extract_rj_code(file_record.filename)

        if not rj_code:
            db.add_or_update_file(
                file_id=file_id,
                filepath=file_record.filepath,
                filename=file_record.filename,
                error="No RJ code found in filename",
            )
            return

        work_info = await scraper.fetch_work_info(rj_code)

        if not work_info:
            db.add_or_update_file(
                file_id=file_id,
                filepath=file_record.filepath,
                filename=file_record.filename,
                rj_code=rj_code,
                error="Failed to fetch info from DLsite",
            )
            return

        original_title = work_info.get("title", "")
        cv_list = work_info.get("cv_list", [])
        circle = work_info.get("circle", "")

        artist = ", ".join(cv_list) if cv_list else circle

        translated_title = None
        if settings.translation_enabled and original_title:
            translated_title = await translator.translate(original_title)

        db.add_or_update_file(
            file_id=file_id,
            filepath=file_record.filepath,
            filename=file_record.filename,
            rj_code=rj_code,
            original_title=original_title,
            translated_title=translated_title or original_title,
            artist=artist,
            album=original_title,
            cv_list=", ".join(cv_list) if cv_list else None,
            circle=circle,
            has_metadata=True,
            processed=True,
        )

        AudioTagger.write_tags(
            filepath=file_record.filepath,
            title=translated_title or original_title,
            artist=artist,
            album=original_title,
            comment=rj_code,
        )

    except Exception as e:
        db.add_or_update_file(
            file_id=file_id,
            filepath=file_record.filepath,
            filename=file_record.filename,
            error=str(e),
        )


@router.post("/scan")
async def scan_files(background_tasks: BackgroundTasks):
    audio_dir = settings.audio_dir
    processed = 0

    for root, dirs, files in os.walk(audio_dir):
        for filename in files:
            filepath = os.path.join(root, filename)
            if AudioTagger.is_supported(filepath):
                import hashlib

                file_id = hashlib.md5(filepath.encode()).hexdigest()

                existing = db.get_file_by_id(file_id)
                if not existing:
                    db.add_or_update_file(
                        file_id=file_id, filepath=filepath, filename=filename
                    )
                    background_tasks.add_task(_process_file_task, file_id)
                    processed += 1

    return {
        "success": True,
        "message": f"Scanning {processed} files",
        "count": processed,
    }


@router.get("/config")
async def get_config():
    return {
        "translation_enabled": settings.translation_enabled,
        "translation_api_url": settings.translation_api_url,
        "translation_model": settings.translation_model,
        "translation_prompt": settings.translation_prompt,
        "watcher_enabled": settings.watcher_enabled,
        "watcher_interval": settings.watcher_interval,
        "audio_dir": settings.audio_dir,
        "supported_formats": settings.supported_formats,
    }


@router.put("/config")
async def update_config(update: ConfigUpdate):
    import yaml

    config_path = settings.config_path

    with open(config_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    if update.translation_enabled is not None:
        config["translation"]["enabled"] = update.translation_enabled
    if update.translation_api_url is not None:
        config["translation"]["api_url"] = update.translation_api_url
    if update.translation_api_key is not None:
        config["translation"]["api_key"] = update.translation_api_key
    if update.translation_model is not None:
        config["translation"]["model"] = update.translation_model
    if update.translation_prompt is not None:
        config["translation"]["prompt"] = update.translation_prompt
    if update.watcher_enabled is not None:
        config["watcher"]["enabled"] = update.watcher_enabled
    if update.watcher_interval is not None:
        config["watcher"]["interval"] = update.watcher_interval

    with open(config_path, "w", encoding="utf-8") as f:
        yaml.dump(config, f, allow_unicode=True)

    settings.reload()
    translator.reload_config()

    return {"success": True, "message": "Config updated"}
