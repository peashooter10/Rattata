from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Boolean
from database import Base, engine
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from database import SessionLocal
from models import Role,ReasonToDelete
from pydantic import BaseModel

def seed_roles():
    db = SessionLocal()
    try:
        for role_name in ["admin", "mod", "user"]:
            if not db.query(Role).filter(Role.role_name == role_name).first():
                db.add(Role(role_name=role_name))
        db.commit()
    finally:
        db.close()

def seed_reasons_to_delete():
    reasons = [
        "I no longer want to use the service",
        "It's too expensive",
        "It's not easy to use",
    ]

    db = SessionLocal()
    try:
        for reason_str in reasons:
            exists = (
                db.query(ReasonToDelete)
                .filter(ReasonToDelete.reason_text == reason_str)
                .first()
            )
            if not exists:
                db.add(ReasonToDelete(reason_text=reason_str))
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
        
seed_roles()
seed_reasons_to_delete()