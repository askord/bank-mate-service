from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException
from src.api.deps import get_current_user_id, get_bank_service
from src.api.v1.schemas import AccountsResponse

router = APIRouter(prefix="/accounts", tags=["accounts"])

@router.get("", response_model=AccountsResponse)
async def list_all_accounts(
    user_id: str = Depends(get_current_user_id),
    svc = Depends(get_bank_service),
):
    items = await svc.list_all_accounts(user_id=user_id)
    return AccountsResponse.from_domain(items)

@router.get("/by-link/{link_id}", response_model=AccountsResponse)
async def list_accounts_by_link(
    link_id: str,
    user_id: str = Depends(get_current_user_id),
    svc = Depends(get_bank_service),
):
    items = await svc.list_accounts_by_link(link_id=link_id)
    return AccountsResponse.from_domain(items)