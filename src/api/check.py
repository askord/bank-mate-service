from __future__ import annotations
from typing import cast
from src.repository.bankApi.interface import BankRepo, LinkContext
from src.repository.bankApi.client import AsyncBankHttpClient
from src.repository.bankApi.http_client import AsyncHttpClient
from src.repository.bankApi.token_manager import AsyncTokenManager


http = AsyncHttpClient(timeout=5.0)
tokens = AsyncTokenManager(http)
repo: BankRepo = cast(BankRepo, AsyncBankHttpClient(http=http, tokens=tokens))



