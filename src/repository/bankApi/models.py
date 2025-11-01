# backend/app/repositories/bank/models.py
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from typing import Optional, Tuple


@dataclass(frozen=True)
class AccountIdentifier:
    scheme_name: str
    identification: str
    name: Optional[str] = None


@dataclass(frozen=True)
class AccountDTO:
    account_id: str
    status: Optional[str] = None
    currency: Optional[str] = None
    account_type: Optional[str] = None
    account_sub_type: Optional[str] = None
    nickname: Optional[str] = None
    opening_date: Optional[date] = None
    description: Optional[str] = None
    identifiers: Tuple[AccountIdentifier, ...] = tuple()


@dataclass(frozen=True)
class BalanceEntryDTO:
    account_id: str
    balance_type: str
    as_of: datetime
    amount: Decimal
    currency: str
    credit_debit: str



@dataclass(frozen=True)
class TransactionDTO:
    account_id: str
    transaction_id: str
    amount: Decimal
    currency: str
    credit_debit: str
    status: str
    booking_datetime: datetime
    value_datetime: datetime
    information: Optional[str] = None
    bank_transaction_code: Optional[str] = None


@dataclass(frozen=True)
class ConsentDTO:
    consent_id: str
    status: str
    permissions: Tuple[str, ...]
    creation_dt: datetime
    status_update_dt: datetime
    expiration_dt: Optional[datetime] = None

@dataclass(frozen=True)
class ConsentRequestResultDTO:

    request_id: str
    consent_id: str
    status: str
    created_at: datetime
    auto_approved: bool
    message: Optional[str] = None
