from __future__ import annotations
from typing import Sequence, Callable
from datetime import datetime, timezone
from sqlalchemy import select, update, delete
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from .interface import LinksRepo, LinkUserRecord
from .models import LinkUser

def _to_record(row: LinkUser) -> LinkUserRecord:
    return LinkUserRecord(
        id=str(row.id),
        user_id=str(row.user_id),
        bank_code=row.bank_code,
        client_id_in_bank=row.client_id_in_bank,
        consent_id=row.consent_id,
        consent_status=row.consent_status,
    )

class LinksRepoPg(LinksRepo):

    def __init__(self, session_factory: Callable[[], AsyncSession]):
        self._sf = session_factory


    async def get_user_links(self, user_id: str) -> Sequence[LinkUserRecord]:
        async with self._sf() as s:
            res = await s.execute(select(LinkUser).where(LinkUser.user_id == user_id))
            rows = res.scalars().all()
            return [_to_record(r) for r in rows]

    async def get_link(self, link_id: str) -> LinkUserRecord:
        async with self._sf() as s:
            row = await s.get(LinkUser, link_id)
            if not row:
                raise KeyError(f"link {link_id} not found")
            return _to_record(row)

    # ---- consent writes ----
    async def save_consent(self, link_id: str, consent_id: str, status: str) -> None:
        async with self._sf() as s:
            await s.execute(
                update(LinkUser)
                .where(LinkUser.id == link_id)
                .values(consent_id=consent_id, consent_status=status, updated_at=datetime.now(timezone.utc))
            )
            await s.commit()

    async def update_consent_status(self, link_id: str, status: str) -> None:
        async with self._sf() as s:
            await s.execute(
                update(LinkUser)
                .where(LinkUser.id == link_id)
                .values(consent_status=status, updated_at=datetime.now(timezone.utc))
            )
            await s.commit()

    # ---- link management ----
    async def upsert_link(self, *, user_id: str, bank_code: str, client_id_in_bank: str) -> LinkUserRecord:
        """
        Единственная запись на (user_id, bank_code). Обновляет client_id_in_bank при повторном вызове.
        """
        async with self._sf() as s:

            res = await s.execute(
                select(LinkUser).where((LinkUser.user_id == user_id) & (LinkUser.bank_code == bank_code))
            )
            row = res.scalars().first()
            if row:
                row.client_id_in_bank = client_id_in_bank
                row.updated_at = datetime.now(timezone.utc)
                await s.commit()
                await s.refresh(row)
                return _to_record(row)

            obj = LinkUser(user_id=user_id, bank_code=bank_code, client_id_in_bank=client_id_in_bank)
            s.add(obj)
            try:
                await s.commit()
            except IntegrityError as e:
                await s.rollback()
                res2 = await s.execute(
                    select(LinkUser).where((LinkUser.user_id == user_id) & (LinkUser.bank_code == bank_code))
                )
                row2 = res2.scalars().first()
                if not row2:
                    raise e
                row2.client_id_in_bank = client_id_in_bank
                row2.updated_at = datetime.now(timezone.utc)
                await s.commit()
                await s.refresh(row2)
                return _to_record(row2)

            await s.refresh(obj)
            return _to_record(obj)

    async def delete_link(self, link_id: str) -> None:
        async with self._sf() as s:
            await s.execute(delete(LinkUser).where(LinkUser.id == link_id))
            await s.commit()
