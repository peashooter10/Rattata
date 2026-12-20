from fastapi import APIRouter, HTTPException, Request

from database import SessionLocal
from models import Role, User
from Users.utils import UserInfo, hash_password, check_email, check_password

router = APIRouter()

@router.post("/create_account", tags=["user account"])
def create_account(user: UserInfo, request: Request):
    db = SessionLocal()
    try:
        existing_username = db.query(User).filter(User.username == user.username).first()
        if existing_username:
            raise HTTPException(status_code=400, detail="Username already exists")

        existing_email = db.query(User).filter(User.email == user.username).first()
        if existing_email:
            raise HTTPException(status_code=400, detail="Email already exists")

        # checking if the email and password are valid
        if not check_email(user.email):
            raise HTTPException(status_code=400, detail="Invalid email format")

        if not check_password(user.password):
            raise HTTPException(status_code=400, detail="Password must be 8-16 characters long, contain at least one uppercase letter, one lowercase letter, one digit, and one special character")

        new_user = User(
            username=user.username,
            email=user.email,
            id_role=3,
            password=hash_password(user.password)
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        return {
            "message": "User created successfully",
            "username": new_user.username,
            "email": new_user.email,
            "role": new_user.id_role
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"ERROR: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()