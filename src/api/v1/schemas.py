from __future__ import annotations
from typing import Sequence, Optional
from pydantic import BaseModel, ConfigDict

# ---- Счета/балансы ----

class AccountIdentifierOut(BaseModel):
    scheme_name: str
    identification: str
    name: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)

class AccountOut(BaseModel):
    account_id: str
    status: Optional[str] = None
    currency: Optional[str] = None
    account_type: Optional[str] = None
    account_sub_type: Optional[str] = None
    nickname: Optional[str] = None
    opening_date: Optional[str] = None
    description: Optional[str] = None
    identifiers: Sequence[AccountIdentifierOut] = ()
    model_config = ConfigDict(from_attributes=True)

class BalanceEntryOut(BaseModel):
    account_id: str
    balance_type: str
    as_of: Optional[str] = None  # или datetime
    amount: str
    currency: str
    credit_debit: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)

class AccountWithBalancesOut(BaseModel):
    bank_code: str
    account: AccountOut
    balances: Sequence[BalanceEntryOut]
    model_config = ConfigDict(from_attributes=True)

class AccountsResponse(BaseModel):
    items: Sequence[AccountWithBalancesOut]

    @classmethod
    def from_domain(cls, items):
        return cls(items=[AccountWithBalancesOut.model_validate(i) for i in items])

# ---- Consents ----

class ConsentEnsureResponse(BaseModel):
    status: str
    consent_id: Optional[str] = None
    message: Optional[str] = None

# ---- Транзакции ----

class AmountOut(BaseModel):
    amount: str
    currency: str
    model_config = ConfigDict(from_attributes=True)

class TransactionOut(BaseModel):
    account_id: str
    transaction_id: str
    booking_date_time: Optional[str] = None
    amount: AmountOut
    credit_debit_indicator: Optional[str] = None
    transaction_information: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)

class PageOut(BaseModel):
    items: Sequence[TransactionOut]
    page: int
    limit: int
    total: Optional[int] = None
    has_next: Optional[bool] = None

    @classmethod
    def from_domain(cls, page_obj):
        return cls(
            items=[TransactionOut.model_validate(x) for x in page_obj.items],
            page=page_obj.page, limit=page_obj.limit,
            total=page_obj.total, has_next=page_obj.has_next
        )
