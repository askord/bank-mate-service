from __future__ import annotations

from datetime import datetime
from typing import Optional, Sequence, Any, Dict, Protocol

from .errors import (
    BankApiBadRequest, BankApiUnauthorized, BankApiConsentMissing, BankApiNotFound, BankApiUnavailable,
)
from .http_client import AsyncHttpClient
from .token_manager import AsyncTokenManager
from .headers import build_interbank_headers
from .registry import get_registry
from .interface import BankRepo, LinkContext, Page
from .mapper import (
    map_accounts_list, map_account_details, map_account_balances,
    map_transactions, map_consent_request_result, map_consent,
)
from .models import (
    AccountDTO, BalanceEntryDTO, TransactionDTO,
    ConsentDTO, ConsentRequestResultDTO,
)


class AsyncBankHttpClient:
    """Реализация BankRepo. 401 → invalidate + 1 ретр 403/404/5xx доменные ошибки."""

    def __init__(self, http: AsyncHttpClient, tokens: AsyncTokenManager):
        self._http = http
        self._tokens = tokens

    def _base(self, bank_code: str) -> str:
        return get_registry().get(bank_code).get("base_url").rstrip("/")

    def _handle_errors(self, resp) -> None:
        if resp.status_code == 400: raise BankApiBadRequest(resp.text)
        if resp.status_code == 401: raise BankApiUnauthorized(resp.text)
        if resp.status_code == 403: raise BankApiConsentMissing(resp.text)
        if resp.status_code == 404: raise BankApiNotFound(resp.text)
        if resp.status_code >= 500: raise BankApiUnavailable(f"{resp.status_code} {resp.text}")

    async def get_accounts(self, link: LinkContext) -> Sequence[AccountDTO]:
        token = await self._tokens.get(link.bank_code)
        url = f"{self._base(link.bank_code)}/accounts"
        headers = build_interbank_headers(token, link)
        params = {"client_id": link.client_id_in_bank}
        resp = await self._http.get(url, headers=headers, params=params)
        if resp.status_code == 401:
            self._tokens.invalidate(link.bank_code)
            headers = build_interbank_headers(token= await self._tokens.get(link.bank_code), link=link)
            resp = await self._http.get(url, headers=headers, params=params)
        if not (200 <= resp.status_code < 300):
            self._handle_errors(resp)
        return map_accounts_list(resp.json())

    async def get_account_details(self, account_id: str, link: LinkContext) -> AccountDTO:
        token = await self._tokens.get(link.bank_code)
        url = f"{self._base(link.bank_code)}/accounts/{account_id}"
        headers = build_interbank_headers(token, link)
        resp = await self._http.get(url, headers=headers)
        if resp.status_code == 401:
            self._tokens.invalidate(link.bank_code)
            headers = build_interbank_headers(await self._tokens.get(link.bank_code), link)
            resp = await self._http.get(url, headers=headers)
        if not (200 <= resp.status_code < 300):
            self._handle_errors(resp)
        dto = map_account_details(resp.json())
        if not dto.account_id:
            raise BankApiNotFound("account not found")
        return dto


    async def get_balance(self, account_id: str, link: LinkContext) -> Sequence[BalanceEntryDTO]:
        token = await self._tokens.get(link.bank_code)
        url = f"{self._base(link.bank_code)}/accounts/{account_id}/balances"
        headers = build_interbank_headers(token, link)
        resp = await self._http.get(url, headers=headers)
        if resp.status_code == 401:
            self._tokens.invalidate(link.bank_code)
            headers = build_interbank_headers(await self._tokens.get(link.bank_code), link)
            resp = await self._http.get(url, headers=headers)
        if not (200 <= resp.status_code < 300):
            self._handle_errors(resp)
        return map_account_balances(resp.json())

    async def get_transactions(
        self,
        account_id: str,
        link: LinkContext,
        *,
        from_booking_date_time: Optional[datetime] = None,
        to_booking_date_time: Optional[datetime] = None,
        page: int = 1,
        limit: int = 50,
    ) -> Page[TransactionDTO]:
        token = await self._tokens.get(link.bank_code)
        url = f"{self._base(link.bank_code)}/accounts/{account_id}/transactions"
        headers = build_interbank_headers(token, link)
        params: Dict[str, Any] ={}
        params = {"page": page, "limit": limit}
        if from_booking_date_time:
            params["from_booking_date_time"] = from_booking_date_time.isoformat()
        if to_booking_date_time:
            params["to_booking_date_time"] = to_booking_date_time.isoformat()
        resp = await self._http.get(url, headers=headers, params=params)
        if resp.status_code == 401:
            self._tokens.invalidate(link.bank_code)
            headers = build_interbank_headers(await self._tokens.get(link.bank_code), link)
            resp = await self._http.get(url, headers=headers, params=params)
        if not (200 <= resp.status_code < 300):
            self._handle_errors(resp)
        return map_transactions(resp.json(), page=page, limit=limit)

    async def create_consent(
        self,
        link: LinkContext,
        permissions: Sequence[str],
        reason: str = "",
        requesting_bank_name: Optional[str] = None,
    ) -> ConsentRequestResultDTO:
        token = await self._tokens.get(link.bank_code)
        url = f"{self._base(link.bank_code)}/account-consents/request"
        headers = build_interbank_headers(token, link)
        payload = {
            "client_id": link.client_id_in_bank,
            "permissions": list(permissions),
            "reason": reason,
            "requesting_bank": link.requesting_bank,
            "requesting_bank_name": requesting_bank_name,
        }
        resp = await self._http.post(url, headers=headers, json=payload)
        if resp.status_code == 401:
            self._tokens.invalidate(link.bank_code)
            headers = build_interbank_headers(await self._tokens.get(link.bank_code), link)
            resp = await self._http.post(url, headers=headers, json=payload)
        if not (200 <= resp.status_code < 300):
            self._handle_errors(resp)
        return map_consent_request_result(resp.json())

    async def get_consent(self, consent_id: str, link: LinkContext) -> ConsentDTO:
        token = await self._tokens.get(link.bank_code)
        url = f"{self._base(link.bank_code)}/account-consents/{consent_id}"
        headers = build_interbank_headers(token, link)
        resp = await self._http.get(url, headers=headers)
        if resp.status_code == 401:
            self._tokens.invalidate(link.bank_code)
            headers = build_interbank_headers(await self._tokens.get(link.bank_code), link)
            resp = await self._http.get(url, headers=headers)
        if not (200 <= resp.status_code < 300):
            self._handle_errors(resp)
        return map_consent(resp.json())
