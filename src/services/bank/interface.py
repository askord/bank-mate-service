from __future__ import annotations
from datetime import datetime
from typing import Protocol, Sequence, Optional
from src.repository.bankApi.interface import Page
from src.repository.bankApi.models import TransactionDTO, ConsentRequestResultDTO
from .models import AccountWithBalances

class BankService(Protocol):
    async def ensure_consent(self, link_id: str, permissions: Sequence[str]) -> Optional[ConsentRequestResultDTO]: ...
    async def list_all_accounts(self, user_id: str) -> Sequence[AccountWithBalances]: ...
    async def list_accounts_by_link(self, link_id: str) -> Sequence[AccountWithBalances]: ...
    async def get_transactions(
        self, link_id: str, account_id: str,
        *, from_dt: Optional[datetime] = None, to_dt: Optional[datetime] = None,
        page: int = 1, limit: int = 50,
    ) -> Page[TransactionDTO]: ...
