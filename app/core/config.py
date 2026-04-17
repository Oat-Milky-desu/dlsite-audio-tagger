import os
import yaml
from typing import List
from pydantic_settings import BaseSettings


class Config:
    def __init__(self, config_path: str = None):
        if config_path is None:
            config_path = os.getenv("CONFIG_PATH", "/app/config/config.yaml")

        self.config_path = config_path
        self._load_config()

    def _load_config(self):
        with open(self.config_path, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)

        self.translation_enabled = config.get("translation", {}).get("enabled", True)
        self.translation_api_url = config.get("translation", {}).get("api_url", "")
        self.translation_api_key = config.get("translation", {}).get("api_key", "")
        self.translation_model = config.get("translation", {}).get(
            "model", "gpt-3.5-turbo"
        )
        self.translation_prompt = config.get("translation", {}).get(
            "prompt", "将以下日文标题翻译成中文："
        )

        self.watcher_enabled = config.get("watcher", {}).get("enabled", True)
        self.watcher_interval = config.get("watcher", {}).get("interval", 5)

        self.audio_dir = config.get("audio_dir", "/app/data/audio")
        self.supported_formats = config.get(
            "supported_formats", [".mp3", ".flac", ".m4a", ".wav"]
        )

    def reload(self):
        self._load_config()


settings = Config()
