import secrets

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from pydantic import BaseModel
from sqlalchemy.orm import Session

from .. import mailer
from ..db import get_db
from ..models import ApiSession, PasswordResetToken, User, utcnow
from ..passwords import hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])
_basic = HTTPBasic()


@router.post("/login")
def login(creds: HTTPBasicCredentials = Depends(_basic), db: Session = Depends(get_db)):
    user = db.query(User).filter_by(email=creds.username).one_or_none()
    if user is None or not verify_password(user.password_hash, creds.password):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Wrong email or password")
    token = secrets.token_urlsafe(32)
    db.add(ApiSession(token=token, user_id=user.id))
    db.commit()
    return {"token": token}


class ResetRequest(BaseModel):
    email: str


class ResetConfirm(BaseModel):
    token: str
    new_password: str


@router.post("/password-reset/request")
def request_reset(body: ResetRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter_by(email=body.email).one_or_none()
    if user is not None:
        token = secrets.token_urlsafe(32)
        db.add(PasswordResetToken(token=token, user_id=user.id))
        db.commit()
        mailer.send(user.email, "Reset your password", f"Your reset token: {token}")
    return {"status": "If that account exists, we sent a reset link."}


@router.post("/password-reset/confirm")
def confirm_reset(body: ResetConfirm, db: Session = Depends(get_db)):
    reset = db.get(PasswordResetToken, body.token)
    if reset is None or reset.used_at is not None:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Invalid reset token")
    reset.user.password_hash = hash_password(body.new_password)
    reset.used_at = utcnow()
    db.commit()
    return {"status": "Password updated"}
