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

## Fases 11 y 12: documentación y pruebas

La API puede probarse desde Swagger UI (`/docs`), ReDoc (`/redoc`) o Postman/Thunder Client.

1. Ejecutar el servidor con `uvicorn app.main:app --reload`.
2. Abrir `http://127.0.0.1:8000/docs` y ejecutar cada operación del grupo `Users`.
3. Abrir `http://127.0.0.1:8000/redoc` para revisar la documentación generada.
4. Repetir las solicitudes desde Postman o Thunder Client usando la base `http://127.0.0.1:8000`.

### Documentación Swagger/OpenAPI

FastAPI genera automáticamente la documentación a partir de las rutas, schemas Pydantic, modelos de respuesta, parámetros y códigos declarados:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`
- Esquema OpenAPI: `http://127.0.0.1:8000/openapi.json`

En Swagger se deben verificar los endpoints de `users`, los schemas `UserCreate`, `UserUpdate`, `UserPatch` y `UserResponse`, los parámetros de ruta y consulta, las descripciones y las respuestas `200`, `201`, `204`, `400`, `404` y `422`.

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

### Guía de pruebas funcionales

| # | Prueba | Solicitud | Resultado esperado |
| :-: | :--- | :--- | :--- |
| 1 | Crear usuario válido | `POST /users` | `201 Created` |
| 2 | Email repetido | `POST /users` con email existente | `400 Bad Request` |
| 3 | Listar usuarios | `GET /users` | `200 OK` |
| 4 | Consultar por ID | `GET /users/1` | `200 OK` |
| 5 | Consultar inexistente | `GET /users/999` | `404 Not Found` |
| 6 | Filtrar por rol | `GET /users?role=support` | `200 OK` |
| 7 | Filtrar activos | `GET /users?is_active=true` | `200 OK` |
| 8 | Actualizar completo | `PUT /users/1` | `200 OK` |
| 9 | Actualizar parcialmente | `PATCH /users/1` | `200 OK` |
| 10 | Eliminar usuario | `DELETE /users/{id}` | `204 No Content` |
| 11 | Verificar eliminación | `GET /users/{id}` después de eliminar | `404 Not Found` |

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

Adjuntar aquí las capturas tomadas durante las pruebas. Los siguientes espacios quedan preparados para completar la evidencia de EV09.

### Estructura del proyecto

> **Pendiente:** pegar captura de la estructura de carpetas y archivos.

<!-- ![Estructura del proyecto](docs/images/EV09/estructura_proyecto.png) -->

### Base de datos SQLite

> **Pendiente:** pegar captura de `device_systems.db` y de la tabla `users`.

<!-- ![Base de datos SQLite](docs/images/EV09/base_datos_users.png) -->

### Swagger UI (`/docs`)

> **Pendiente:** pegar captura general de Swagger UI con el grupo `Users` desplegado.

<!-- ![Swagger UI](docs/images/EV09/swagger_ui.png) -->

### ReDoc (`/redoc`)

> **Pendiente:** pegar captura general de ReDoc.

<!-- ![ReDoc](docs/images/EV09/redoc.png) -->

### Evidencia de endpoints

> **Pendiente:** pegar una captura por cada operación exitosa.

<!-- ![GET usuarios](docs/images/EV09/get_users_200.png) -->
<!-- ![POST usuario](docs/images/EV09/post_user_201.png) -->
<!-- ![PUT usuario](docs/images/EV09/put_user_200.png) -->
<!-- ![PATCH usuario](docs/images/EV09/patch_user_200.png) -->
<!-- ![DELETE usuario](docs/images/EV09/delete_user_204.png) -->

### Evidencia de filtros y eliminación

> **Pendiente:** pegar capturas de filtro por rol, filtro por estado y consulta posterior a DELETE con respuesta `404`.

<!-- ![Filtro por rol](docs/images/EV09/filter_role_200.png) -->
<!-- ![Filtro por estado](docs/images/EV09/filter_active_200.png) -->
<!-- ![Usuario eliminado](docs/images/EV09/deleted_user_404.png) -->

### Evidencia de errores

> **Pendiente:** pegar capturas de `404`, correo duplicado `400`, datos inválidos `422` y PATCH vacío `400`.

<!-- ![Error 404](docs/images/EV09/error_404.png) -->
<!-- ![Email duplicado](docs/images/EV09/error_400_duplicate.png) -->
<!-- ![Datos inválidos](docs/images/EV09/error_422.png) -->
<!-- ![PATCH vacío](docs/images/EV09/error_400_empty_patch.png) -->

## Modelo SQLAlchemy y schemas Pydantic

El modelo SQLAlchemy `User` representa la tabla `users` y define la persistencia: columnas, tipos, claves, restricciones y el valor por defecto de `created_at`. Se usa internamente con una sesión SQLAlchemy para consultar y modificar SQLite.

Los schemas Pydantic (`UserCreate`, `UserUpdate`, `UserPatch` y `UserResponse`) representan el contrato de la API. Validan nombres, correos, roles y estados antes de llegar al servicio, y controlan los campos que se reciben o se exponen en cada respuesta. Separar ambas responsabilidades evita mezclar reglas HTTP con la estructura interna de la base de datos.

## Reflexión sobre el uso de FastAPI para construir APIs REST

Durante el desarrollo de la API para `device_systems` pude comprender de manera práctica cómo FastAPI facilita la creación de servicios REST. Una de las ventajas que más noté fue la rapidez con la que se pueden definir endpoints y obtener documentación automática mediante Swagger UI, lo cual ayuda tanto a desarrollar como a probar cada funcionalidad.

Pydantic fue fundamental para validar la información enviada por los usuarios. Por ejemplo, permitió verificar que el nombre tuviera una longitud mínima, que el correo tuviera un formato válido y que el rol correspondiera a uno de los valores permitidos. Esto evita que datos incorrectos lleguen a la lógica de la aplicación y mejora la confiabilidad de la API.

También entendí la importancia de utilizar `response_model`. Aunque durante el registro se recibe una contraseña, esta no debe mostrarse en las respuestas. Definir modelos de salida permitió controlar qué datos se exponen al cliente y mantener una respuesta más clara y segura.

El uso de parámetros de ruta y de consulta hizo posible consultar un usuario específico y filtrar la lista de usuarios por rol o estado. Por otra parte, las cabeceras personalizadas permitieron identificar la aplicación y su versión en cada respuesta, lo cual sería útil en un proyecto real para facilitar el mantenimiento y la comunicación entre servicios.

Finalmente, las pruebas realizadas con Swagger UI, ReDoc y solicitudes HTTP permitieron verificar los casos exitosos y los errores de validación. La evolución por fases permitió pasar de endpoints básicos a un CRUD completo, con validación, manejo de excepciones, inyección de dependencias y documentación automática. FastAPI resulta adecuada para este proyecto porque combina una sintaxis clara, validación automática, documentación integrada y facilidad para organizar el código.
