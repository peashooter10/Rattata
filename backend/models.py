# rattata backend/models.py
from sqlalchemy import Column, Integer, Numeric, String, ForeignKey, DateTime, Boolean, UniqueConstraint
from datetime import datetime,timezone
from database import Base, engine
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

class User(Base):
    __tablename__ = "Users"
    id_user = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(255), unique=True)
    email = Column(String(255), unique=True)
    password = Column(String(255))
    id_role = Column(Integer, ForeignKey("Roles.id_role"))

    activeUser = Column(Boolean, default=True) # if the user has not logged in for 30 days, the account will be deactivated
    deleteAccountRequestDate=Column(DateTime)
    
    primaryColor = Column(String(255), default="light")
    secondaryColor = Column(String(255), default="dark")

    loggedIn = Column(Boolean, default=False)

# the user_files table, made to manage the m-m relationship between users and files
class User_Files(Base):
    __tablename__ = "User_Files"
    id_user_files = Column(Integer, primary_key=True, autoincrement=True)
    id_user = Column(Integer, ForeignKey("Users.id_user"))
    id_file = Column(Integer, ForeignKey("Files.id_file"))

class User_Ingredient_Files(Base):
    __tablename__ = "User_Ingredient_Files"

    id_user_ingredient_files = Column (Integer,primary_key=True, autoincrement=True)

    id_UserIngredient = Column (Integer,ForeignKey("User_Ingredient.id_UserIngredient"))

    id_file = Column(Integer,
        ForeignKey("Files.id_file")
    )

# the user_files table, made to manage the m-m relationship between ingredients and files
class Ingredient_Files(Base):
    __tablename__ = "Ingredient_Files"
    id_ingredient_files = Column(Integer, primary_key=True, autoincrement=True)
    id_ingredient = Column(Integer, ForeignKey("Ingredient.id_ingredient"))
    id_file = Column(Integer, ForeignKey("Files.id_file"))

# the user_files table, made to manage the m-m relationship between recipes and files
class Reteta_Files(Base):
    __tablename__ = "Reteta_Files"
    id_reteta_files = Column(Integer, primary_key=True, autoincrement=True)
    id_reteta = Column(Integer, ForeignKey("retete.id_reteta"))
    id_file = Column(Integer, ForeignKey("Files.id_file"))
    
# the files table, data about the files
class File(Base):
    __tablename__ = "Files"
    id_file = Column(Integer, primary_key=True, autoincrement=True)
    file_name = Column(String(255), unique=True)
    id_type = Column(Integer, ForeignKey("Types.id_type"))
    file_path = Column(String(255), unique=True)
    file_size = Column(Integer)
    upload_time = Column(DateTime)

# the file types table, if i want to to filter the files
class Type(Base):
    __tablename__ = "Types"
    id_type = Column(Integer, primary_key=True, autoincrement=True)
    type_name = Column(String(255), unique=True)

class Role(Base):
    __tablename__ = "Roles"
    id_role = Column(Integer, primary_key=True, autoincrement=True)
    role_name = Column(String(255), unique=True)

class User_Ingredient(Base):
    __tablename__ = "User_Ingredient"

    id_UserIngredient = Column(Integer, primary_key=True, autoincrement=True)

    id_user = Column(Integer, ForeignKey("Users.id_user"))
    id_ingredient = Column(Integer, ForeignKey("Ingredient.id_ingredient"))

    descriereIngredient = Column(String(1024))
    pretIngredient = Column(Numeric(12, 4))
    dataExpirareIngredient = Column(DateTime)
    cantitateIngredient = Column(Numeric(10, 2))

    id_unitateMasuraIngredient = Column(
        Integer,
        ForeignKey("Unitate_Masura.id_unitate_masura")
    )

class Ingredient(Base):
    __tablename__ = "Ingredient"
    id_ingredient = Column(Integer, primary_key=True, autoincrement=True)
    numeIngredient = Column(String(255),unique=True)

class Unitate_Masura(Base):
    __tablename__ = "Unitate_Masura"
    id_unitate_masura = Column(Integer, primary_key=True, autoincrement=True)
    numeUnitateMasura = Column(String(255))
    tip = Column(String(20), nullable=False)          # "masa" / "volum" / "bucata"
    factor = Column(Numeric(12, 4), nullable=False)   # g=1, kg=1000, ml=1, l=1000, buc=1

