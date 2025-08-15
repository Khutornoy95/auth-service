from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timezone


from app.schemas.user import UserCreate, UserLogin, Token, TokenRefreshRequest, UserOut
from app.db.session import get_db
from app.services import auth_service
from app.core import security
from app.db import models

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=UserOut, status_code=201)
def register(payload: UserCreate, db: Session = Depends(get_db)):
    try:
        user = auth_service.register_user(db, payload.email, payload.password, payload.name)
    except ValueError:
        raise HTTPException(status_code=400, detail="User already exists")
    return user

@router.post("/login", response_model=Token)
def login(payload: UserLogin, db: Session = Depends(get_db)):
    user = auth_service.authenticate_user(db, payload.email, payload.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    access = security.create_access_token(subject=user.id)
    rt = auth_service.create_and_store_refresh(db, user)
    return {"access_token": access, "refresh_token": rt.token, "token_type": "bearer"}


@router.post("/refresh", response_model=Token)
def refresh(payload: TokenRefreshRequest, db: Session = Depends(get_db)):
    rt = db.query(models.RefreshToken).filter(models.RefreshToken.token == payload.refresh_token).first()
    if not rt or rt.revoked:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    now_ts = datetime.now(timezone.utc).timestamp()
    try:
        if rt.expires_at and rt.expires_at.timestamp() < now_ts:
            raise HTTPException(status_code=401, detail="Invalid refresh token")
    except Exception:
        if rt.expires_at and rt.expires_at < datetime.utcnow():
            raise HTTPException(status_code=401, detail="Invalid refresh token")

    # revoke old refresh token
    rt.revoked = True
    db.add(rt)
    db.commit()

    try:
        user = db.get(models.User, rt.user_id)
    except Exception:

        user = db.query(models.User).filter(models.User.id == rt.user_id).first()

    if not user:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    access = security.create_access_token(subject=user.id)
    new_rt = auth_service.create_and_store_refresh(db, user)
    return {"access_token": access, "refresh_token": new_rt.token, "token_type": "bearer"}

@router.post("/logout", status_code=204)
def logout(payload: TokenRefreshRequest, db: Session = Depends(get_db)):
    rt = db.query(models.RefreshToken).filter(models.RefreshToken.token == payload.refresh_token).first()
    if rt:
        rt.revoked = True
        db.add(rt)
        db.commit()
    return
