from __future__ import annotations

import time
import asyncio
from typing import Dict, Tuple

from .http_client import AsyncHttpClient          # твой асинхронный http-клиент
from .registry import get_registry            # base_url, client_id, client_secret
from .errors import BankApiUnavailable              # твои доменные ошибки

SAFETY_SEC = 120.0           # предобновление
DEFAULT_TTL = 24 * 3600.0    # 24 часа

class AsyncTokenManager:
    def __init__(self, http: AsyncHttpClient):
        self._http = http
        self._cache: Dict[str, Tuple[str, float]] = {}     # bank_code -> (token, expires_at_epoch)
        self._locks: Dict[str, asyncio.Lock] = {}          # per-bank локи

    async def get(self, bank_code: str) -> str:
        token, exp = self._cache.get(bank_code, (None, 0.0))
        now = time.monotonic()
        if token and (exp - SAFETY_SEC) > now:
            return token

        # двойной чек с локом
        lock = self._locks.setdefault(bank_code, asyncio.Lock())
        async with lock:
            token, exp = self._cache.get(bank_code, (None, 0.0))
            now = time.monotonic()
            if token and (exp - SAFETY_SEC) > now:
                return token

            new_token, ttl = await self._fetch_new(bank_code)
            # минимальный TTL — 60с, чтобы избежать флапа
            self._cache[bank_code] = (new_token, now + (ttl if ttl is not None else DEFAULT_TTL))
            return new_token

    def invalidate(self, bank_code: str) -> None:
        """Сбрасываем кэш токена"""
        self._cache.pop(bank_code, None)

    async def _fetch_new(self, bank_code: str) -> tuple[str, float | None]:

        cfg = get_registry().get(bank_code)
        url = f"{cfg.get('base_url').rstrip('/')}/auth/bank-token"

        resp = await self._http.get(
            url,
            headers={"Accept": "application/json"},
            params={"client_id": cfg.get("client_id"), "client_secret": cfg.get("client_secret")},
        )

        if resp.status_code >= 500:
            raise BankApiUnavailable(f"token endpoint {resp.status_code}")
        if resp.status_code != 200:
            raise BankApiUnavailable(f"token failed {resp.status_code}: {resp.text}")

        data = resp.json() or {}
        token = data.get("access_token")
        if not token:
            raise BankApiUnavailable("empty bank-token")

        expires_in = data.get("expires_in")
        try:
            ttl = float(expires_in) if expires_in is not None else None
        except (TypeError, ValueError):
            ttl = None

        return token, ttl
