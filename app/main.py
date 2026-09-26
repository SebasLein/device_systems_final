from fastapi import FastAPI

from app.database.connection import seed_database
import app.models
from app.routes import device_routes, loan_routes, user_routes


seed_database()

app = FastAPI(
    title="device_systems API",
    description="API REST para usuarios, dispositivos y préstamos de device_systems",
    version="3.0.0",
    openapi_tags=[
        {"name": "Users", "description": "Gestión de usuarios."},
        {"name": "Devices", "description": "Catálogo de dispositivos."},
        {"name": "Loans", "description": "Préstamos, devoluciones y consultas relacionadas."},
    ],
    contact={
        "name": "Equipo device_systems",
        "email": "soporte@device-systems.example",
    },
)

app.include_router(user_routes.router)
app.include_router(device_routes.router)
app.include_router(loan_routes.router)

@app.get("/")
def read_root():
    return {"message": "Bienvenido a la API REST de device_systems"}