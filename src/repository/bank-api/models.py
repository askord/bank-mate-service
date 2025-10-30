from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

@dataclass(frozen=True)
class AccountDTO:
    account_id: str
    name: Optional[str]
    product_type: Optional[str]
    currency: Optional[str]

