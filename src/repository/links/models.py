from __future__ import annotations
import uuid
from datetime import datetime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import String, Text, TIMESTAMP, func, UniqueConstraint, ForeignKey
from sqlalchemy.dialects.postgresql import UUID

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "users"
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    full_name: Mapped[str] = mapped_column(Text, nullable=False)

class LinkUser(Base):
    __tablename__ = "link_user"
    __table_args__ = (
        UniqueConstraint("user_id", "bank_code", name="uq_link_user_user_bank"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id:  Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False
    )
    bank_code: Mapped[str] = mapped_column(String(32), index=True, nullable=False)  # 'vbank' | 'abank' | 'sbank'
    client_id_in_bank: Mapped[str] = mapped_column(Text, nullable=False)

    consent_id: Mapped[str | None] = mapped_column(Text, nullable=True)
    consent_status: Mapped[str | None] = mapped_column(String(32), nullable=True)   # Authorized / Approved / ...

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )
