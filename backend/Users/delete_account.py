from fastapi import APIRouter, HTTPException, Depends, status

from database import SessionLocal
from models import User
from Users.utils import UserInfo, verify_password
from Users.auth import oauth2_scheme

router = APIRouter()

@router.get("/protected")
def protected_route(token: str = Depends(oauth2_scheme)):
    return {"token": token}

@router.post("/delete_account",tags=["user account"])
def delete_account(user: UserInfo):
    db = SessionLocal()
    try:
        existing_email = db.query(User).filter(User.email == user.email).first()
        if not existing_email:
            raise HTTPException(status_code=400, detail="The email does not exist")

        if not verify_password(user.password, existing_email.password):
            raise HTTPException(status_code=400, detail="The password isn't correct")

        db.delete(existing_email)

        db.commit()

        return {"message": "User deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()