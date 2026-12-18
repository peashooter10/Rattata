# rattata Users/logout.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

from database import get_db
from models import User
from Users.utils import LogoutRequest, verify_password

router = APIRouter()


@router.post("/logout", tags=["user account"])
def logout(payload: LogoutRequest, db: Session = Depends(get_db)):
    try:
        identifier = payload.username.strip()
        user = (
            db.query(User).filter(or_(User.username == identifier, User.email == identifier)).first()
        )

        if not user or not verify_password(payload.password, user.password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )

        if hasattr(user, "loggedIn"):
            user.loggedIn = False

        db.commit()

        return {"message": "Logout successful"}
    except HTTPException:
        raise
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )