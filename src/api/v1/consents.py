from __future__ import annotations
from fastapi import APIRouter, Depends
from src.api.deps import get_current_user_id, get_bank_service
from src.api.v1.schemas import ConsentEnsureResponse

router = APIRouter(prefix="/links", tags=["consents"])

NEEDED_PERMS = ("ReadAccountsDetail","ReadBalances","ReadTransactionsDetail")

@router.post("/{link_id}/consents/ensure", response_model=ConsentEnsureResponse)
async def ensure_consent(
    link_id: str,
    user_id: str = Depends(get_current_user_id),
    svc = Depends(get_bank_service),
):
    res = await svc.ensure_consent(link_id=link_id, permissions=NEEDED_PERMS)
    if res is None:
        return ConsentEnsureResponse(status="ok")
    # вернём статус ожидания/авторизации — фронт покажет пользователю
    return ConsentEnsureResponse(status=res.status, consent_id=res.consent_id)
