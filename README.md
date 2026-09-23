# device_systems

API REST desarrollada con **FastAPI** para gestionar usuarios del sistema `device_systems`.

Proyecto elaborado como evidencia de aprendizaje **GA1-220501096-01-AA1-EV09 – FastAPI con SQLAlchemy**.

---

## Descripción

`device_systems` es un backend construido con FastAPI que expone un CRUD completo para el recurso `users`. La API permite:

- Listar usuarios, con filtros por **rol** y **estado activo/inactivo**.
- Consultar un usuario específico por su **ID** (path parameter).
- **Registrar** un nuevo usuario, validando los datos con **Pydantic v2** y evitando **correos duplicados**.
- **Actualizar** un usuario completamente (`PUT`) o parcialmente (`PATCH`).
- **Eliminar** un usuario (`DELETE`) con respuesta `204 No Content`.
- Reutilizar la lógica de negocio mediante **Dependency Injection** con `Depends()`.
- Responder con errores HTTP consistentes (`400`, `404` y `422`) y documentación OpenAPI.

## Tecnologías utilizadas

- Python 3.10 o superior
- FastAPI
- Pydantic v2
- Uvicorn
- SQLAlchemy 2 con SQLite

Los usuarios se almacenan de forma persistente en `app/device_systems.db`, una base SQLite creada automáticamente al iniciar la aplicación. El modelo SQLAlchemy aplica correo único y restringe los roles válidos; los schemas Pydantic validan los datos recibidos y serializan las respuestas.

### Conceptos de FastAPI aplicados

| Concepto                                               | Dónde se aplica                                                             |
| :----------------------------------------------------- | :-------------------------------------------------------------------------- |
| `FastAPI()` + Uvicorn                                  | `app/main.py`                                                               |
| Documentación automática                               | `/docs` (Swagger UI) y `/redoc` (ReDoc)                                     |
| Métodos `GET`, `POST`, `PUT`, `PATCH`, `DELETE`        | `app/routes/user_routes.py`                                                 |
| Path Parameters                                        | `GET /users/{user_id}`, `PATCH /users/{user_id}`, `DELETE /users/{user_id}` |
| Query Parameters                                       | `GET /users?role=&is_active=&email=&order_by=&descending=`                  |
| Modelos Pydantic v2 (`BaseModel`, `Field`, `EmailStr`) | `app/schemas/user_schema.py`                                                |
| Enumeraciones                                          | `UserRole` (`admin`, `support`, `user`)                                     |
| Dependency Injection (`Depends`)                       | `app/dependencies/user_dependencies.py`                                     |
| Cabeceras HTTP (`Response`)                            | `X-App-Name`, `X-API-Version`, `Location`                                   |
| Dependencias reutilizables (`Depends`)                 | `get_user_service`, `get_user_or_404`, `set_api_headers`                    |
| Response Models                                        | `UserResponse`                                                              |
| `model_dump()`                                         | Conversión de modelos en `app/routes/user_routes.py`                        |

---

## Estructura del proyecto

```text
device_systems_final/
│── app/
│   │── main.py                # Punto de entrada, cabeceras globales
│   │── database/
│   │   └── connection.py      # Motor, sesiones y creación de tablas
│   │── models/
│   │   └── user_model.py      # Modelo ORM User y constraints
│   │── schemas/
│   │   └── user_schema.py     # Modelos Pydantic (entrada y salida)
│   │── services/
│   │   └── user_service.py    # Lógica de negocio
│   │── dependencies/
│   │   ├── database_dependency.py # Sesión SQLAlchemy por request
│   │   └── user_dependencies.py # Dependencias con Depends()
│   └── routes/
│       └── user_routes.py     # Endpoints del recurso usuarios
│── images/                    # Capturas de pantalla para la evidencia
│── requirements.txt
│── README.md
└── .gitignore
```

## Endpoints principales

