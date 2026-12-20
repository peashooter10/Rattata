# rattata sections/ingredients
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr
from sqlalchemy import func

from database import SessionLocal, get_db
from models import User, Ingredient, User_Ingredient, Unitate_Masura, Categorie_Ingredient, Cat_Ingrediente, Ingredient_Files, File

from Users.auth import get_current_user
from Users.utils import check_password, hash_password
from decimal import Decimal
from datetime import datetime

class IngredientCreate(BaseModel):
    numeIngredient: str
    descriereIngredient: str
    pretIngredient: Decimal
    dataExpirareIngredient: datetime
    cantitateIngredient: Decimal
    unitateMasura: str

class IngredientResponse(BaseModel):
    id_ingredient: int
    numeIngredient: str
    descriereIngredient: str
    pretIngredient: Decimal
    dataExpirareIngredient: datetime
    cantitateIngredient: Decimal
    unitateMasura: str

router = APIRouter()

@router.get(
    "/ingredients/all_ingredients",
    response_model=list[IngredientResponse],
    tags=["ingredients"]
)
def get_user_ingredients(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.get("role_name") != "user":
        raise HTTPException(
            status_code=403,
            detail="Access denied. Users only."
        )

    try:
        # Identificăm utilizatorul pe baza token-ului
        user = db.query(User).filter(
            User.username == current_user["username"]
        ).first()

        if not user:
            raise HTTPException(
                status_code=404,
                detail="User not found."
            )

        rezultate = (
            db.query(Ingredient, User_Ingredient, Unitate_Masura)
            .join(
                User_Ingredient,
                Ingredient.id_ingredient == User_Ingredient.id_ingredient
            )
            .join(
                Unitate_Masura,
                User_Ingredient.id_unitateMasuraIngredient ==
                Unitate_Masura.id_unitate_masura
            )
            .filter(User_Ingredient.id_user == user.id_user)
            .all()
        )

        return [
            {
                "id_ingredient": ingredient.id_ingredient,
                "numeIngredient": ingredient.numeIngredient,
                "descriereIngredient": user_ingredient.descriereIngredient,
                "pretIngredient": user_ingredient.pretIngredient,
                "cantitateIngredient": user_ingredient.cantitateIngredient,
                "dataExpirareIngredient": user_ingredient.dataExpirareIngredient,
                "unitateMasura": unitate.numeUnitateMasura
            }
            for ingredient, user_ingredient, unitate in rezultate
        ]

    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Internal server error."
        )

@router.get("/units", tags=["ingredients"])
def get_units(current_user: dict = Depends(get_current_user)):

    if current_user.get("role_name")=="admin":
        raise HTTPException(status_code=403, details="Access not permited, only users and mods")

    db=SessionLocal()
    try:
        unitati = db.query(Unitate_Masura).all()

        return [
            {
                "id": unitate.id_unitate_masura,
                "nume": unitate.numeUnitateMasura
            }
            for unitate in unitati
        ]
    finally:
        db.close()

@router.post("/ingredient/add_ingredient/{id_user}", tags=["ingredients"])
def add_ingredient(
    id_user: int,
    payload: IngredientCreate,
    current_user: dict = Depends(get_current_user)
):
    if current_user.get("role_name") == "admin":
        raise HTTPException(status_code=403,detail="Access denied! Users or mods only")
    
    db=SessionLocal()

    try:
        # verific daca user-ul exista
        user = db.query(User).filter(User.id_user == id_user).first()

        if not user:
            raise HTTPException(
                status_code=404,
                detail="The user does not exist"
            )

        # looking for the ingredient
        existing_ingredient = db.query(Ingredient).filter(Ingredient.numeIngredient == payload.numeIngredient).first()

        # if it doesn't exist i create it
        if not existing_ingredient:

            existing_ingredient = Ingredient(
                numeIngredient=payload.numeIngredient,
            )

            db.add(existing_ingredient)
            db.flush()

        # checking the measure unit
        unitate = db.query(Unitate_Masura).filter(
            func.lower(Unitate_Masura.numeUnitateMasura) ==
            payload.unitateMasura.strip().lower()
        ).first()

        if not unitate:
            raise HTTPException(
                status_code=404,
                detail="The measure unit does not exist"
            )

        # i create the link between a user and the ingredient
        new_user_ingredient = User_Ingredient(
            id_user=id_user,
            id_ingredient=existing_ingredient.id_ingredient,
            descriereIngredient=payload.descriereIngredient,
            pretIngredient=payload.pretIngredient,
            dataExpirareIngredient=payload.dataExpirareIngredient,
            cantitateIngredient=payload.cantitateIngredient,
            id_unitateMasuraIngredient=unitate.id_unitate_masura
        )

        db.add(new_user_ingredient)

        db.commit()

        return {
            "message": "Ingredient adaugat cu succes!",
            "id_ingredient": existing_ingredient.id_ingredient
        }

    except Exception:
        db.rollback()
        raise


