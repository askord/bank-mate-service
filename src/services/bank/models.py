from __future__ import annotations
from dataclasses import dataclass
from typing import Sequence
from src.repository.bankApi.models import AccountDTO, BalanceEntryDTO

@dataclass(frozen=True)
class AccountWithBalances:
    bank_code: str
    account: AccountDTO
    balances: Sequence[BalanceEntryDTO]