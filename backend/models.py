from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Boolean, UniqueConstraint
from datetime import datetime
from database import Base, engine
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

class User(Base):
    __tablename__ = "Users"
    id_user = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(255), unique=True)
    email = Column(String(255), unique=True)
    password = Column(String(255))
    ordineLayout = Column(String(255), default="list")
    culoriLayout = Column(String(255), default="light")
    id_role = Column(Integer, ForeignKey("Roles.id_role"))
    activeUser = Column(Boolean, default=True)
    deleteAccountRequestDate=Column(DateTime)

class Role(Base):
    __tablename__ = "Roles"
    id_role = Column(Integer, primary_key=True, autoincrement=True)
    role_name = Column(String(255), unique=True)

class User_Ingredient(Base):
    __tablename__ = "User_Ingredient" 
    id_UserIngredient = Column(Integer, primary_key=True, autoincrement=True)
    id_user = Column(Integer, ForeignKey("Users.id_user"))
    id_ingredient = Column(Integer, ForeignKey("Ingredient.id_ingredient"))

class Ingredient(Base):
    __tablename__ = "Ingredient"
    id_ingredient = Column(Integer, primary_key=True, autoincrement=True)
    numeIngredient = Column(String(255))
    descriereIngredient = Column(String(255))
    pretIngredient = Column(Integer)

class Categorie_Ingredient(Base):
    __tablename__ = "CategorieIngredient"
    id_CategorieIngredient = Column(Integer, primary_key=True, autoincrement=True)
    numeCategorieIngredient = Column(String(255))
    descriereCategorieIngredient = Column(String(255))

class Cat_Ingrediente(Base):
    __tablename__ = "Cat_Ingrediente" 
    id_CatIngrediente = Column(Integer, primary_key=True, autoincrement=True)
    id_ingredient = Column(Integer, ForeignKey("Ingredient.id_ingredient"))
    id_CategorieIngredient = Column(Integer, ForeignKey("CategorieIngredient.id_CategorieIngredient")) # Corectat după __tablename__

class Categorie_Reteta(Base):
    __tablename__ = "CategorieReteta"
    id_CategorieReteta = Column(Integer, primary_key=True, autoincrement=True)
    numeCategorieReteta = Column(String(255))
    descriereCategorieReteta = Column(String(255))

class Cat_Reteta(Base):
    __tablename__ = "Cat_Reteta"
    id_CatReteta = Column(Integer, primary_key=True, autoincrement=True)
    id_reteta = Column(Integer, ForeignKey("retete.id_reteta"))
    id_CategorieReteta = Column(Integer, ForeignKey("CategorieReteta.id_CategorieReteta")) # Corectat după __tablename__

class Reteta(Base):
    __tablename__ = "retete"
    id_reteta = Column(Integer, primary_key=True, autoincrement=True)
    id_userFacutReteta = Column(Integer, ForeignKey("Users.id_user"))
    numeReteta = Column(String(255))
    descriereReteta = Column(String(255))
    numarPortii = Column(Integer)

class Ingr_Reteta(Base):
    __tablename__ = "Ingr_Reteta"
    id_IngrReteta = Column(Integer, primary_key=True, autoincrement=True)
    id_reteta = Column(Integer, ForeignKey("retete.id_reteta"))
    id_ingredient = Column(Integer, ForeignKey("Ingredient.id_ingredient"))

class Planificare(Base):
    __tablename__ = "Planificari"
    id_planificare = Column(Integer, primary_key=True, autoincrement=True)
    id_userPlanificare = Column(Integer, ForeignKey("Users.id_user"))
    numePlanificare = Column(String(255))
    descrierePlanificare = Column(String(255))
    inceputPlanificare = Column(DateTime)
    sfarsitPlanificare = Column(DateTime)
    pretPlanificare = Column(Integer)

class Zi(Base):
    __tablename__ = "Zile"
    id_zi = Column(Integer, primary_key=True, autoincrement=True)
    id_planificare = Column(Integer, ForeignKey("Planificari.id_planificare"))  
    numeZi = Column(String(255))
    descriereZi = Column(String(255))
    numarMese = Column(Integer)
    pretZi = Column(Integer)

class Masa(Base):
    __tablename__ = "Mese"
    id_masa = Column(Integer, primary_key=True, autoincrement=True)
    id_zi = Column(Integer, ForeignKey("Zile.id_zi"))  
    numeMasa = Column(String(255))
    descriereMasa = Column(String(255))
    numarPortii = Column(Integer)
    pretMasa = Column(Integer)

class Masa_Reteta(Base):
    __tablename__ = "Masa_Reteta"
    id_MasaReteta = Column(Integer, primary_key=True, autoincrement=True)
    id_masa = Column(Integer, ForeignKey("Mese.id_masa"))
    id_reteta = Column(Integer, ForeignKey("retete.id_reteta"))

class Buget(Base):
    __tablename__ = "Bugete"
    id_buget = Column(Integer, primary_key=True, autoincrement=True)
    id_userBuget = Column(Integer, ForeignKey("Users.id_user"))
    numeBuget = Column(String(255))
    descriereBuget = Column(String(255))
    sumaBuget = Column(Integer)
    dataCreareBuget = Column(DateTime)
    dataExpirareBuget = Column(DateTime)

class Rating(Base):
    __tablename__ = "ratings"
    id_rating = Column(Integer, primary_key=True, autoincrement=True)
    id_user = Column(Integer, ForeignKey("Users.id_user"))          
    id_reteta = Column(Integer, ForeignKey("retete.id_reteta"))  
    valoare = Column(Integer) # de la 1 - 5 
    comentariu = Column(String(255), nullable=True)
    data_creare = Column(DateTime, default=datetime.utcnow)

    # un user poate da rating o singura data unei retete
    __table_args__ = (
        UniqueConstraint('id_user', 'id_reteta', name='_user_reteta_rating_uc'),
    )

class Warning(Base):
    __tablename__ = "warnings"
    id_warning = Column(Integer, primary_key=True, autoincrement=True)
    id_user = Column(Integer, ForeignKey("Users.id_user"))          
    id_reteta = Column(Integer, ForeignKey("retete.id_reteta"), nullable=True) 
    motiv = Column(String(255))                                      
    data_creare = Column(DateTime, default=datetime.utcnow)          
    activ = Column(Boolean, default=True)                            

Base.metadata.create_all(bind=engine)