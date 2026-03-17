from typing import Any, Dict, Optional

import httpx

from ..core.config import get_settings


class FootballAPIClient:
    def __init__(self, timeout: float = 10.0) -> None:
        settings = get_settings()
        self._base_url = "https://free-api-live-football-data.p.rapidapi.com"
        self._headers = {
            "Content-Type": "application/json",
            "x-rapidapi-key": settings.rapidapi_key,
            "x-rapidapi-host": settings.rapidapi_host,
        }
        self._timeout = timeout

    async def _get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        url = f"{self._base_url}{path}"
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            response = await client.get(url, headers=self._headers, params=params)
            response.raise_for_status()
            return response.json()

    async def search_players(self, query: str) -> Dict[str, Any]:
        return await self._get("/football-players-search", params={"search": query})

