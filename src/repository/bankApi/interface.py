from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime
from typing import Protocol, Optional, Sequence, Generic, TypeVar
from .models import (
    AccountDTO,
    BalanceEntryDTO,
    TransactionDTO,
    ConsentDTO,
    ConsentRequestResultDTO,
)

# Generic Page[T]
T = TypeVar("T")


@dataclass(frozen=True)
class Page(Generic[T]):
    items: Sequence[T]
    page: int
    limit: int
    total: Optional[int] = None
    has_next: Optional[bool] = None


@dataclass(frozen=True)
class LinkContext:
    bank_code: str             # куда обращаемся (vbank / abank / sbank)
    client_id_in_bank: str
    requesting_bank: str
    consent_id: Optional[str] = None


class BankRepo(Protocol):

    async def get_accounts(self, link: LinkContext) -> Sequence[AccountDTO]:
        """GET /accounts"""

    async def get_account_details(self, account_id: str, link: LinkContext) -> AccountDTO:
        """GET /accounts/{account_id}"""


    async def get_balance(self, account_id: str, link: LinkContext) -> Sequence[BalanceEntryDTO]:
        """GET /accounts/{account_id}/balances"""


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
        """GET /accounts/{account_id}/transactions"""


    async def create_consent(
        self,
        link: LinkContext,
        permissions: Sequence[str],
        reason: str = "",
        requesting_bank_name: Optional[str] = None,
    ) -> ConsentRequestResultDTO:
        """POST /account-consents/request"""


    async def get_consent(self, consent_id: str, link: LinkContext) -> ConsentDTO: ...
