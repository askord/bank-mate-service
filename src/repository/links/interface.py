from __future__ import annotations
from dataclasses import dataclass
from typing import Protocol, Sequence, Optional

@dataclass(frozen=True)
class LinkUserRecord:
    id: str
    user_id: str
    bank_code: str
    client_id_in_bank: str
    consent_id: Optional[str] = None
    consent_status: Optional[str] = None

class LinksRepo(Protocol):
    # чтение
    async def get_user_links(self, user_id: str) -> Sequence[LinkUserRecord]: ...
    async def get_link(self, link_id: str) -> LinkUserRecord: ...

    # запись согласий
    async def save_consent(self, link_id: str, consent_id: str, status: str) -> None: ...
    async def update_consent_status(self, link_id: str, status: str) -> None: ...

    # управление линками
    async def upsert_link(self, *, user_id: str, bank_code: str, client_id_in_bank: str) -> LinkUserRecord: ...
    async def delete_link(self, link_id: str) -> None: ...
