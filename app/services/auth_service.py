from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from uuid import uuid4

from app.core import security
from app.core.config import settings
from app.db import models


def register_user(db: Session, email: str, password: str, name: str | None = None):
    user = db.query(models.User).filter(models.User.email == email).first()
    if user:
        raise ValueError("user exists")
    user = models.User(email=email, hashed_password=security.get_password_hash(password), name=name)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def authenticate_user(db: Session, email: str, password: str):
    user = db.query(models.User).filter(models.User.email == email).first()
    if not user or not security.verify_password(password, user.hashed_password):
        return None
    return user

def create_and_store_refresh(db: Session, user: models.User):
    token = str(uuid4())
    expires = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    rt = models.RefreshToken(token=token, user_id=user.id, expires_at=expires)
    db.add(rt)
    db.commit()
    db.refresh(rt)
    return rt
