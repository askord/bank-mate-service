from __future__ import annotations
import asyncio
from datetime import datetime
from typing import Optional, Sequence, List

from src.repository.bankApi.interface import BankRepo, LinkContext, Page
from src.repository.bankApi.models import TransactionDTO, ConsentRequestResultDTO
from src.repository.bankApi.errors import BankApiRateLimited, BankApiUnavailable
from src.repository.links.interface import LinksRepo, LinkUserRecord

from .interface import BankService
from .models import AccountWithBalances
from .errors import ConsentRequired

NEEDED_PERMS: tuple[str, ...] = (
    "ReadAccountsDetail",
    "ReadBalances",
    "ReadTransactionsDetail",
)

class BankServiceImpl(BankService):
    """
    Единый сервис поверх банковского repo.
    - Сам тянет линки пользователя из LinksRepo.
    - Сам собирает LinkContext (4 поля).
    - Не возвращает Pydantic, только доменные DTO.
    """

    def __init__(self, bank_repo: BankRepo, links_repo: LinksRepo, requesting_bank: str):
        self._bank = bank_repo
        self._links = links_repo
        self._req_bank = requesting_bank

    # ---- helpers ----
    def _ctx(self, link: LinkUserRecord) -> LinkContext:
        return LinkContext(
            bank_code=link.bank_code,
            client_id_in_bank=link.client_id_in_bank,
            requesting_bank=self._req_bank,
            consent_id=link.consent_id,  # None допустим до авторизации
        )

    async def ensure_consent(
        self, *, link_id: str, permissions: Sequence[str] = NEEDED_PERMS
    ) -> Optional[ConsentRequestResultDTO]:
        link = await self._links.get_link(link_id)
        ctx = self._ctx(link)

        # нет consent_id → создаём
        if not link.consent_id:
            res = await self._bank.create_consent(ctx, permissions)
            await self._links.save_consent(link_id, res.consent_id, res.status)
            return res

        # есть consent_id → проверим статус
        c = await self._bank.get_consent(link.consent_id, ctx)
        if c.status.lower() in ("authorized", "approved"):
            if link.consent_status != c.status:
                await self._links.update_consent_status(link_id, c.status)
            return None

        if link.consent_status != c.status:
            await self._links.update_consent_status(link_id, c.status)

        # Вернём «статус, не готов» для фронта
        return ConsentRequestResultDTO(consent_id=c.consent_id, status=c.status)

    async def list_all_accounts(self, *, user_id: str) -> Sequence[AccountWithBalances]:
        links = await self._links.get_user_links(user_id)
        results: List[AccountWithBalances] = []

        async def fetch_for_link(link: LinkUserRecord) -> None:
            pend = await self.ensure_consent(link_id=link.id)
            if pend is not None:
                return  # согласие не готово → пропустим банк в этом вызове
            ctx = self._ctx(link)
            try:
                accounts = await self._bank.get_accounts(ctx)
            except (BankApiRateLimited, BankApiUnavailable):
                return  # временно недоступен → частичный ответ

            async def pair(acc):
                try:
                    balances = await self._bank.get_balance(acc.account_id, ctx)
                    return AccountWithBalances(link.bank_code, acc, balances)
                except (BankApiRateLimited, BankApiUnavailable):
                    return None

            pairs = await asyncio.gather(*(pair(a) for a in accounts))
            results.extend([p for p in pairs if p is not None])

        await asyncio.gather(*(fetch_for_link(l) for l in links))
        return results

    async def list_accounts_by_link(self, *, link_id: str) -> Sequence[AccountWithBalances]:
        link = await self._links.get_link(link_id)
        pend = await self.ensure_consent(link_id=link.id)
        if pend is not None:
            raise ConsentRequired(f"Consent status: {pend.status}")
        ctx = self._ctx(link)

        accounts = await self._bank.get_accounts(ctx)
        balances = await asyncio.gather(*(self._bank.get_balance(a.account_id, ctx) for a in accounts))
        return [AccountWithBalances(link.bank_code, a, b) for a, b in zip(accounts, balances)]

    async def get_transactions(
        self,
        *,
        link_id: str,
        account_id: str,
        from_dt: Optional[datetime] = None,
        to_dt: Optional[datetime] = None,
        page: int = 1,
        limit: int = 50,
    ) -> Page[TransactionDTO]:
        link = await self._links.get_link(link_id)
        pend = await self.ensure_consent(link_id=link.id)
        if pend is not None:
            raise ConsentRequired(f"Consent status: {pend.status}")
        return await self._bank.get_transactions(
            account_id, self._ctx(link),
            from_booking_date_time=from_dt,
            to_booking_date_time=to_dt,
            page=page, limit=limit,
        )
