import os
from typing import Optional, Dict
from mutagen.mp3 import MP3
from mutagen.flac import FLAC
from mutagen.mp4 import MP4
from mutagen.oggvorbis import OggVorbis
from mutagen.wave import WAVE
from mutagen.asf import ASF


class AudioTagger:
    SUPPORTED_FORMATS = {
        ".mp3": MP3,
        ".flac": FLAC,
        ".m4a": MP4,
        ".mp4": MP4,
        ".ogg": OggVorbis,
        ".wav": WAVE,
        ".wma": ASF,
        ".aac": MP4,
    }

    @classmethod
    def is_supported(cls, filepath: str) -> bool:
        ext = os.path.splitext(filepath)[1].lower()
        return ext in cls.SUPPORTED_FORMATS

    @classmethod
    def read_tags(cls, filepath: str) -> Optional[Dict]:
        if not cls.is_supported(filepath):
            return None

        try:
            ext = os.path.splitext(filepath)[1].lower()
            audio = cls.SUPPORTED_FORMATS[ext](filepath)

            tags = {
                "filepath": filepath,
                "filename": os.path.basename(filepath),
                "format": ext,
                "title": None,
                "artist": None,
                "album": None,
                "comment": None,
            }

            if ext == ".mp3":
                tags["title"] = audio.get("TIT2", [None])[0]
                tags["artist"] = audio.get("TPE1", [None])[0]
                tags["album"] = audio.get("TALB", [None])[0]
                tags["comment"] = audio.get("COMM::eng", [None])[0]
            elif ext == ".flac":
                tags["title"] = audio.get("TITLE", [None])[0]
                tags["artist"] = audio.get("ARTIST", [None])[0]
                tags["album"] = audio.get("ALBUM", [None])[0]
                tags["comment"] = audio.get("COMMENT", [None])[0]
            elif ext in [".m4a", ".mp4", ".aac"]:
                tags["title"] = audio.get("\xa9nam", [None])[0]
                tags["artist"] = audio.get("\xa9ART", [None])[0]
                tags["album"] = audio.get("\xa9alb", [None])[0]
                tags["comment"] = audio.get("\xa9cmt", [None])[0]
            elif ext == ".ogg":
                tags["title"] = audio.get("TITLE", [None])[0]
                tags["artist"] = audio.get("ARTIST", [None])[0]
                tags["album"] = audio.get("ALBUM", [None])[0]
                tags["comment"] = audio.get("COMMENT", [None])[0]
            elif ext == ".wav":
                pass
            elif ext == ".wma":
                tags["title"] = audio.get("Title", [None])[0]
                tags["artist"] = audio.get("Author", [None])[0]
                tags["album"] = audio.get("WM/AlbumTitle", [None])[0]

            for key in tags:
                if tags[key] and isinstance(tags[key], bytes):
                    tags[key] = tags[key].decode("utf-8", errors="ignore")

            return tags
        except Exception:
            return None

    @classmethod
    def write_tags(
        cls,
        filepath: str,
        title: str = None,
        artist: str = None,
        album: str = None,
        comment: str = None,
    ) -> bool:
        if not cls.is_supported(filepath):
            return False

        try:
            ext = os.path.splitext(filepath)[1].lower()
            audio = cls.SUPPORTED_FORMATS[ext](filepath)

            if ext == ".mp3":
                from mutagen.mp3 import EasyMP3

                audio = EasyMP3(filepath)
                if title:
                    audio["title"] = title
                if artist:
                    audio["artist"] = artist
                if album:
                    audio["album"] = album
                if comment:
                    audio["comment"] = comment
            elif ext == ".flac":
                if title:
                    audio["TITLE"] = title
                if artist:
                    audio["ARTIST"] = artist
                if album:
                    audio["ALBUM"] = album
                if comment:
                    audio["COMMENT"] = comment
            elif ext in [".m4a", ".mp4", ".aac"]:
                if title:
                    audio["\xa9nam"] = title
                if artist:
                    audio["\xa9ART"] = artist
                if album:
                    audio["\xa9alb"] = album
                if comment:
                    audio["\xa9cmt"] = comment
            elif ext == ".ogg":
                if title:
                    audio["TITLE"] = title
                if artist:
                    audio["ARTIST"] = artist
                if album:
                    audio["ALBUM"] = album
                if comment:
                    audio["COMMENT"] = comment
            elif ext == ".wav":
                pass
            elif ext == ".wma":
                if title:
                    audio["Title"] = title
                if artist:
                    audio["Author"] = artist
                if album:
                    audio["WM/AlbumTitle"] = album

            audio.save()
            return True
        except Exception:
            return False
