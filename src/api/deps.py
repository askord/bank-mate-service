from __future__ import annotations
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer
import jwt

oauth2 = OAuth2PasswordBearer(tokenUrl="auth/login")

SECRET = "change"
ALGORITHM = "HS256"

def get_current_user_id(token: str = Depends(oauth2)) -> str:
    return "team-079-1"

def get_bank_service(request: Request):
    return request.app.state.bank_service