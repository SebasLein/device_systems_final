# Device Systems ? API REST Segura de Gesti?n de Dispositivos y Pr?stamos

API REST backend desarrollada con **FastAPI**, **SQLAlchemy 2.0** y **Alembic** para administrar usuarios, inventario de dispositivos y pr?stamos con controles de seguridad de nivel productivo (OAuth2/JWT, RBAC, rate limiting y trazabilidad por petici?n).

## Stack Tecnol?gico

* **Framework y Validaci?n:** Python 3.11+, FastAPI, Uvicorn, Pydantic v2 (`EmailStr`, validadores de complejidad de contrase?as y separaci?n de contratos entrada/salida).
* **Persistencia y Migraciones:** SQLAlchemy 2.0 (relaciones `1:N` y consultas `JOIN` con `joinedload`), Alembic (migraciones versionadas preservando datos existentes), SQLite (configurable v?a `DATABASE_URL`).
* **Seguridad y Observabilidad:** OAuth2 + JWT (`python-jose`), hashing `bcrypt` (`passlib`), RBAC (`admin`, `support`, `user`), SlowAPI (rate limiting), CORS por or?genes expl?citos y middleware HTTP (`X-Request-ID`, `X-Process-Time`, `X-App-Name`).

## Estructura del Proyecto

```text
device_systems_final/
??? alembic/
?   ??? env.py                   # Configuraci?n de migraciones
?   ??? versions/                # Revisiones versionadas de esquema
??? app/
?   ??? main.py                  # Instancia FastAPI, CORS, SlowAPI y middleware de trazabilidad
?   ??? auth/                    # Rutas de autenticaci?n, JWT/bcrypt y rate limiter
?   ??? database/                # Motor SQLAlchemy, sesiones y seed inicial
?   ??? dependencies/            # Inyecci?n de dependencias con Depends() (DB, servicios y RBAC)
?   ??? models/                  # Modelos ORM (User, Device, Loan) con constraints y FKs
?   ??? routes/                  # Endpoints REST (users, devices, loans)
?   ??? schemas/                 # Contratos Pydantic v2 (Create, Update, Patch, Response)
?   ??? services/                # Reglas de negocio y transacciones
??? .env.example                 # Variables de entorno requeridas
??? requirements.txt
```

## Caracter?sticas Clave de Ingenier?a

* **Control transaccional de pr?stamos:** `LoanService.create_loan` utiliza un `UPDATE` condicional at?mico (`is_available = True`) para evitar pr?stamos simult?neos del mismo dispositivo (`409 Conflict`).
* **Integridad referencial protegida:** Impide eliminar usuarios o dispositivos con historial de pr?stamos (`409 Conflict`) y bloquea liberar un dispositivo con pr?stamo activo.
* **Autorizaci?n granular (RBAC):**
  * `admin`: gesti?n completa de usuarios, dispositivos y pr?stamos.
  * `support`: gesti?n de dispositivos y control/devoluci?n de pr?stamos.
  * `user`: consulta de perfil propio y solicitud/consulta exclusiva de sus propios pr?stamos.
* **Rate Limiting (SlowAPI):** `/auth/login` (`5/min`), `/auth/register` (`3/min`), `/users` (`30/min`), `/loans` (`10/min`).

## Endpoints Principales

| Grupo | M?todos y Rutas | Descripci?n |
| :--- | :--- | :--- |
| **Auth** | `POST /auth/register`, `POST /auth/login`, `GET /auth/me` | Registro seguro, login JSON/OAuth2 y perfil autenticado |
| **Users** | `GET/POST /users`, `GET/PUT/PATCH/DELETE /users/{id}` | CRUD con filtros por rol/estado, ordenamiento y protecci?n admin |
| **Devices** | `GET/POST /devices`, `GET/PUT/PATCH/DELETE /devices/{id}` | Cat?logo con b?squeda, filtros y control de disponibilidad |
| **Loans** | `GET/POST /loans`, `GET /loans/details`, `PATCH /loans/{id}/return`, `GET /users/{id}/loans`, `GET /devices/{id}/loans` | Registro, devoluciones, estado vencido y consultas relacionales con `JOIN` |

## C?mo Ejecutar Localmente

```bash
pip install -r requirements.txt
copy .env.example .env     # Definir un SECRET_KEY seguro
alembic upgrade head
uvicorn app.main:app --reload
```

* **Swagger UI:** `[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)`
* **ReDoc:** `[http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)`

## Video Demostrativo

* Demostraci?n funcional de seguridad, autenticaci?n OAuth2/JWT, RBAC, CORS y rate limiting: [https://youtu.be/19KnasfEnxU](https://youtu.be/19KnasfEnxU)
