from fastapi import APIRouter, HTTPException, Depends
from typing import Optional
from pydantic import BaseModel, EmailStr

from datetime import datetime
from database import SessionLocal
from models import User, Role, Feedback, ReasonToDelete
from sqlalchemy.orm import Session
from fastapi import Query
from database import get_db

from Users.utils import hash_password
from Users.utils import DeleteUserRequest, CreateUserRequest, check_email, check_password
from Users.auth import get_current_user

router = APIRouter()

class UserOut(BaseModel):
    id_user: int
    username: str
    email: str
    id_role: Optional[int] = None
    activeUser: Optional[bool] = None
    loggedIn: Optional[bool] = None
    deleteAccountRequestDate: Optional[datetime] = None
    primaryColor: Optional[str] = None
    secondaryColor: Optional[str] = None

    class Config:
        from_attributes = True 

class UpdateUserRequest(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = None
    id_role: Optional[int] = None
    activeUser: Optional[bool] = None
    primaryColor: Optional[str] = None
    secondaryColor: Optional[str] = None
    deleteAccountRequestDate: Optional[datetime] = None

class FeedbackOut(BaseModel):
    id_feedback: int
    id_user: Optional[int] = None
    topic: Optional[str] = None
    mesaj: Optional[str] = None
    data_creare: Optional[datetime] = None

    class Config:
        from_attributes = True

class ReasonToDeleteOut(BaseModel):
    id_reason: int
    reason_text: str
    reason_counter: int

    class Config:
        from_attributes = True

router = APIRouter()

@router.get("/roles/all_users", response_model=list[UserOut], tags=["admin"])
def show_all_users(current_user: dict = Depends(get_current_user)):
    if current_user.get("role_name") != "admin":
        raise HTTPException(status_code=403, detail="Access denied. Admins only.")

    db = SessionLocal()
    try:
        return db.query(User).all()
    finally:
        db.close()

@router.post("/roles/create", tags=["admin"])
def create_user(
    payload: CreateUserRequest, 
                current_user: dict = Depends(get_current_user)):
    if current_user.get("role_name") != "admin":
        raise HTTPException(status_code=403, detail="Access denied. Admins only.")

    db = SessionLocal()
    try:
        existing_user = db.query(User).filter(User.username == payload.username).first()
        if existing_user:
            raise HTTPException(status_code=400, detail="Username already exists")

        role = db.query(Role).filter(Role.role_name == payload.role).first()
        if not role:
            raise HTTPException(status_code=400, detail="Invalid role")

        # checking the password and email
        if not check_email(payload.email):
            raise HTTPException(status_code=400, detail="Invalid email format")

        if not check_password(payload.password):
            raise HTTPException(status_code=400, detail="Password must be 8-16 characters long, include at least one uppercase letter, one lowercase letter, one digit, and one special character.")

        new_user = User(
            email=payload.email,
            username=payload.username,
            password=hash_password(payload.password),
            id_role=role.id_role,
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        return {
            "message": "User created successfully",
            "username": new_user.username,
            "email": new_user.email,
            "id_role": new_user.id_role,
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

@router.put("/roles/update/{user_id}", tags=["admin"])
def update_user(
    user_id: int,
    payload: UpdateUserRequest,
    current_user: dict = Depends(get_current_user),
):
    if current_user.get("role_name") != "admin":
        raise HTTPException(status_code=403, detail="Access denied. Admins only.")

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id_user == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        if payload.username is not None and payload.username != user.username:
            existing_username = db.query(User).filter(User.username == payload.username).first()
            if existing_username:
                raise HTTPException(status_code=400, detail="Username already exists")
            user.username = payload.username

        if payload.email is not None and payload.email != user.email:
            if not check_email(payload.email):
                raise HTTPException(status_code=400, detail="Invalid email format")
            existing_email = db.query(User).filter(User.email == payload.email).first()
            if existing_email:
                raise HTTPException(status_code=400, detail="Email already exists")
            user.email = payload.email

        if payload.password is not None:
            if not check_password(payload.password):
                raise HTTPException(
                    status_code=400,
                    detail="Password must be 8-16 characters long, include at least one uppercase letter, one lowercase letter, one digit, and one special character.",
                )
            user.password = hash_password(payload.password)

        if payload.id_role is not None:
            role = db.query(Role).filter(Role.id_role == payload.id_role).first()
            if not role:
                raise HTTPException(status_code=400, detail="Invalid role")
            user.id_role = payload.id_role

        if payload.activeUser is not None:
            user.activeUser = payload.activeUser

        if payload.deleteAccountRequestDate is not None:
            user.deleteAccountRequestDate = payload.deleteAccountRequestDate

        if payload.primaryColor is not None:
            user.primaryColor = payload.primaryColor

        if payload.secondaryColor is not None:
            user.secondaryColor = payload.secondaryColor

        db.commit()
        db.refresh(user)

        return {
            "message": "User updated successfully",
            "id_user": user.id_user,
            "username": user.username,
            "email": user.email,
            "id_role": user.id_role,
            "activeUser": user.activeUser,
            "deleteAccountRequestDate": user.deleteAccountRequestDate,
            "primaryColor": user.primaryColor,
            "secondaryColor": user.secondaryColor,
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

@router.post("/roles/delete", tags=["admin"])
def delete_user(
    payload: DeleteUserRequest, 
                current_user: dict = Depends(get_current_user)):
    if current_user.get("role_name") != "admin":
        raise HTTPException(status_code=403, detail="Access denied. Admins only.")

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.username == payload.username).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        db.delete(user)
        db.commit()
        return {"message": f"User {payload.username} deleted successfully"}

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

@router.get("/roles/see_feedback", response_model=list[FeedbackOut], tags=["admin"])
def see_feedback(
    id_user: Optional[int] = Query(default=None),
    topic: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    start_date: Optional[datetime] = Query(default=None),
    end_date: Optional[datetime] = Query(default=None),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user.get("role_name") != "admin":
        raise HTTPException(status_code=403, detail="Access denied. Admins only.")

    query = db.query(Feedback)

    if id_user is not None:
        query = query.filter(Feedback.id_user == id_user)
    if topic:
        query = query.filter(Feedback.topic.ilike(f"%{topic.strip()}%"))
    if search:
        query = query.filter(Feedback.mesaj.ilike(f"%{search.strip()}%"))
    if start_date is not None:
        query = query.filter(Feedback.data_creare >= start_date)
    if end_date is not None:
        query = query.filter(Feedback.data_creare <= end_date)

    return query.order_by(Feedback.data_creare.desc(), Feedback.id_feedback.desc()).all()


@router.get("/roles/see_reasons_to_delete", response_model=list[ReasonToDeleteOut], tags=["admin"])
def see_reasons_to_delete(
    search: Optional[str] = Query(default=None),
    min_count: Optional[int] = Query(default=None, ge=0),
    order_by_count: bool = Query(default=True),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user.get("role_name") != "admin":
        raise HTTPException(status_code=403, detail="Access denied. Admins only.")

    query = db.query(ReasonToDelete)

    if search:
        query = query.filter(ReasonToDelete.reason_text.ilike(f"%{search.strip()}%"))
    if min_count is not None:
        query = query.filter(ReasonToDelete.reason_counter >= min_count)

    if order_by_count:
        query = query.order_by(ReasonToDelete.reason_counter.desc(), ReasonToDelete.id_reason.asc())
    else:
        query = query.order_by(ReasonToDelete.id_reason.asc())

    return query.all()



