# seed.py (în rădăcina backend-ului, rulezi cu: python seed.py)
from database import SessionLocal
from models import Ingredient, Unitate_Masura, Role, ReasonToDelete

# (nume, tip, factor față de unitatea de bază: g / ml / bucată)
UNITS = [
    ("grams", "masa", 1),
    ("kilograms", "masa", 1000),
    ("milliliters", "volum", 1),
    ("liters", "volum", 1000),
    ("cups", "volum", 250),
    ("tablespoons", "volum", 15),
    ("teaspoons", "volum", 5),
    ("pieces", "bucata", 1),
]

INGREDIENTS = [
    # cămară
    "flour", "sugar", "brown sugar", "salt", "black pepper", "paprika",
    "baking powder", "baking soda", "yeast", "cocoa powder", "vanilla extract",
    "rice", "pasta", "oats", "bread", "breadcrumbs", "beans", "lentils",
    "sunflower oil", "olive oil", "vinegar", "honey", "tomato paste",
    # lactate și ouă
    "milk", "butter", "sour cream", "yogurt", "cheese", "parmesan", "eggs",
    # carne și pește
    "chicken breast", "ground beef", "pork", "fish",
    # legume și fructe
    "potatoes", "onion", "garlic", "carrots", "tomatoes", "bell pepper",
    "cucumber", "mushrooms", "parsley", "dill", "lemon", "apple", "banana",
]


def seed_units_of_measure():
    db = SessionLocal()
    try:
        for nume, tip, factor in UNITS:
            unitate = (
                db.query(Unitate_Masura)
                .filter(Unitate_Masura.numeUnitateMasura == nume)
                .first()
            )
            if not unitate:
                unitate = Unitate_Masura(numeUnitateMasura=nume)
                db.add(unitate)
            # completează și unitățile care există deja
            unitate.tip = tip
            unitate.factor = factor
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

def seed_ingredients():
    db = SessionLocal()
    try:
        existente = {nume.lower() for (nume,) in db.query(Ingredient.numeIngredient)}
        for nume in INGREDIENTS:
            if nume.lower() not in existente:
                db.add(Ingredient(numeIngredient=nume))
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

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


if __name__ == "__main__":
    seed_units_of_measure()
    seed_ingredients()
    seed_roles()
    seed_reasons_to_delete()
    print("Seed terminat.")