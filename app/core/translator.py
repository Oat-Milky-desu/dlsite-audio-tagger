import asyncio
import aiohttp
from typing import Optional
from app.core.config import settings


class Translator:
    def __init__(self):
        self.enabled = settings.translation_enabled
        self.api_url = settings.translation_api_url
        self.api_key = settings.translation_api_key
        self.model = settings.translation_model
        self.prompt = settings.translation_prompt

    async def translate(self, text: str) -> Optional[str]:
        if not self.enabled or not self.api_url or not self.api_key:
            return None

        if not text or not text.strip():
            return None

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        }

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": "你是一个翻译助手，请将日文翻译成中文。只返回翻译结果，不要解释。",
                },
                {"role": "user", "content": f"{self.prompt}{text}"},
            ],
            "temperature": 0.3,
            "max_tokens": 200,
        }

        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    self.api_url,
                    headers=headers,
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=30),
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        if "choices" in data and len(data["choices"]) > 0:
                            translated = data["choices"][0]["message"][
                                "content"
                            ].strip()
                            return translated
                    return None
        except Exception:
            return None

    def reload_config(self):
        settings.reload()
        self.enabled = settings.translation_enabled
        self.api_url = settings.translation_api_url
        self.api_key = settings.translation_api_key
        self.model = settings.translation_model
        self.prompt = settings.translation_prompt
