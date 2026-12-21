# sections/ingredients.py
from datetime import datetime
from decimal import Decimal
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import func
from sqlalchemy.orm import Session

from database import get_db
from models import User, Ingredient, User_Ingredient, Unitate_Masura
from Sections.stoc import adauga_in_stoc, sterge_lot
from Users.auth import get_current_user

router = APIRouter()


class IngredientCreate(BaseModel):
    id_ingredient: int
    cantitateIngredient: Decimal = Field(gt=0)
    unitateMasura: str
    descriereIngredient: Optional[str] = Field(None, max_length=1024)
    pretIngredient: Optional[Decimal] = Field(None, ge=0)  # preț pe unitate
    dataExpirareIngredient: Optional[datetime] = None


class IngredientUpdate(BaseModel):
    cantitateIngredient: Optional[Decimal] = Field(None, gt=0)
    unitateMasura: Optional[str] = None
    descriereIngredient: Optional[str] = Field(None, max_length=1024)
    pretIngredient: Optional[Decimal] = Field(None, ge=0)
    dataExpirareIngredient: Optional[datetime] = None


class IngredientResponse(BaseModel):
    id_UserIngredient: int  # cu ăsta faci update și delete
    id_ingredient: int
    numeIngredient: str
    cantitateIngredient: Decimal
    unitateMasura: str
    descriereIngredient: Optional[str]
    pretIngredient: Optional[Decimal]
    dataExpirareIngredient: Optional[datetime]

def utilizator_curent(current_user: dict = Depends(get_current_user),
                      db: Session = Depends(get_db)) -> User:
    if current_user.get("role_name") == "admin":
        raise HTTPException(403, "Access denied, users and moderators only.")
    user = db.query(User).filter(User.username == current_user["username"]).first()
    if not user:
        raise HTTPException(404, "User not found.")
    return user


def gaseste_unitate(db: Session, nume: str) -> Unitate_Masura:
    unitate = db.query(Unitate_Masura).filter(
        func.lower(Unitate_Masura.numeUnitateMasura) == nume.strip().lower()
    ).first()
    if not unitate:
        raise HTTPException(404, "Unitatea de masura nu exista.")
    return unitate


def lotul_meu(db: Session, id_user: int, id_lot: int) -> User_Ingredient:
    lot = db.query(User_Ingredient).filter(
        User_Ingredient.id_UserIngredient == id_lot,
        User_Ingredient.id_user == id_user,
    ).first()
    if not lot:
        raise HTTPException(404, "Ingredient not found.")
    return lot


def interogare_loturi(db: Session, id_user: int):
    return (
        db.query(User_Ingredient, Ingredient.numeIngredient, Unitate_Masura.numeUnitateMasura)
        .join(Ingredient, Ingredient.id_ingredient == User_Ingredient.id_ingredient)
        .join(Unitate_Masura,
              Unitate_Masura.id_unitate_masura == User_Ingredient.id_unitateMasuraIngredient)
        .filter(User_Ingredient.id_user == id_user)
    )


def ca_raspuns(lot: User_Ingredient, nume: str, unitate: str) -> IngredientResponse:
    return IngredientResponse(
        id_UserIngredient=lot.id_UserIngredient,
        id_ingredient=lot.id_ingredient,
        numeIngredient=nume,
        cantitateIngredient=lot.cantitateIngredient,
        unitateMasura=unitate,
        descriereIngredient=lot.descriereIngredient,
        pretIngredient=lot.pretIngredient,
        dataExpirareIngredient=lot.dataExpirareIngredient,
    )


def raspuns_lot(db: Session, id_user: int, id_lot: int) -> IngredientResponse:
    rand = interogare_loturi(db, id_user).filter(
        User_Ingredient.id_UserIngredient == id_lot
    ).one()
    return ca_raspuns(*rand)


@router.get("/ingredients/catalog", tags=["ingredients"])
def cauta_in_catalog(cauta: str = "", user: User = Depends(utilizator_curent),
                     db: Session = Depends(get_db)):
    rezultate = (
        db.query(Ingredient)
        .filter(Ingredient.numeIngredient.ilike(f"%{cauta.strip()}%"))
        .order_by(Ingredient.numeIngredient)
        .limit(20)
        .all()
    )
    return [{"id_ingredient": i.id_ingredient, "numeIngredient": i.numeIngredient}
            for i in rezultate]


@router.get("/units", tags=["ingredients"])
def get_units(user: User = Depends(utilizator_curent), db: Session = Depends(get_db)):
    return [{"id": u.id_unitate_masura, "nume": u.numeUnitateMasura}
            for u in db.query(Unitate_Masura).all()]


@router.get("/ingredients/all_ingredients",
            response_model=list[IngredientResponse], tags=["ingredients"])
def get_user_ingredients(user: User = Depends(utilizator_curent),
                         db: Session = Depends(get_db)):
    return [ca_raspuns(*rand) for rand in interogare_loturi(db, user.id_user).all()]


@router.post("/ingredient/add_ingredient", status_code=201,
             response_model=IngredientResponse, tags=["ingredients"])
def add_ingredient(payload: IngredientCreate, user: User = Depends(utilizator_curent),
                   db: Session = Depends(get_db)):
    if not db.get(Ingredient, payload.id_ingredient):
        raise HTTPException(404, "Ingredientul nu exista.")
    unitate = gaseste_unitate(db, payload.unitateMasura)

    lot = adauga_in_stoc(
        db, user.id_user, payload.id_ingredient, payload.cantitateIngredient,
        unitate.id_unitate_masura, payload.pretIngredient,
        payload.dataExpirareIngredient, payload.descriereIngredient,
    )
    db.commit()
    return raspuns_lot(db, user.id_user, lot.id_UserIngredient)


@router.put("/ingredients/update/{user_ingredient_id}",
            response_model=IngredientResponse, tags=["ingredients"])
def update_ingredient(user_ingredient_id: int, payload: IngredientUpdate,
                      user: User = Depends(utilizator_curent),
                      db: Session = Depends(get_db)):
    lot = lotul_meu(db, user.id_user, user_ingredient_id)

    date = payload.model_dump(exclude_unset=True)
    for camp in ("cantitateIngredient", "unitateMasura"):
        if camp in date and date[camp] is None:
            raise HTTPException(422, f"{camp} nu poate fi null.")

    if "unitateMasura" in date:
        lot.id_unitateMasuraIngredient = gaseste_unitate(
            db, date.pop("unitateMasura")).id_unitate_masura

    for camp, valoare in date.items():
        setattr(lot, camp, valoare)

    db.commit()
    return raspuns_lot(db, user.id_user, user_ingredient_id)


@router.delete("/ingredients/delete/{user_ingredient_id}",
               status_code=204, tags=["ingredients"])
def delete_ingredient(user_ingredient_id: int, user: User = Depends(utilizator_curent),
                      db: Session = Depends(get_db)):
    sterge_lot(db, lotul_meu(db, user.id_user, user_ingredient_id))
    db.commit()