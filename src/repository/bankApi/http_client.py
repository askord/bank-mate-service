from __future__ import annotations

import asyncio
import httpx
from typing import Any, Dict, Optional

from .errors import BankApiUnavailable, BankApiRateLimited

_DEFAULT_TIMEOUT = 10.0
_STATUS_RETRY = {502, 503, 504}

def _parse_retry_after(value: Optional[str]) -> Optional[float]:
    if not value:
        return None
    try:
        return float(value)
    except ValueError:
        return None

class AsyncHttpClient:
    def __init__(self, timeout: float = _DEFAULT_TIMEOUT, max_retries: int = 2, backoff_base: float = 0.3):
        self._timeout = timeout
        self._max_retries = max_retries
        self._backoff_base = backoff_base
        self._client = httpx.AsyncClient(timeout=timeout)

    async def aclose(self) -> None:
        await self._client.aclose()

    async def __aenter__(self) -> "AsyncHttpClient":
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        await self.aclose()

    async def get(
        self,
        url: str,
        *,
        headers: Dict[str, str] | None = None,
        params: Dict[str, Any] | None = None,
        timeout: Optional[float] = None,
    ) -> httpx.Response:
        return await self._request("GET", url, headers=headers, params=params, timeout=timeout)

    async def post(
        self,
        url: str,
        *,
        json: Any | None = None,            # <-- JSON-пейлоады
        headers: Dict[str, str] | None = None,
        params: Dict[str, Any] | None = None,
        timeout: Optional[float] = None,
    ) -> httpx.Response:
        return await self._request("POST", url, headers=headers, params=params, json=json, timeout=timeout)

    async def _request(
        self,
        method: str,
        url: str,
        *,
        headers: Dict[str, str] | None,
        params: Dict[str, Any] | None,
        json: Any | None = None,
        timeout: Optional[float] = None,
    ) -> httpx.Response:
        attempt = 0
        while True:
            try:
                resp = await self._client.request(
                    method,
                    url,
                    headers=headers or {},
                    params=params or {},
                    json=json,
                    timeout=timeout or self._timeout,
                )
            except httpx.HTTPError as e:
                raise BankApiUnavailable(str(e)) from e

            if resp.status_code == 429:
                ra = _parse_retry_after(resp.headers.get("Retry-After"))
                if ra and ra > 0:
                    await asyncio.sleep(ra)
                raise BankApiRateLimited(ra , *[resp.reason_phrase or "Too Many Requests"])

            if resp.status_code in _STATUS_RETRY and attempt < self._max_retries:
                ra = _parse_retry_after(resp.headers.get("Retry-After"))
                delay = ra if ra is not None else self._backoff_base * (2 ** attempt)
                if delay > 0:
                    await asyncio.sleep(delay)
                attempt += 1
                continue

            return resp