| Método   | Ruta               | Descripción                                      | Respuesta exitosa |
| :------- | :----------------- | :----------------------------------------------- | :---------------- |
| `GET`    | `/users`           | Lista y filtra usuarios por `role` o `is_active` | `200 OK`          |
| `GET`    | `/users/{user_id}` | Consulta un usuario                              | `200 OK`          |
| `POST`   | `/users`           | Crea un usuario                                  | `201 Created`     |
| `PUT`    | `/users/{user_id}` | Reemplaza un usuario                             | `200 OK`          |
| `PATCH`  | `/users/{user_id}` | Actualiza campos enviados                        | `200 OK`          |
| `DELETE` | `/users/{user_id}` | Elimina un usuario                               | `204 No Content`  |

Los errores de usuario inexistente responden `404 Not Found`; los correos duplicados responden `400 Bad Request`; los roles no permitidos y demás esquemas inválidos son rechazados automáticamente con `422 Unprocessable Entity`. Un PATCH sin campos devuelve `400 Bad Request`. La lista puede ordenarse por `id`, `name` o `created_at`, en orden ascendente o descendente.

## Ejemplos de peticiones y respuestas

### Crear usuario

```http
POST /users
Content-Type: application/json

{
	"name": "Laura Martínez",
	"email": "laura@example.com",
	"role": "support",
	"is_active": true
}
```

Respuesta `201 Created`:

```json
{
  "id": 4,
  "name": "Laura Martínez",
  "email": "laura@example.com",
  "role": "support",
  "is_active": true
}
```

### Actualización parcial

```http
PATCH /users/2
Content-Type: application/json

{
	"role": "admin"
}
```

Respuesta `200 OK`:

```json
{
  "id": 2,
  "name": "Ana López",
  "email": "ana@example.com",
  "role": "admin",
  "is_active": true
}
```

### Error controlado

```json
{
  "detail": "Usuario no encontrado"
}
```

## Códigos de estado HTTP

| Situación                | Código                     |
| :----------------------- | :------------------------- |
| Listar usuarios          | `200 OK`                   |
| Consultar usuario        | `200 OK`                   |
| Crear usuario            | `201 Created`              |
| Actualizar completamente | `200 OK`                   |
| Actualizar parcialmente  | `200 OK`                   |
| Eliminar usuario         | `204 No Content`           |
| Correo duplicado         | `400 Bad Request`          |
| PATCH sin campos         | `400 Bad Request`          |
| Usuario inexistente      | `404 Not Found`            |
| Datos o rol inválidos    | `422 Unprocessable Entity` |

## Fase 9: pruebas funcionales

La API puede probarse desde Swagger UI (`/docs`), ReDoc (`/redoc`) o Postman/Thunder Client.

1. Ejecutar el servidor con `uvicorn app.main:app --reload`.
2. Abrir `http://127.0.0.1:8000/docs` y ejecutar cada operación del grupo `Users`.
3. Abrir `http://127.0.0.1:8000/redoc` para revisar la documentación generada.
4. Repetir las solicitudes desde Postman o Thunder Client usando la base `http://127.0.0.1:8000`.

### Casos funcionales mínimos

| Caso                    | Solicitud                          | Resultado esperado |
| :---------------------- | :--------------------------------- | :----------------- |
| Listar usuarios         | `GET /users`                       | `200`              |
| Consultar usuario       | `GET /users/1`                     | `200`              |
| Crear usuario           | `POST /users`                      | `201`              |
| Reemplazar usuario      | `PUT /users/1`                     | `200`              |
| Actualizar parcialmente | `PATCH /users/1`                   | `200`              |
| Eliminar usuario        | `DELETE /users/3`                  | `204`              |
| Usuario inexistente     | `GET /users/999`                   | `404`              |
| Correo repetido         | `POST /users` con correo existente | `400`              |
| Datos inválidos         | `POST /users` con rol no permitido | `422`              |
| Actualizar inexistente  | `PATCH /users/999`                 | `404`              |
| PATCH vacío             | `PATCH /users/1` con `{}`          | `400`              |
| Eliminar inexistente    | `DELETE /users/999`                | `404`              |

## Dependency Injection y manejo de errores

FastAPI inyecta `UserService` mediante `Depends(get_user_service)`. También se reutiliza `get_user_or_404` como dependencia para las rutas que trabajan con un ID; esta dependencia obtiene el usuario y lanza `HTTPException(404)` si no existe. `set_api_headers` agrega las cabeceras comunes de la API.

Las rutas convierten los errores de negocio en respuestas HTTP claras: `DuplicateEmailError` se transforma en `400`, `UserNotFoundError` en `404` y los modelos Pydantic se encargan de validar nombres, correos, roles y tipos, devolviendo `422` cuando los datos no cumplen el esquema.

## Persistencia con SQLAlchemy

`get_db` abre una sesión por solicitud y la cierra al finalizar. El servicio confirma las operaciones de creación, actualización y eliminación con `commit()` y actualiza las entidades con `refresh()`. La primera ejecución crea las tablas y carga tres usuarios iniciales en SQLite.

## Ejecución

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

La documentación interactiva está disponible en `http://127.0.0.1:8000/docs` y el esquema OpenAPI en `http://127.0.0.1:8000/openapi.json`.

## Evidencias y capturas de pantalla

Adjuntar aquí las capturas tomadas durante las pruebas. Se dejan los espacios preparados para completar la evidencia:

### Swagger UI (`/docs`)

> **Pendiente:** adjuntar captura general de Swagger UI.

<!-- ![Swagger UI](docs/images/EV08/swagger_ui.png) -->

### ReDoc (`/redoc`)

> **Pendiente:** adjuntar captura general de ReDoc.

<!-- ![ReDoc](docs/images/EV08/redoc.png) -->

### Evidencia de endpoints

> **Pendiente:** adjuntar capturas de `GET`, `POST`, `PUT`, `PATCH` y `DELETE`.

<!-- ![Pruebas CRUD](docs/images/EV08/thunderclient_get_200.png) -->
<!-- ![Pruebas CRUD](docs/images/EV08/thunderclient_post_201.png) -->
<!-- ![Pruebas CRUD](docs/images/EV08/thunderclient_put_200.png) -->
<!-- ![Pruebas CRUD](docs/images/EV08/thunderclient_patch_200.png) -->
<!-- ![Pruebas CRUD](docs/images/EV08/thunderclient_delete_204.png) -->

### Evidencia de errores

> **Pendiente:** adjuntar capturas de `404`, correo duplicado `400`, datos inválidos `422` y PATCH vacío `400`.

<!-- ![Errores controlados](docs/images/EV08/error_404.png) -->
<!-- ![Errores controlados](docs/images/EV08/error_400_duplicate.png) -->
<!-- ![Errores controlados](docs/images/EV08/error_422.png) -->
<!-- ![Errores controlados](docs/images/EV08/error_400_empty_patch.png) -->

## Reflexión sobre el uso de FastAPI para construir APIs REST

Durante el desarrollo de la API para `device_systems` pude comprender de manera práctica cómo FastAPI facilita la creación de servicios REST. Una de las ventajas que más noté fue la rapidez con la que se pueden definir endpoints y obtener documentación automática mediante Swagger UI, lo cual ayuda tanto a desarrollar como a probar cada funcionalidad.

Pydantic fue fundamental para validar la información enviada por los usuarios. Por ejemplo, permitió verificar que el nombre tuviera una longitud mínima, que el correo tuviera un formato válido y que el rol correspondiera a uno de los valores permitidos. Esto evita que datos incorrectos lleguen a la lógica de la aplicación y mejora la confiabilidad de la API.

También entendí la importancia de utilizar `response_model`. Aunque durante el registro se recibe una contraseña, esta no debe mostrarse en las respuestas. Definir modelos de salida permitió controlar qué datos se exponen al cliente y mantener una respuesta más clara y segura.

El uso de parámetros de ruta y de consulta hizo posible consultar un usuario específico y filtrar la lista de usuarios por rol o estado. Por otra parte, las cabeceras personalizadas permitieron identificar la aplicación y su versión en cada respuesta, lo cual sería útil en un proyecto real para facilitar el mantenimiento y la comunicación entre servicios.

Finalmente, las pruebas realizadas con Swagger UI, ReDoc y solicitudes HTTP permitieron verificar los casos exitosos y los errores de validación. La evolución por fases permitió pasar de endpoints básicos a un CRUD completo, con validación, manejo de excepciones, inyección de dependencias y documentación automática. FastAPI resulta adecuada para este proyecto porque combina una sintaxis clara, validación automática, documentación integrada y facilidad para organizar el código.
