from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import get_settings
from ..db import get_db
from ..models import User
from ..security import create_token, current_user, verify_password
from ..serializers import preferences_out
from ..seed.data import DEMO_ACCOUNTS

router = APIRouter(tags=["auth"])


class LoginIn(BaseModel):
    email: str
    password: str


def me_out(user: User, db: Session) -> dict:
    return {
        "id": user.id, "name": user.name, "email": user.email, "role": user.role,
        "department": user.department, "can_view_sensitive": user.can_view_sensitive,
        "preferences": preferences_out(db, user),
    }


@router.post("/auth/login")
def login(body: LoginIn, db: Session = Depends(get_db)):
    user = db.execute(select(User).where(User.email == body.email.strip().lower())).scalar_one_or_none()
    if user is None or not user.active or not verify_password(body.password, user.password_hash):
        raise HTTPException(401, "invalid_credentials")
    return {"token": create_token(user), "user": me_out(user, db)}


@router.get("/auth/me")
def me(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return me_out(user, db)


@router.get("/meta")
def meta():
    """Public settings the login screen needs. Demo accounts appear only in demo mode."""
    s = get_settings()
    return {
        "demo_mode": s.demo_mode,
        "demo_accounts": DEMO_ACCOUNTS if s.demo_mode else [],
        "demo_password": s.demo_password if s.demo_mode else None,
        "min_group_size": s.min_group_size,
        "consent_notice_version": s.consent_notice_version,
        "retention_days": s.retention_days,
        "seed_language": s.seed_language,
    }


@router.get("/health")
def health():
    return {"status": "ok"}
