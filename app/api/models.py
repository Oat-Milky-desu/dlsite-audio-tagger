from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class AudioFileResponse(BaseModel):
    id: str
    filepath: str
    filename: str
    rj_code: Optional[str]
    original_title: Optional[str]
    translated_title: Optional[str]
    artist: Optional[str]
    album: Optional[str]
    cv_list: Optional[str]
    circle: Optional[str]
    has_metadata: bool
    processed: bool
    error: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AudioFileUpdate(BaseModel):
    translated_title: Optional[str] = None
    artist: Optional[str] = None
    album: Optional[str] = None
    original_title: Optional[str] = None


class WorkInfoResponse(BaseModel):
    rj_code: str
    title: Optional[str]
    cv_list: List[str]
    circle: Optional[str]
    release_date: Optional[str]
    description: Optional[str]


class ProcessResponse(BaseModel):
    success: bool
    message: str
    file_id: Optional[str]


class ConfigUpdate(BaseModel):
    translation_enabled: Optional[bool] = None
    translation_api_url: Optional[str] = None
    translation_api_key: Optional[str] = None
    translation_model: Optional[str] = None
    translation_prompt: Optional[str] = None
    watcher_enabled: Optional[bool] = None
    watcher_interval: Optional[int] = None
