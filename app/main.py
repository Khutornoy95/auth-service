from fastapi import FastAPI
from app.api.v1 import auth, users
from app.db import models
from app.db.session import engine
from app.core.config import settings

# Create tables automatically on startup
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.PROJECT_NAME)

app.include_router(auth.router)
app.include_router(users.router)
