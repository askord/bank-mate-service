from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime
from typing import Protocol, Optional, Sequence, Generic, TypeVar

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
    client_id_in_bank: str     # id клиента в банке-владельце
    consent_id: str            # X-Consent-Id
    requesting_bank: str       # наш код агрегатора (X-Requesting-Bank)


class BankRepo(Protocol):


    # --- Accounts ---
    def get_accounts(self, link: LinkContext) -> Sequence["AccountDTO"]:
        """GET /accounts"""

    def get_account_details(self, account_id: str, link: LinkContext) -> "AccountDTO":
        """GET /accounts/{account_id}"""

    # --- Balances ---
    def get_balance(self, account_id: str, link: LinkContext) -> "BalanceDTO":
        """GET /accounts/{account_id}/balances"""

    # --- Transactions ---
    def get_transactions(
        self,
        account_id: str,
        link: LinkContext,
        *,
        from_booking_date_time: Optional[datetime] = None,
        to_booking_date_time: Optional[datetime] = None,
        page: int = 1,
        limit: int = 50,
    ) -> Page["TransactionDTO"]:
        """GET /accounts/{account_id}/transactions"""

    # --- Consents ---
    def create_consent(
        self,
        link: LinkContext,
        permissions: Sequence[str],
        transaction_from: Optional[datetime] = None,
        transaction_to: Optional[datetime] = None,
    ) -> "ConsentDTO":
        """POST /account-consents/request"""

    def sign_consent(
        self,
        consent_id: str,
        *,
        approve: bool,
    ) -> "ConsentDTO":
        """POST /account-consents/sign"""
