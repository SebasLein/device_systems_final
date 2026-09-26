import logging
import re
import time
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.auth.auth_routes import router as auth_router
from app.auth.rate_limiter import limiter
from app.database.connection import seed_database
import app.models
from app.routes import device_routes, loan_routes, user_routes


logger = logging.getLogger("device_systems.requests")
logger.setLevel(logging.INFO)
if not logger.handlers:
    logger.addHandler(logging.StreamHandler())
logger.propagate = False
seed_database()

app = FastAPI(
    title="device_systems API",
    description="API REST para usuarios, dispositivos y préstamos de device_systems",
    version="3.0.0",
    openapi_tags=[
        {"name": "Auth", "description": "Registro, autenticación y perfil."},
        {"name": "Users", "description": "Gestión de usuarios."},
        {"name": "Devices", "description": "Catálogo de dispositivos."},
        {"name": "Loans", "description": "Préstamos, devoluciones y consultas relacionadas."},
        {"name": "Security", "description": "Recursos protegidos y controles de seguridad."},
    ],
    contact={
        "name": "Equipo device_systems",
        "email": "soporte@device-systems.example",
    },
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_request_metadata(request: Request, call_next):
    started_at = time.perf_counter()
    incoming_request_id = request.headers.get("X-Request-ID", "")
    request_id = (
        incoming_request_id
        if len(incoming_request_id) <= 128
        and re.fullmatch(r"[A-Za-z0-9._:-]+", incoming_request_id)
        else str(uuid4())
    )
    response_status = 500
    try:
        response = await call_next(request)
        response_status = response.status_code
        response.headers["X-App-Name"] = "device_systems"
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time"] = f"{time.perf_counter() - started_at:.6f}"
        return response
    finally:
        logger.info(
            "request method=%s path=%s status=%s request_id=%s",
            request.method,
            request.url.path,
            response_status,
            request_id,
        )


app.include_router(auth_router)
app.include_router(user_routes.router)
app.include_router(device_routes.router)
app.include_router(loan_routes.router)

@app.get("/")
def read_root():
    return {"message": "Bienvenido a la API REST de device_systems"}