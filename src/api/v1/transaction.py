from __future__ import annotations
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, Query
from src.api.deps import get_current_user_id, get_bank_service
from src.api.v1.schemas import PageOut

router = APIRouter(prefix="/links", tags=["transactions"])

@router.get("/{link_id}/accounts/{account_id}/transactions", response_model=PageOut)
async def get_transactions(
    link_id: str,
    account_id: str,
    from_dt: Optional[datetime] = Query(None),
    to_dt: Optional[datetime] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=200),
    user_id: str = Depends(get_current_user_id),
    svc = Depends(get_bank_service),
):
    page_obj = await svc.get_transactions(
        link_id=link_id, account_id=account_id,
        from_dt=from_dt, to_dt=to_dt,
        page=page, limit=limit,
    )
    return PageOut.from_domain(page_obj)
