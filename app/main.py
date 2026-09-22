from fastapi import FastAPI

from app.database.connection import Base, engine, seed_database
from app.models.user_model import User
from app.routes import user_routes


Base.metadata.create_all(bind=engine)
seed_database()

app = FastAPI(
    title="device_systems API",
    description="API REST para la gestión de usuarios del sistema device_systems",
    version="2.0.0",
    contact={
        "name": "Equipo device_systems",
        "email": "soporte@device-systems.example",
    },
)

app.include_router(user_routes.router)

@app.get("/")
def read_root():
    return {"message": "Bienvenido a la API REST de device_systems"}