class Lista_Cumparaturi(Base):
    __tablename__ = "Lista_Cumparaturi"
    id_lista_cumparaturi = Column(Integer, primary_key=True, autoincrement=True)
    id_userListaCumparaturi = Column(Integer, ForeignKey("Users.id_user"))
    numeListaCumparaturi = Column(String(255))
    descriereListaCumparaturi = Column(String(255))

class Lista_Cumparaturi_Ingredient(Base):
    __tablename__ = "Lista_Cumparaturi_Ingredient"
    id_ListaCumparaturiIngredient = Column(Integer, primary_key=True, autoincrement=True)
    id_lista_cumparaturi = Column(Integer, ForeignKey("Lista_Cumparaturi.id_lista_cumparaturi"))
    id_ingredient_de_cumparat = Column(Integer, ForeignKey("Ingredient_De_Cumparat.id_ingredient_de_cumparat"))

class Ingredient_De_Cumparat(Base):
    __tablename__ = "Ingredient_De_Cumparat"
    id_ingredient_de_cumparat = Column(Integer, primary_key=True, autoincrement=True)
    id_ingredient = Column(Integer, ForeignKey("Ingredient.id_ingredient"), nullable=False)
    cantitateIngredientDeCumparat = Column(Numeric(12, 4))
    id_unitateMasuraIngredientDeCumparat = Column(Integer, ForeignKey("Unitate_Masura.id_unitate_masura"))

class Categorie_Ingredient(Base):
    __tablename__ = "CategorieIngredient"
    id_CategorieIngredient = Column(Integer, primary_key=True, autoincrement=True)
    numeCategorieIngredient = Column(String(255))

class Cat_Ingrediente(Base):
    __tablename__ = "Cat_Ingrediente" 
    id_CatIngrediente = Column(Integer, primary_key=True, autoincrement=True)
    id_ingredient = Column(Integer, ForeignKey("Ingredient.id_ingredient"))
    id_CategorieIngredient = Column(Integer, ForeignKey("CategorieIngredient.id_CategorieIngredient")) 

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

    retetaPublica = Column(Boolean, default=False)

    numeReteta = Column(String(255))
    descriereReteta = Column(String(255))
    instructiuniReteta = Column(String(255))

    timpPreparare = Column(Integer)
    dificultate = Column(Integer)
    numarPortii = Column(Integer)
    pretReteta = Column(Numeric(10, 2))

    calorii=Column(Integer)
    proteine=Column(Integer)
    grasimi=Column(Integer)
    carbohidrati=Column(Integer)

class Ingr_Reteta(Base):
    __tablename__ = "Ingr_Reteta"
    id_IngrReteta = Column(Integer, primary_key=True, autoincrement=True)
    id_reteta = Column(Integer, ForeignKey("retete.id_reteta"))
    id_ingredient = Column(Integer, ForeignKey("Ingredient.id_ingredient"))

    cantitate = Column(Numeric(12, 3), nullable=False)
    id_unitate_masura = Column(Integer, ForeignKey("Unitate_Masura.id_unitate_masura"), nullable=False)

class Planificare(Base):
    __tablename__ = "Planificari"
    id_planificare = Column(Integer, primary_key=True, autoincrement=True)
    id_userPlanificare = Column(Integer, ForeignKey("Users.id_user"))
    numePlanificare = Column(String(255))
    descrierePlanificare = Column(String(255))
    inceputPlanificare = Column(DateTime)
    sfarsitPlanificare = Column(DateTime)
    pretPlanificare = Column(Numeric(10, 2))
    planificareRespectata = Column(Integer)
    bugetPlanificare = Column(Integer, ForeignKey("Bugete.id_buget"))

class Zi(Base):
    __tablename__ = "Zile"
    id_zi = Column(Integer, primary_key=True, autoincrement=True)
    id_planificare = Column(Integer, ForeignKey("Planificari.id_planificare"))  
    numeZi = Column(String(255))
    descriereZi = Column(String(255))
    numarMese = Column(Integer)
    pretZi = Column(Numeric(10, 2))

class Masa(Base):
    __tablename__ = "Mese"
    id_masa = Column(Integer, primary_key=True, autoincrement=True)
    id_zi = Column(Integer, ForeignKey("Zile.id_zi"))  
    numeMasa = Column(String(255))
    descriereMasa = Column(String(255))
    numarPortii = Column(Integer)
    pretMasa = Column(Numeric(10, 2))

class Masa_Reteta(Base):
    __tablename__ = "Masa_Reteta"
    id_MasaReteta = Column(Integer, primary_key=True, autoincrement=True)
    id_masa = Column(Integer, ForeignKey("Mese.id_masa"))
    id_reteta = Column(Integer, ForeignKey("retete.id_reteta"))

