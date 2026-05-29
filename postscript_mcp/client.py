"""Postscript API client wrapper."""

import os
from typing import Any, Optional

import httpx

POSTSCRIPT_API_BASE_DEFAULT = "https://api.postscript.io/api/v2"


class PostscriptAPIError(Exception):
    """Raised when the Postscript API returns an error."""

    def __init__(self, status_code: int, message: str):
        self.status_code = status_code
        self.message = message
        super().__init__(f"Postscript API error ({status_code}): {message}")


class PostscriptClient:
    """Async client for the Postscript REST API v2."""

    def __init__(self, api_key: Optional[str] = None, api_base: Optional[str] = None):
        self.api_key = api_key or os.environ.get("POSTSCRIPT_API_KEY")
        if not self.api_key:
            raise ValueError("POSTSCRIPT_API_KEY environment variable is required")
        self.api_base = api_base or os.environ.get("POSTSCRIPT_API_BASE", POSTSCRIPT_API_BASE_DEFAULT)
        self._client = httpx.AsyncClient(
            base_url=self.api_base,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            timeout=30.0,
        )

    async def close(self) -> None:
        """Close the HTTP client."""
        await self._client.aclose()

    async def _request(self, method: str, path: str, **kwargs: Any) -> dict:
        """Make an async request to the Postscript API."""
        response = await self._client.request(method, path, **kwargs)
        if response.status_code == 429:
            raise PostscriptAPIError(
                429,
                "rate limited, Postscript has per-account RPM limits, retry with backoff",
            )
        if response.status_code >= 400:
            error_message = response.text or "Unknown error"
            raise PostscriptAPIError(response.status_code, error_message)
        return response.json()

    async def get_subscribers(self, limit: int = 50) -> dict:
        """List SMS subscribers."""
        return await self._request("GET", "/subscribers", params={"limit": limit})

    async def get_keywords(self) -> dict:
        """Get all opt-in keywords."""
        return await self._request("GET", "/keywords")

    async def create_subscriber(
        self,
        phone_number: str,
        keyword_id: str,
        properties: Optional[dict] = None,
    ) -> dict:
        """Add a new subscriber with proper TCPA/CTIA consent."""
        payload: dict = {
            "phone_number": phone_number,
            "keyword_id": keyword_id,
        }
        if properties:
            payload["properties"] = properties
        return await self._request("POST", "/subscribers", json=payload)

    async def get_campaigns(self, limit: int = 25) -> dict:
        """List SMS marketing campaigns."""
        return await self._request("GET", "/campaigns", params={"limit": limit})

    async def get_segments(self) -> dict:
        """Get audience segments with subscriber counts."""
        return await self._request("GET", "/segments")
