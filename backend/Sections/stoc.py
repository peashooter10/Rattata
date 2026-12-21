from datetime import date, datetime, time
from decimal import Decimal

from sqlalchemy import or_
from sqlalchemy.orm import Session

from models import User_Ingredient, User_Ingredient_Files, Unitate_Masura


def adauga_in_stoc(db: Session, id_user: int, id_ingredient: int, cantitate: Decimal,
                   id_unitate: int, pret: Decimal = None, data_expirare: datetime = None,
                   descriere: str = None) -> User_Ingredient:
    """Creează un lot nou. pret = preț pe o unitate (ex: lei / kg)."""
    lot = User_Ingredient(
        id_user=id_user,
        id_ingredient=id_ingredient,
        cantitateIngredient=cantitate,
        id_unitateMasuraIngredient=id_unitate,
        pretIngredient=pret,
        dataExpirareIngredient=data_expirare,
        descriereIngredient=descriere,
    )
    db.add(lot)
    db.flush()
    return lot


def sterge_lot(db: Session, lot: User_Ingredient) -> None:
    # întâi legăturile cu fișiere, altfel se încalcă foreign key-ul
    db.query(User_Ingredient_Files).filter(
        User_Ingredient_Files.id_UserIngredient == lot.id_UserIngredient
    ).delete()
    db.delete(lot)


def consuma_din_stoc(db: Session, id_user: int, id_ingredient: int,
                     cantitate: Decimal, id_unitate: int) -> Decimal:
    ceruta = db.get(Unitate_Masura, id_unitate)
    ramas = cantitate * ceruta.factor  # în unitatea de bază (g, ml, buc)
    azi = datetime.combine(date.today(), time.min)
    expira = User_Ingredient.dataExpirareIngredient

    loturi = (
        db.query(User_Ingredient, Unitate_Masura)
        .join(Unitate_Masura,
              User_Ingredient.id_unitateMasuraIngredient == Unitate_Masura.id_unitate_masura)
        .filter(
            User_Ingredient.id_user == id_user,
            User_Ingredient.id_ingredient == id_ingredient,
            Unitate_Masura.tip == ceruta.tip,
            or_(expira.is_(None), expira >= azi),
        )
        .order_by(expira.is_(None), expira)
        .all()
    )

    for lot, unitate in loturi:
        if ramas <= 0:
            break
        disponibil = lot.cantitateIngredient * unitate.factor
        luat = min(disponibil, ramas)
        ramas -= luat
        if luat == disponibil:
            sterge_lot(db, lot)
        else:
            lot.cantitateIngredient = (disponibil - luat) / unitate.factor

    db.flush()
    return ramas / ceruta.factor