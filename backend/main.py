import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware

from database import SessionLocal, engine
import models

from Users.create_account import router as create_account_router
from Users.delete_account import router as delete_account_router
from Users.login import router as login_router
from Users.logout import router as logout_router

from Roles.admin import router as admin_router
from Roles.user import router as user_router

from Sections.ingredients import router as ingredients_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    models.Base.metadata.create_all(bind=engine)
    yield
    db = SessionLocal()
    try:
        if hasattr(models.User, "loggedIn"):
            db.query(models.User).update({models.User.loggedIn: False})
            db.commit()
            print("Logged out all users on shutdown.")
    except Exception as e:
        db.rollback()
        print("Failed to clear user logins on shutdown:", e)
    finally:
        db.close()


app = FastAPI(lifespan=lifespan)

SESSION_SECRET_KEY = os.getenv("SESSION_SECRET_KEY", "!secret")

app.add_middleware(SessionMiddleware, secret_key=SESSION_SECRET_KEY)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(create_account_router)
app.include_router(login_router)
app.include_router(logout_router)
app.include_router(delete_account_router)

app.include_router(admin_router)
app.include_router(user_router)

app.include_router(ingredients_router)


@app.get("/", tags=["root"])
async def root():
    return {"the server works :)"}