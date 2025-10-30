from decimal import Decimal, InvalidOperation
from datetime import datetime,date
from typing import Optional, Dict, Any, List, Sequence, Tuple

from .models import (
    AccountDTO, AccountIdentifier,
    BalanceEntryDTO, TransactionDTO,
    ConsentDTO, ConsentRequestResultDTO,
)

from .interface import Page

def _to_dt(s: str | None) -> datetime | None:
    if s is None:
        return None
    return datetime.fromisoformat(s.replace('Z', '+00:00'))

def _to_date(s: str | None) -> Optional[date]:
    if s is None:
        return None
    return date.fromisoformat(s)

def _to_decimal(s: str | None) -> Decimal:
    if s is None:
        return Decimal(0)
    try:
        return Decimal(s)
    except (InvalidOperation, TypeError):
        return Decimal(0)

def map_accounts_list(body: Dict[str,Any]) -> List[AccountDTO]:
    items = body.get('data',{}).get('account',[]) or []
    out: List[AccountDTO] = []

    for raw in items:
        identifiers_raw: Sequence[Dict[str,Any]] = raw.get('account',[])
        identifiers: Tuple[AccountIdentifier,...] = tuple(
        AccountIdentifier(
            scheme_name=i.get('scheme_name') or "",
            identification=i.get('identification') or "",
            name=i.get('name'),
        ) for i in identifiers_raw
        )
        out.append(AccountDTO(
            account_id=raw.get('accountId') or "",
            status=raw.get('status'),
            currency=raw.get('currency'),
            account_type=raw.get('accountType'),
            account_sub_type=raw.get('accountSubType'),
            nickname=raw.get('nickname'),
            opening_date=_to_dt(raw.get('openingDate')),
            identifiers=identifiers,
            description=None
        ))

    return out

def map_account_details(body: Dict[str,Any]) -> AccountDTO:
    data = body.get('data',{}).get('account',[]) or []
    if not data:
        return AccountDTO(account_id='')
    raw = data[0]
    return AccountDTO(
        account_id=raw.get('accountId'),
        status=raw.get('status'),
        currency=raw.get('currency') ,
        account_type=raw.get('accountType'),
        account_sub_type=raw.get('accountSubType'),
        nickname=raw.get('nickname'),
        opening_date=_to_dt(raw.get('openingDate')),
        description=raw.get('description'),
        identifiers=tuple()
    )


def map_transactions(body: Dict[str,Any], page:int, limit:int) -> Page[TransactionDTO]:
    data = body.get('data',{}).get('transaction',[]) or []
    out: List[TransactionDTO] = []
    for raw in data:
        amount = raw.get('amount',{}) or {}
        bankTransactionCode = raw.get('bankTransactionCode',{}) or {}
        out.append(TransactionDTO(
            account_id=raw.get('accountId') or "",
            transaction_id=raw.get('transactionId') or "",
            amount=_to_decimal(amount.get('amount')),
            currency=amount.get('currency') or "",
            credit_debit=raw.get('creditDebitIndicator') or "",
            status=raw.get('status') or "",
            booking_datetime=_to_dt(raw.get('bookingDateTime')) or datetime.min.replace(tzinfo=None),
            value_datetime=_to_dt(raw.get('valueDateTime')) or datetime.min.replace(tzinfo=None),
            information=raw.get('transactionInformation'),
            bank_transaction_code=bankTransactionCode.get('code') if isinstance(bankTransactionCode, dict) else None,
        ))

    meta = body.get('meta',{}) or {}
    total_pages = meta.get('totalPages')
    has_next = None
    if isinstance(total_pages, int) and total_pages > 0:
        has_next = page < total_pages
    return Page(page=page, limit=limit, has_next=has_next, items=out)
