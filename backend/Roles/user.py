from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr

from database import SessionLocal
from models import User,ReasonToDelete,Feedback
from Users.auth import get_current_user
from Users.utils import check_password, hash_password
from datetime import timezone

router = APIRouter()

class UpdateOwnUserRequest(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = None
    primaryColor: Optional[str] = None
    secondaryColor: Optional[str] = None
    deleteAccountRequestDate: Optional[datetime] = None

class RequestAccountDeletionResponse(BaseModel):
    message: str

class FeedbackRequest(BaseModel):
    topic: Optional[str] = None
    message: str
    created_at: Optional[datetime] = None

@router.patch("/users/me", tags=["user"])
def update_own_user(
    payload: UpdateOwnUserRequest,
    current_user: dict = Depends(get_current_user),
):
    if current_user.get("role_name") != "user":
        raise HTTPException(status_code=403, detail="Access denied. Users only.")

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.username == current_user["username"]).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        if payload.username is not None and payload.username != user.username:
            if db.query(User).filter(User.username == payload.username).first():
                raise HTTPException(status_code=400, detail="Username already exists")
            user.username = payload.username

        if payload.email is not None and payload.email != user.email:
            if db.query(User).filter(User.email == payload.email).first():
                raise HTTPException(status_code=400, detail="Email already exists")
            user.email = payload.email

        if payload.password is not None:
            if not check_password(payload.password):
                raise HTTPException(
                    status_code=400,
                    detail="Password must be 8-16 characters long, include at least one uppercase letter, one lowercase letter, one digit, and one special character.",
                )
            user.password = hash_password(payload.password)

        if payload.primaryColor is not None:
            user.primaryColor = payload.primaryColor

        if payload.secondaryColor is not None:
            user.secondaryColor = payload.secondaryColor

        if payload.deleteAccountRequestDate is not None:
            user.deleteAccountRequestDate = payload.deleteAccountRequestDate

        db.commit()
        db.refresh(user)

        return {
            "message": "User updated successfully",
            "id_user": user.id_user,
            "username": user.username,
            "email": user.email,
            "primaryColor": user.primaryColor,
            "secondaryColor": user.secondaryColor,
            "deleteAccountRequestDate": user.deleteAccountRequestDate,
            "activeUser": user.activeUser,
            "loggedIn": user.loggedIn,
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

@router.post("/users/me/delete-account", tags=["user"])
def request_account_deletion(
    payload: RequestAccountDeletionResponse,
    current_user: dict = Depends(get_current_user),
):
    if current_user.get("role_name") != "user":
        raise HTTPException(status_code=403, detail="Access denied. Users only.")

    db = SessionLocal()
    try:
        reason_text = payload.message.strip()
        existing_reason = (
            db.query(ReasonToDelete)
            .filter(ReasonToDelete.reason_text == reason_text)
            .first()
        )
        if existing_reason:
            existing_reason.reason_counter = (existing_reason.reason_counter or 0) + 1
        else:
            db.add(ReasonToDelete(reason_text=reason_text, reason_counter=1))

        user = db.query(User).filter(User.username == current_user["username"]).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        user.deleteAccountRequestDate = datetime.now(timezone.utc)
        db.commit()
        db.refresh(user)

        return {
            "message": reason_text,
            "deleteAccountRequestDate": user.deleteAccountRequestDate,
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()


@router.post("/users/me/feedback", tags=["user"])
def submit_feedback(
    payload: FeedbackRequest,
    current_user: dict = Depends(get_current_user),
):
    if current_user.get("role_name") != "user":
        raise HTTPException(status_code=403, detail="Access denied. Users only.")

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.username == current_user["username"]).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        feedback = Feedback(
            id_user=user.id_user,
            topic=payload.topic,
            mesaj=payload.message,
            data_creare=datetime.now(timezone.utc),
        )
        db.add(feedback)
        db.commit()
        db.refresh(feedback)

        return {
            "message": "Feedback submitted successfully",
            "feedback_id": feedback.id_feedback,
            "created_at": feedback.data_creare,
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