class Buget(Base):
    __tablename__ = "Bugete"
    id_buget = Column(Integer, primary_key=True, autoincrement=True)
    id_userBuget = Column(Integer, ForeignKey("Users.id_user"), nullable=False)
    numeBuget = Column(String(255))
    descriereBuget = Column(String(255))
    sumaBuget = Column(Numeric(10, 2), nullable=False)
    dataCreareBuget = Column(DateTime, nullable=False)
    dataExpirareBuget = Column(DateTime)
    recurentaBuget = Column(String(255))  # daily, weekly, monthly, yearly
    activBuget = Column(Boolean, default=True)

class Achizitie(Base):
    __tablename__ = "Achizitii"

    id_achizitie = Column(Integer, primary_key=True, autoincrement=True)
    id_user = Column(Integer, ForeignKey("Users.id_user"), nullable=False)
    dataAchizitie = Column(DateTime, nullable=False)
    numeMagazin = Column(String(255))
    sumaTotala = Column(Numeric(10, 2), nullable=False)
    descriereAchizitie = Column(String(1024))

class Achizitie_Ingredient(Base):
    __tablename__ = "Achizitie_Ingredient"

    id_achizitie_ingredient = Column(Integer, primary_key=True, autoincrement=True)

    id_achizitie = Column(Integer, ForeignKey("Achizitii.id_achizitie"), nullable=False)

    id_ingredient = Column(Integer, ForeignKey("Ingredient.id_ingredient"), nullable=False)

    cantitateCumparata = Column(Numeric(12, 4), nullable=False)
    id_unitate_masura = Column(Integer, ForeignKey("Unitate_Masura.id_unitate_masura"), nullable=False)

    pretUnitar = Column(Numeric(12, 4), nullable=False)
    pretTotal = Column(Numeric(12, 4), nullable=False)


class Istoric_Buget(Base):
    __tablename__ = "Istoric_Bugete"
    id_istoric_buget = Column(Integer, primary_key=True, autoincrement=True)
    id_buget = Column(Integer, ForeignKey("Bugete.id_buget"), nullable=False)
    id_user = Column(Integer, ForeignKey("Users.id_user"), nullable=False)

    # Opțional: legături spre entitățile din aplicație care au generat cheltuiala
    id_planificare = Column(Integer, ForeignKey("Planificari.id_planificare"), nullable=True)
    id_ingredient = Column(Integer, ForeignKey("Ingredient.id_ingredient"), nullable=True)

    # Pe ce s-au dus banii (ex: "Ingrediente", "Planificare", "Lista cumparaturi", "Snack/Fast-food", etc.)
    categorieCheltuiala = Column(String(255), nullable=False)
    descriereCheltuiala = Column(String(255))
    sumaCheltuita = Column(Numeric(12, 4), nullable=False)
    dataCheltuiala = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    id_achizitie = Column(Integer,ForeignKey("Achizitii.id_achizitie"),nullable=True)

class Rating(Base):
    __tablename__ = "ratings"
    id_rating = Column(Integer, primary_key=True, autoincrement=True)
    id_user = Column(Integer, ForeignKey("Users.id_user"))          
    id_reteta = Column(Integer, ForeignKey("retete.id_reteta"))  
    valoare = Column(Integer) # de la 1 - 10

    __table_args__ = (UniqueConstraint('id_user', 'id_reteta', name='_user_reteta_rating_uc'),)

class Warning(Base):
    __tablename__ = "warnings"
    id_warning = Column(Integer, primary_key=True, autoincrement=True)
    id_user = Column(Integer, ForeignKey("Users.id_user"))          
    id_reteta = Column(Integer, ForeignKey("retete.id_reteta"), nullable=True) 
    motiv = Column(String(255))                                      
    data_creare = Column(DateTime, default=lambda: datetime.now(timezone.utc))     
    activ = Column(Boolean, default=True)

class Feedback(Base):
    __tablename__ = "feedback"
    id_feedback = Column(Integer, primary_key=True, autoincrement=True)
    id_user = Column(Integer, ForeignKey("Users.id_user"))
    topic = Column(String(255))          
    mesaj = Column(String(1024))                                      
    data_creare = Column(DateTime, default=lambda: datetime.now(timezone.utc))                              

class ReasonToDelete(Base):
    __tablename__ = "reason_to_delete_account"
    id_reason = Column(Integer, primary_key=True, autoincrement=True)
    reason_text = Column(String(255), unique=True)
    reason_counter = Column(Integer, default=0)
    
Base.metadata.create_all(bind=engine)
