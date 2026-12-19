# rattata Users/login.py
from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import or_

from database import SessionLocal
from models import Role, User
from Users.auth import ACCESS_TOKEN_EXPIRE_MINUTES, create_access_token
from Users.utils import verify_password, check_email, check_password

router = APIRouter()

@router.post("/login", tags=["user account"])
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    db = SessionLocal()
    try:
        identifier = form_data.username.strip()
        user = (
            db.query(User).filter(or_(User.username == identifier, User.email == identifier)).first()
        )

        if not user or not check_password(form_data.password) or not verify_password(form_data.password, user.password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )

        if not (check_password(form_data.password)) and (user or not verify_password(form_data.password, user.password)):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )

        if hasattr(user, "loggedIn"):
            user.loggedIn = True

        db.commit()
        db.refresh(user)

        role = db.query(Role).filter(Role.id_role == user.id_role).first()
        role_name = role.role_name if role else "user"

        access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            {"sub": user.username, "role": role_name},
            expires_delta=access_token_expires,
        )

        return {
            "success": "let's go",
            "access_token": access_token,
            "token_type": "bearer",
            "rol": role_name,
        }

    except HTTPException:
        raise
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )
    finally:
        db.close()