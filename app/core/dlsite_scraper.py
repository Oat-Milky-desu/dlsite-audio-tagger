import re
import asyncio
import aiohttp
from typing import Optional, Dict, List
from bs4 import BeautifulSoup


class DLsiteScraper:
    BASE_URL = "https://www.dlsite.com/maniax/work/=/product_id"

    def __init__(self):
        self.session: Optional[aiohttp.ClientSession] = None
        self.timeout = aiohttp.ClientTimeout(total=30)

    async def _get_session(self) -> aiohttp.ClientSession:
        if self.session is None or self.session.closed:
            self.session = aiohttp.ClientSession(timeout=self.timeout)
        return self.session

    def extract_rj_code(self, filename: str) -> Optional[str]:
        patterns = [
            r"RJ\d{6,8}",
            r"RJ\d+",
        ]

        for pattern in patterns:
            match = re.search(pattern, filename, re.IGNORECASE)
            if match:
                return match.group(0).upper()
        return None

    async def fetch_work_info(self, rj_code: str) -> Optional[Dict]:
        url = f"{self.BASE_URL}/{rj_code}.html"

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }

        try:
            session = await self._get_session()
            async with session.get(url, headers=headers) as response:
                if response.status != 200:
                    return None

                html = await response.text()
                return self._parse_work_page(html, rj_code)
        except Exception:
            return None

    def _parse_work_page(self, html: str, rj_code: str) -> Optional[Dict]:
        soup = BeautifulSoup(html, "html.parser")

        info = {
            "rj_code": rj_code,
            "title": None,
            "cv_list": [],
            "circle": None,
            "release_date": None,
            "description": None,
        }

        title_tag = soup.find("h1", {"id": "work_name"})
        if title_tag:
            info["title"] = title_tag.get_text(strip=True)

        if not info["title"]:
            title_tag = soup.find("span", {"itemprop": "name"})
            if title_tag:
                info["title"] = title_tag.get_text(strip=True)

        cv_table = soup.find("th", string=re.compile(r"声優|CV", re.I))
        if cv_table:
            cv_td = cv_table.find_next("td")
            if cv_td:
                cv_links = cv_td.find_all("a")
                info["cv_list"] = [
                    a.get_text(strip=True) for a in cv_links if a.get_text(strip=True)
                ]

        circle_tag = soup.find("a", {"href": re.compile(r"/circle/profile/")})
        if circle_tag:
            info["circle"] = circle_tag.get_text(strip=True)

        if not info["circle"]:
            circle_span = soup.find("span", {"class": "maker_name"})
            if circle_span:
                info["circle"] = circle_span.get_text(strip=True)

        return info if info["title"] else None

    async def close(self):
        if self.session and not self.session.closed:
            await self.session.close()
