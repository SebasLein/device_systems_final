# device_systems

Repositorio de evidencias de aprendizaje para la API REST `device_systems`, desarrollado progresivamente con FastAPI, Pydantic y SQLAlchemy.

---

## Evidencia EV07

**GA1-220501096-01-AA1-EV07 – Fundamentos de FastAPI: API REST para Gestión de Usuarios**

### Descripción de la aplicación

`device_systems_final` es un backend construido con FastAPI que expone una API REST para administrar los usuarios del sistema. Permite:

- Listar usuarios, con filtros por **rol**, **estado activo/inactivo** y **búsqueda por nombre**, además de **paginación** (`skip`, `limit`).
- Consultar un usuario específico por su **ID** (path parameter).
- **Registrar** un nuevo usuario, validando los datos con **Pydantic v2** y evitando **correos duplicados**.
- **Actualizar parcialmente** un usuario (`PATCH`).
- **Eliminar** un usuario (`DELETE`).

El proyecto utiliza almacenamiento **en memoria** (una lista de usuarios "semilla"), ya que el objetivo de la actividad es afianzar los fundamentos de FastAPI (no la persistencia en base de datos). La estructura del código aísla el "almacenamiento" (`app/database.py`) de las rutas, de modo que resulta sencillo reemplazarlo por una base de datos relacional o no relacional más adelante.

### Conceptos de FastAPI aplicados

| Concepto                                               | Dónde se aplica                                                                    |
| :----------------------------------------------------- | :--------------------------------------------------------------------------------- |
| `FastAPI()` + Uvicorn                                  | `app/main.py`                                                                      |
| Documentación automática                               | `/docs` (Swagger UI) y `/redoc` (ReDoc)                                            |
| Métodos `GET`, `POST`, `PATCH`, `DELETE`               | `app/routes/user_routes.py`                                                        |
| Path Parameters                                        | `GET /users/{user_id}`, `PATCH /users/{user_id}`, `DELETE /users/{user_id}`        |
| Query Parameters                                       | `GET /users?role=&is_active=&search=&skip=&limit=`                                 |
| Modelos Pydantic v2 (`BaseModel`, `Field`, `EmailStr`) | `app/schemas/user_schema.py`                                                       |
| Enumeraciones                                          | `UserRole` (`admin`, `support`, `user`)                                            |
| `field_validator` (validaciones personalizadas)        | Validación de `name` y `password`                                                  |
| Cabeceras HTTP (`Header`, `Response`)                  | `X-App-Name`, `X-API-Version`, `X-Total-Count`, `Location`, `X-Received-Client-Id` |
| Response Models                                        | `UserResponse`, `UserListResponse` (ocultan `password`)                            |
| `model_dump()`                                         | Conversión de modelos en `app/routes/user_routes.py` y `app/database.py`           |

### Estructura del proyecto

```text
device_systems_final/
│── app/
│   │── main.py                # Punto de entrada, cabeceras globales
│   │── database.py            # Base de datos en memoria
│   │── schemas/
│   │   └── user_schema.py     # Modelos Pydantic (entrada y salida)
│   └── routes/
│       └── user_routes.py     # Endpoints del recurso usuarios
│── images/                    # Capturas de pantalla para la evidencia
│── tests/
│   └── test_users.py          # Pruebas automatizadas (pytest)
│── requirements.txt
│── README.md
└── .gitignore
```

### Evidencias EV07

![Terminal Corriendo](docs/images/terminal_corriendo.png)

![Navegador Funcionando](docs/images/navegador_funcionando.png)

#### Swagger UI – Vista general de la documentación

![Swagger UI](docs/images/swagger_funcionando.png)

#### Evidencia GET /users

![GET /users](docs/images/get_funcionando.png)

#### Evidencia GET /users/{user_id}

![GET /users/{user_id}](docs/images/get_user_1.png)

#### Evidencia POST /users

![POST /users](docs/images/post_users.png)

#### Evidencia de validaciones y errores

![Errores de validación](docs/images/error_409.png)

![Errores de validación](docs/images/error_422.png)

#### Evidencia de cabeceras HTTP

![Cabeceras HTTP](docs/images/headers_users1.png)

### Reflexión EV07

Durante el desarrollo de la API para `device_systems` pude comprender de manera práctica cómo FastAPI facilita la creación de servicios REST. Una de las ventajas que más noté fue la rapidez con la que se pueden definir endpoints y obtener documentación automática mediante Swagger UI, lo cual ayuda tanto a desarrollar como a probar cada funcionalidad.

Pydantic fue fundamental para validar la información enviada por los usuarios. Por ejemplo, permitió verificar que el nombre tuviera una longitud mínima, que el correo tuviera un formato válido y que el rol correspondiera a uno de los valores permitidos. Esto evita que datos incorrectos lleguen a la lógica de la aplicación y mejora la confiabilidad de la API.

También entendí la importancia de utilizar `response_model`. Aunque durante el registro se recibe una contraseña, esta no debe mostrarse en las respuestas. Definir modelos de salida permitió controlar qué datos se exponen al cliente y mantener una respuesta más clara y segura.

El uso de parámetros de ruta y de consulta hizo posible consultar un usuario específico y filtrar la lista de usuarios por rol o estado. Por otra parte, las cabeceras personalizadas permitieron identificar la aplicación y su versión en cada respuesta, lo cual sería útil en un proyecto real para facilitar el mantenimiento y la comunicación entre servicios.

Finalmente, las pruebas realizadas con Thunder Client, Swagger UI y pytest me permitieron verificar los casos exitosos y los errores de validación. Considero que FastAPI es una herramienta adecuada para construir APIs REST porque combina una sintaxis clara, validación automática, documentación integrada y facilidad para organizar el proyecto.

---

## Evidencia EV08

**GA1-220501096-01-AA1-EV08 – FastAPI Intermedio**

### Descripción de la aplicación

`device_systems_final` es un backend construido con FastAPI que expone una API REST para administrar los usuarios del sistema. Permite:

- Listar usuarios, con filtros por **rol** y **estado activo/inactivo**.
- Consultar un usuario específico por su **ID** (path parameter).
- **Registrar** un nuevo usuario, validando los datos con **Pydantic v2** y evitando **correos duplicados**.
- **Actualizar** un usuario completamente (`PUT`) o parcialmente (`PATCH`).
- **Eliminar** un usuario (`DELETE`) con respuesta `204 No Content`.
- Reutilizar la lógica de negocio mediante **Dependency Injection** con `Depends()`.
- Responder con errores HTTP consistentes (`404` y `409`) y documentación OpenAPI.

El proyecto utiliza almacenamiento **en memoria** (una lista de usuarios "semilla"), ya que el objetivo de la actividad es afianzar los fundamentos de FastAPI (no la persistencia en base de datos). La estructura separa datos, servicios, dependencias, esquemas y rutas, de modo que resulta sencillo reemplazar el almacenamiento por una base de datos más adelante.

### Conceptos de FastAPI aplicados

| Concepto                                               | Dónde se aplica                                                             |
| :----------------------------------------------------- | :-------------------------------------------------------------------------- |
| `FastAPI()` + Uvicorn                                  | `app/main.py`                                                               |
| Documentación automática                               | `/docs` (Swagger UI) y `/redoc` (ReDoc)                                     |
| Métodos `GET`, `POST`, `PUT`, `PATCH`, `DELETE`        | `app/routes/user_routes.py`                                                 |
| Path Parameters                                        | `GET /users/{user_id}`, `PATCH /users/{user_id}`, `DELETE /users/{user_id}` |
| Query Parameters                                       | `GET /users?role=&is_active=`                                               |
| Modelos Pydantic v2 (`BaseModel`, `Field`, `EmailStr`) | `app/schemas/user_schema.py`                                                |
| Enumeraciones                                          | `UserRole` (`admin`, `support`, `user`)                                     |
| Dependency Injection (`Depends`)                       | `app/dependencies/user_dependencies.py`                                     |
| Cabeceras HTTP (`Response`)                            | `X-App-Name`, `X-API-Version`, `Location`                                   |
| Response Models                                        | `UserResponse`, `UserListResponse` (ocultan `password`)                     |
| `model_dump()`                                         | Conversión de modelos en `app/routes/user_routes.py`                        |

### Estructura del proyecto

```text
device_systems_final/
│── app/
│   │── main.py                # Punto de entrada, cabeceras globales
│   │── data/
│   │   └── users_db.py        # Base de datos en memoria
│   │── schemas/
│   │   └── user_schema.py     # Modelos Pydantic (entrada y salida)
│   │── services/
│   │   └── user_service.py    # Lógica de negocio
│   │── dependencies/
│   │   └── user_dependencies.py # Dependencias con Depends()
│   └── routes/
│       └── user_routes.py     # Endpoints del recurso usuarios
│── images/                    # Capturas de pantalla para la evidencia
│── requirements.txt
│── README.md
└── .gitignore
```

### Endpoints principales

| Método   | Ruta               | Descripción                                      | Respuesta exitosa |
| :------- | :----------------- | :----------------------------------------------- | :---------------- |
| `GET`    | `/users`           | Lista y filtra usuarios por `role` o `is_active` | `200 OK`          |
| `GET`    | `/users/{user_id}` | Consulta un usuario                              | `200 OK`          |
| `POST`   | `/users`           | Crea un usuario                                  | `201 Created`     |
| `PUT`    | `/users/{user_id}` | Reemplaza un usuario                             | `200 OK`          |
| `PATCH`  | `/users/{user_id}` | Actualiza campos enviados                        | `200 OK`          |
| `DELETE` | `/users/{user_id}` | Elimina un usuario                               | `204 No Content`  |

Los errores de usuario inexistente responden `404 Not Found`; los correos duplicados responden `409 Conflict`. Los esquemas inválidos son rechazados automáticamente con `422 Unprocessable Entity`.

### Ejemplos de peticiones y respuestas

#### Crear usuario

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

#### Actualización parcial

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

#### Error controlado

```json
{
  "detail": "Usuario no encontrado"
}
```

### Códigos de estado HTTP

| Situación                | Código                     |
| :----------------------- | :------------------------- |
| Listar usuarios          | `200 OK`                   |
| Consultar usuario        | `200 OK`                   |
| Crear usuario            | `201 Created`              |
| Actualizar completamente | `200 OK`                   |
| Actualizar parcialmente  | `200 OK`                   |
| Eliminar usuario         | `204 No Content`           |
| Correo duplicado         | `409 Conflict`             |
| Usuario inexistente      | `404 Not Found`            |
| Datos o rol inválidos    | `422 Unprocessable Entity` |

### Fase 9: pruebas funcionales

La API puede probarse desde Swagger UI (`/docs`), ReDoc (`/redoc`) o Postman/Thunder Client.

1. Ejecutar el servidor con `uvicorn app.main:app --reload`.
2. Abrir `http://127.0.0.1:8000/docs` y ejecutar cada operación del grupo `Users`.
3. Abrir `http://127.0.0.1:8000/redoc` para revisar la documentación generada.
4. Repetir las solicitudes desde Postman o Thunder Client usando la base `http://127.0.0.1:8000`.

#### Casos funcionales mínimos

| Caso                    | Solicitud                          | Resultado esperado |
| :---------------------- | :--------------------------------- | :----------------- |
| Listar usuarios         | `GET /users`                       | `200`              |
| Consultar usuario       | `GET /users/1`                     | `200`              |
| Crear usuario           | `POST /users`                      | `201`              |
| Reemplazar usuario      | `PUT /users/1`                     | `200`              |
| Actualizar parcialmente | `PATCH /users/1`                   | `200`              |
| Eliminar usuario        | `DELETE /users/3`                  | `204`              |
| Usuario inexistente     | `GET /users/999`                   | `404`              |
| Correo repetido         | `POST /users` con correo existente | `409`              |
| Datos inválidos         | `POST /users` con rol no permitido | `422`              |
| Actualizar inexistente  | `PATCH /users/999`                 | `404`              |
| PATCH vacío             | `PATCH /users/1` con `{}`          | `400`              |
| Eliminar inexistente    | `DELETE /users/999`                | `404`              |

### Dependency Injection y manejo de errores

FastAPI inyecta `UserService` mediante `Depends(get_user_service)`. También se reutiliza `get_user_or_404` como dependencia para las rutas que trabajan con un ID; esta dependencia obtiene el usuario y lanza `HTTPException(404)` si no existe. `set_api_headers` agrega las cabeceras comunes de la API.

Las rutas convierten los errores de negocio en respuestas HTTP claras: `DuplicateEmailError` se transforma en `409`, `UserNotFoundError` en `404` y los modelos Pydantic se encargan de validar nombres, correos, roles y tipos, devolviendo `422` cuando los datos no cumplen el esquema.

### Ejecución

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

La documentación interactiva está disponible en `http://127.0.0.1:8000/docs` y el esquema OpenAPI en `http://127.0.0.1:8000/openapi.json`.

### Evidencias EV08

![Terminal Corriendo](docs/images/terminal_corriendo.png)

![Navegador Funcionando](docs/images/navegador_funcionando.png)

#### Swagger UI – Vista general de la documentación

![Swagger UI](docs/images/swagger_funcionando.png)

#### Evidencia GET /users

![GET /users](docs/images/get_funcionando.png)

#### Evidencia GET /users/{user_id}

![GET /users/{user_id}](docs/images/get_user_1.png)

#### Evidencia POST /users

![POST /users](docs/images/post_users.png)

#### Evidencia de validaciones y errores

![Errores de validación](docs/images/error_409.png)

![Errores de validación](docs/images/error_422.png)

#### Evidencia de cabeceras HTTP

![Cabeceras HTTP](docs/images/headers_users1.png)

#### Evidencias adicionales EV08

> **Pendiente:** adjuntar capturas adicionales tomadas durante las pruebas.

<!-- ![Swagger UI](docs/images/EV08/swagger_ui.png) -->
<!-- ![ReDoc](docs/images/EV08/redoc.png) -->
<!-- ![Pruebas CRUD](docs/images/EV08/thunderclient_get_200.png) -->
<!-- ![Pruebas CRUD](docs/images/EV08/thunderclient_post_201.png) -->
<!-- ![Pruebas CRUD](docs/images/EV08/thunderclient_put_200.png) -->
<!-- ![Pruebas CRUD](docs/images/EV08/thunderclient_patch_200.png) -->
<!-- ![Pruebas CRUD](docs/images/EV08/thunderclient_delete_204.png) -->
<!-- ![Error 404](docs/images/EV08/error_404.png) -->
<!-- ![Email duplicado](docs/images/EV08/error_400_duplicate.png) -->
<!-- ![Datos inválidos](docs/images/EV08/error_422.png) -->
<!-- ![PATCH vacío](docs/images/EV08/error_400_empty_patch.png) -->

### Reflexión EV08

Durante el desarrollo de la API para `device_systems` pude comprender de manera práctica cómo FastAPI facilita la creación de servicios REST. Una de las ventajas que más noté fue la rapidez con la que se pueden definir endpoints y obtener documentación automática mediante Swagger UI, lo cual ayuda tanto a desarrollar como a probar cada funcionalidad.

Pydantic fue fundamental para validar la información enviada por los usuarios. Por ejemplo, permitió verificar que el nombre tuviera una longitud mínima, que el correo tuviera un formato válido y que el rol correspondiera a uno de los valores permitidos. Esto evita que datos incorrectos lleguen a la lógica de la aplicación y mejora la confiabilidad de la API.

También entendí la importancia de utilizar `response_model`. Aunque durante el registro se recibe una contraseña, esta no debe mostrarse en las respuestas. Definir modelos de salida permitió controlar qué datos se exponen al cliente y mantener una respuesta más clara y segura.

El uso de parámetros de ruta y de consulta hizo posible consultar un usuario específico y filtrar la lista de usuarios por rol o estado. Por otra parte, las cabeceras personalizadas permitieron identificar la aplicación y su versión en cada respuesta, lo cual sería útil en un proyecto real para facilitar el mantenimiento y la comunicación entre servicios.

Finalmente, las pruebas realizadas con Swagger UI y solicitudes HTTP permitieron verificar los casos exitosos y los errores de validación. Considero que FastAPI es una herramienta adecuada para construir APIs REST porque combina una sintaxis clara, validación automática, documentación integrada y facilidad para organizar el proyecto.

---

## Evidencia EV09

**GA1-220501096-01-AA1-EV09 – FastAPI con SQLAlchemy: Persistencia de Datos y CRUD sobre Base de Datos en `device_systems`**

### Descripción

`device_systems` es un backend construido con FastAPI que expone un CRUD persistente para el recurso `users`.

- Los usuarios se almacenan en SQLite mediante SQLAlchemy 2.
- Se aplican validaciones con Pydantic v2.
- El modelo ORM aplica correo único y restringe los roles válidos.
- Se soportan consultas por ID, email, rol y estado.
- Se permiten actualizaciones completas (`PUT`) y parciales (`PATCH`).
- La API genera documentación Swagger/OpenAPI y ReDoc.

Los usuarios se almacenan de forma persistente en `device_systems.db`, una base SQLite creada automáticamente al iniciar la aplicación. La primera ejecución crea las tablas y carga tres usuarios iniciales.

### Tecnologías y conceptos aplicados

| Concepto                 | Dónde se aplica                           |
| :----------------------- | :---------------------------------------- |
| `FastAPI()` + Uvicorn    | `app/main.py`                             |
| SQLAlchemy 2 y SQLite    | `app/database/connection.py`              |
| Modelo ORM y constraints | `app/models/user_model.py`                |
| Schemas Pydantic         | `app/schemas/user_schema.py`              |
| Sesión por solicitud     | `app/dependencies/database_dependency.py` |
| CRUD y consultas         | `app/services/user_service.py`            |
| Endpoints HTTP           | `app/routes/user_routes.py`               |
| Documentación automática | `/docs`, `/redoc` y `/openapi.json`       |

### Estructura actual del proyecto

```text
device_systems_final/
│── app/
│   │── main.py                # Punto de entrada y creación de tablas
│   │── database/
│   │   └── connection.py      # Engine, sesiones, Base y seed inicial
│   │── models/
│   │   └── user_model.py      # Modelo ORM User y constraints
│   │── schemas/
│   │   └── user_schema.py     # Schemas Pydantic de entrada y salida
│   │── services/
│   │   └── user_service.py    # Lógica CRUD, filtros y ordenamiento
│   │── dependencies/
│   │   ├── database_dependency.py # Sesión SQLAlchemy por request
│   │   └── user_dependencies.py # Dependencias de usuarios y errores 404
│   └── routes/
│       └── user_routes.py     # Endpoints del recurso usuarios
│── docs/
│   └── images/EV09/           # Capturas de la evidencia EV09
│── device_systems.db         # Base SQLite local, ignorada por Git
│── requirements.txt
│── README.md
└── .gitignore
```

### Endpoints principales

| Método   | Ruta               | Descripción                        | Respuesta exitosa |
| :------- | :----------------- | :--------------------------------- | :---------------- |
| `GET`    | `/users`           | Lista y filtra usuarios            | `200 OK`          |
| `GET`    | `/users/{user_id}` | Consulta un usuario por ID         | `200 OK`          |
| `POST`   | `/users`           | Crea un usuario                    | `201 Created`     |
| `PUT`    | `/users/{user_id}` | Reemplaza completamente un usuario | `200 OK`          |
| `PATCH`  | `/users/{user_id}` | Actualiza parcialmente un usuario  | `200 OK`          |
| `DELETE` | `/users/{user_id}` | Elimina un usuario                 | `204 No Content`  |

Los parámetros de consulta de `GET /users` son `role`, `is_active`, `email`, `order_by` y `descending`. La lista puede ordenarse por `id`, `name` o `created_at`.

### Códigos de estado HTTP

| Situación                         | Código                     |
| :-------------------------------- | :------------------------- |
| Consulta o filtro correcto        | `200 OK`                   |
| Usuario creado                    | `201 Created`              |
| Eliminación correcta              | `204 No Content`           |
| Email duplicado                   | `400 Bad Request`          |
| PATCH vacío                       | `400 Bad Request`          |
| Usuario no encontrado             | `404 Not Found`            |
| Datos, rol o parámetros inválidos | `422 Unprocessable Entity` |

### Fases 11 y 12: documentación Swagger/OpenAPI y pruebas

FastAPI genera documentación automática a partir de las rutas, schemas Pydantic, modelos de respuesta, parámetros y códigos declarados:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`
- Esquema OpenAPI: `http://127.0.0.1:8000/openapi.json`

En Swagger se deben verificar los endpoints de `users`, los schemas `UserCreate`, `UserUpdate`, `UserPatch` y `UserResponse`, los parámetros de ruta y consulta, las descripciones y las respuestas `200`, `201`, `204`, `400`, `404` y `422`.

#### Tabla de pruebas funcionales

|  #  | Prueba                  | Solicitud                             | Resultado esperado |
| :-: | :---------------------- | :------------------------------------ | :----------------- |
|  1  | Crear usuario válido    | `POST /users`                         | `201 Created`      |
|  2  | Email repetido          | `POST /users` con email existente     | `400 Bad Request`  |
|  3  | Listar usuarios         | `GET /users`                          | `200 OK`           |
|  4  | Consultar por ID        | `GET /users/1`                        | `200 OK`           |
|  5  | Consultar inexistente   | `GET /users/999`                      | `404 Not Found`    |
|  6  | Filtrar por rol         | `GET /users?role=support`             | `200 OK`           |
|  7  | Filtrar activos         | `GET /users?is_active=true`           | `200 OK`           |
|  8  | Actualizar completo     | `PUT /users/1`                        | `200 OK`           |
|  9  | Actualizar parcialmente | `PATCH /users/1`                      | `200 OK`           |
| 10  | Eliminar usuario        | `DELETE /users/{id}`                  | `204 No Content`   |
| 11  | Verificar eliminación   | `GET /users/{id}` después de eliminar | `404 Not Found`    |

### Manejo de errores

FastAPI inyecta `UserService` mediante `Depends(get_user_service)`. `get_user_or_404` obtiene el usuario y lanza `HTTPException(404)` si no existe. `get_db` abre una sesión por solicitud y la cierra al finalizar.

Las rutas convierten `DuplicateEmailError` en `400`, `UserNotFoundError` en `404` y los modelos Pydantic se encargan de validar nombres, correos, roles y tipos, devolviendo `422` cuando los datos no cumplen el esquema. Los errores de integridad de SQLAlchemy ejecutan `rollback()` antes de propagar el error.

### Persistencia con SQLAlchemy

El modelo ORM `User` representa la tabla `users` y define columnas, tipos, clave primaria, correo único, roles permitidos, estado activo y `created_at`. El servicio confirma las operaciones de creación, actualización y eliminación con `commit()` y actualiza las entidades con `refresh()`.

### Modelo SQLAlchemy y schemas Pydantic

El modelo SQLAlchemy `User` representa la estructura interna de la base de datos y se usa con una sesión para consultar y modificar SQLite. Sus constraints protegen la integridad de los datos persistidos.

Los schemas Pydantic (`UserCreate`, `UserUpdate`, `UserPatch` y `UserResponse`) representan el contrato de la API. Validan nombres, correos, roles y estados antes de llegar al servicio, y controlan los campos que se reciben o se exponen en cada respuesta. Separar ambas responsabilidades evita mezclar reglas HTTP con la estructura interna de la base de datos.

### Ejecución

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Evidencias y espacios para capturas EV09

Las siguientes secciones quedan preparadas para pegar las capturas tomadas desde Swagger UI, ReDoc, Postman o Thunder Client.

#### Estructura del proyecto

<!-- ![Estructura del proyecto](docs/images/EV09/estructura_actualizada.png) -->

#### Base de datos SQLite

<!-- ![Base de datos SQLite](docs/images/EV09/database.png) -->

#### Swagger UI (`/docs`)

<!-- ![Swagger UI](docs/images/EV09/swagger_ui.png) -->

#### ReDoc (`/redoc`)

<!-- ![ReDoc](docs/images/EV09/redoc_schemas.png) -->

#### Evidencia de endpoints

<!-- ![GET usuarios](docs/images/EV09/get_lista.png) -->
<!-- ![POST usuario](docs/images/EV09/post_crear_usuario.png) -->
<!-- ![PUT usuario](docs/images/EV09/put_actualizacion.png) -->
<!-- ![PATCH usuario](docs/images/EV09/patch_update.png) -->
<!-- ![DELETE usuario](docs/images/EV09/delete.png) -->

#### Evidencia de filtros y eliminación

> **Pendiente:** pegar capturas de filtro por rol, filtro por estado y consulta posterior a DELETE con respuesta `404`.

<!-- ![Filtro por rol](docs/images/EV09/filter_role.png) -->
<!-- ![Filtro por estado](docs/images/EV09/filter_active.png) -->
<!-- ![Usuario eliminado](docs/images/EV09/deleted_user.png) -->

#### Evidencia de errores controlados

> **Pendiente:** pegar capturas de `404`, correo duplicado `400`, datos inválidos `422` y PATCH vacío `400`.

<!-- ![Email duplicado](docs/images/EV09/duplicate.png) -->
<!-- ![Datos inválidos](docs/images/EV09/invalid_data.png) -->
<!-- ![PATCH vacío](docs/images/EV09/empty_patch.png) -->

### Reflexión EV09 sobre persistencia

La persistencia transforma la API de un ejercicio temporal en un servicio capaz de conservar información entre reinicios. SQLAlchemy permite trabajar con entidades y sesiones de forma estructurada, mientras Pydantic mantiene un contrato claro y validado para los clientes. La combinación de constraints, transacciones, manejo de errores y documentación OpenAPI mejora la confiabilidad, trazabilidad y mantenibilidad de la aplicación.

---

## Referencias de reconstrucción histórica

- EV07 recuperada del commit `0d67f38`.
- EV08 recuperada del commit `1e61c0d`.
- EV09 integrada desde los commits `e8dd49c`, `709e203`, `aef5321` y `34ff36f`.

## Evidencia EV10: GA1-220501096-01-AA1-EV10

**GA1-220501096-01-AA1-EV10 – FastAPI Avanzado: Migraciones con Alembic, Asociaciones de Modelos y Consultas con Joins en `device_systems`**

### Descripción

EV10 amplía la API persistente de usuarios de EV09 con un catálogo de dispositivos y un sistema de préstamos. La aplicación conserva el CRUD existente de `users`, incorpora asociaciones uno-a-muchos y controla la disponibilidad de cada dispositivo durante el ciclo de préstamo y devolución.

- SQLAlchemy 2 define `User`, `Device` y `Loan`, sus claves foráneas y relaciones bidireccionales.
- Alembic administra el esquema de SQLite y permite actualizarlo de forma versionada.
- Pydantic valida las solicitudes y serializa respuestas simples o con entidades relacionadas anidadas.
- Los servicios contienen las reglas de negocio; las rutas exponen los recursos con etiquetas OpenAPI `Users`, `Devices` y `Loans`.
- Las consultas de préstamos usan `JOIN`, condiciones combinadas y filtros por estado, correo y tipo de dispositivo.

### Estructura del proyecto

```text
device_systems_final/
|-- alembic/
|   |-- env.py
|   `-- versions/
|       `-- 4fe8291aff7d_create_devices_and_loans_tables.py
|-- app/
|   |-- main.py
|   |-- database/connection.py
|   |-- dependencies/
|   |   |-- database_dependency.py
|   |   |-- device_dependencies.py
|   |   |-- loan_dependencies.py
|   |   `-- user_dependencies.py
|   |-- models/{user_model,device_model,loan_model}.py
|   |-- schemas/{user_schema,device_schema,loan_schema}.py
|   |-- routes/{user_routes,device_routes,loan_routes}.py
|   `-- services/{user_service,device_service,loan_service}.py
|-- docs/images/EV10/
|-- alembic.ini
|-- device_systems.db
|-- requirements.txt
`-- README.md
```

### Modelos y relaciones

`User` conserva sus campos de EV09 y se relaciona con `Loan` mediante `User.loans` y `Loan.user`. `Device` almacena `name`, `serial_number` único, `device_type`, `brand`, `is_available` (por defecto `true`) y `created_at`; `Device.loans` se asocia con `Loan.device`. Cada préstamo registra usuario y dispositivo por clave foránea, `loan_date`, `return_date` opcional y un estado restringido a `active`, `returned` o `overdue`.

Las relaciones son uno-a-muchos desde `User` y `Device` hacia `Loan`, y muchos-a-uno desde `Loan` hacia cada entidad. `back_populates` mantiene sincronizadas las dos direcciones. No se permite borrar un usuario o dispositivo que tenga historial de préstamos; el API responde `409 Conflict` y preserva la trazabilidad.

### Endpoints EV10

| Método          | Ruta                         | Función                                                              | Respuesta     |
| :-------------- | :--------------------------- | :------------------------------------------------------------------- | :------------ |
| `GET`           | `/devices`                   | Lista y filtra con `device_type`, `is_available`, `brand` y `search` | `200`         |
| `GET`           | `/devices/{device_id}`       | Consulta un dispositivo                                              | `200`         |
| `POST`          | `/devices`                   | Crea un dispositivo                                                  | `201`         |
| `PUT` / `PATCH` | `/devices/{device_id}`       | Reemplaza o actualiza sus campos                                     | `200`         |
| `DELETE`        | `/devices/{device_id}`       | Elimina un dispositivo sin historial                                 | `204`         |
| `GET` / `POST`  | `/loans`                     | Lista préstamos o registra uno nuevo                                 | `200` / `201` |
| `GET`           | `/loans/{loan_id}`           | Consulta un préstamo                                                 | `200`         |
| `PATCH`         | `/loans/{loan_id}`           | Marca un préstamo activo como vencido                                | `200`         |
| `PATCH`         | `/loans/{loan_id}/return`    | Registra devolución y libera el dispositivo                          | `200`         |
| `GET`           | `/loans/details`             | Lista préstamos con usuario y dispositivo anidados                   | `200`         |
| `GET`           | `/users/{user_id}/loans`     | Consulta préstamos de un usuario                                     | `200`         |
| `GET`           | `/devices/{device_id}/loans` | Consulta préstamos de un dispositivo                                 | `200`         |

Las tres consultas de detalle aceptan filtros opcionales `status`, `user_email` y `device_type`. `POST /loans` verifica usuario, dispositivo y disponibilidad, reserva el dispositivo de forma condicional y crea el préstamo en la misma transacción. La devolución exige un préstamo activo, establece `return_date`, cambia el estado a `returned` y deja el dispositivo disponible.

### Migraciones con Alembic

La revisión inicial se autogeneró frente a la SQLite EV09 existente: crea las tablas nuevas `devices` y `loans`, sin reconstruir `users` ni perder sus registros. Si `users` no existe, la misma revisión crea su esquema compatible antes de crear las claves foráneas. La creación del esquema queda a cargo de Alembic, no de `Base.metadata.create_all()` al iniciar FastAPI.

```powershell
pip install -r requirements.txt
alembic revision --autogenerate -m "create devices and loans tables"
alembic upgrade head
alembic current
alembic history
uvicorn app.main:app --reload
```

Para una instalación nueva se ejecuta `alembic upgrade head` antes de iniciar Uvicorn. Alembic usa `DATABASE_URL` cuando está definida y, en su ausencia, conecta a `sqlite:///./device_systems.db`. Swagger UI está en `/docs`, ReDoc en `/redoc` y OpenAPI en `/openapi.json`.

### Códigos de respuesta

| Situación                                                              | Código                     |
| :--------------------------------------------------------------------- | :------------------------- |
| Lecturas, filtros y actualizaciones válidas                            | `200 OK`                   |
| Dispositivo o préstamo creado                                          | `201 Created`              |
| Eliminación válida                                                     | `204 No Content`           |
| Serie duplicada o solicitud de negocio inválida                        | `400 Bad Request`          |
| Usuario, dispositivo o préstamo inexistente                            | `404 Not Found`            |
| Dispositivo no disponible, devolución repetida o entidad con historial | `409 Conflict`             |
| Cuerpo o parámetros inválidos                                          | `422 Unprocessable Entity` |

El comportamiento anterior de `/users` se conserva. La creación de usuarios con email duplicado mantiene el `400` documentado en EV09.

### Pruebas funcionales

Ejecutar `alembic upgrade head` y `uvicorn app.main:app --reload`; probar en Swagger UI o en Postman/Thunder Client con base `http://127.0.0.1:8000`.

#### Caso 1: Cabecera de versión de la API

![Cabecera de versión de device_systems](docs/images/EV10/01_version_header.png)

_La captura verifica la respuesta HTTP `200` y la cabecera `X-API-Version: 3.0` de la API._

#### Caso 2: Historial de migraciones Alembic

![Historial de migraciones Alembic](docs/images/EV10/02_alembic_history.png)

_La salida de `alembic history` confirma que la revisión `create devices and loans tables` está registrada en el historial de migraciones._

#### Caso 3: Creación de dispositivo

![POST de dispositivo con respuesta 201](docs/images/EV10/03_post_device_201.png)

_`POST /devices` acepta los datos válidos y responde `201 Created` con el dispositivo registrado._

#### Caso 4: Número de serie duplicado

![POST de dispositivo duplicado con respuesta 400](docs/images/EV10/04_post_device_duplicate_400.png)

_`POST /devices` con un `serial_number` ya existente responde `400 Bad Request` y evita duplicar el dispositivo._

#### Caso 5: Validación de datos de dispositivo

![POST de dispositivo inválido con respuesta 422](docs/images/EV10/05_post_device_validation_422.png)

_`POST /devices` con un cuerpo que incumple el schema Pydantic responde `422 Unprocessable Entity`._

#### Caso 6: Filtros del catálogo de dispositivos

![GET de dispositivos filtrados con respuesta 200](docs/images/EV10/06_get_devices_filter_200.png)

_`GET /devices` devuelve `200 OK` y aplica los parámetros de filtro enviados para consultar el catálogo._

#### Caso 7: Creación de préstamo

![POST de préstamo con respuesta 201](docs/images/EV10/07_post_loan_201.png)

_`POST /loans` responde `201 Created` al asociar un usuario con un dispositivo disponible y reservarlo._

#### Caso 8: Préstamo de dispositivo no disponible

![POST de préstamo no disponible con respuesta 409](docs/images/EV10/08_post_loan_unavailable_409.png)

_`POST /loans` responde `409 Conflict` cuando se intenta prestar un dispositivo que ya está ocupado._

#### Caso 9: Bloqueo de disponibilidad durante un préstamo

![PATCH de dispositivo bloqueado con respuesta 409](docs/images/EV10/09_patch_device_lock_409.png)

_`PATCH /devices/{device_id}` no permite establecer `is_available=true` mientras existe un préstamo activo y responde `409 Conflict`._

#### Caso 10: Consulta de préstamos con JOIN

![GET de detalles de préstamos con respuesta 200](docs/images/EV10/10_get_loan_details_join_200.png)

_`GET /loans/details` responde `200 OK`; la consulta con JOIN devuelve los datos relacionados de usuario y dispositivo junto con los filtros aplicados._

#### Caso 11: Devolución de un préstamo

![PATCH de devolución de préstamo con respuesta 200](docs/images/EV10/11_patch_loan_return_200.png)

_`PATCH /loans/{loan_id}/return` responde `200 OK`, marca el préstamo como `returned`, asigna la fecha de devolución y libera el dispositivo._

#### Caso 12: Protección del historial de préstamos

![Eliminación de dispositivo con historial bloqueada con respuesta 409](docs/images/EV10/12_delete_device_history_409.png)

_`DELETE /devices/{device_id}` responde `409 Conflict` cuando el dispositivo tiene historial, preservando la integridad referencial._

Además, verificar que `GET /users` y el CRUD de usuarios de EV09 siguen respondiendo correctamente. Las etiquetas `Users`, `Devices` y `Loans` agrupan las operaciones en Swagger.

### Diferencia entre relaciones y migraciones

Las relaciones ORM describen cómo navegar entidades relacionadas durante la ejecución: por ejemplo, `loan.user` obtiene al usuario y `user.loans` obtiene sus préstamos. No crean ni versionan por sí mismas el esquema SQL. Las claves foráneas y restricciones protegen la integridad en la base de datos, mientras Alembic registra cambios de esquema como revisiones reproducibles (`revision`, `upgrade` y `downgrade`). Así, `relationship()` modela asociaciones para el código; Alembic administra su evolución persistente.

## Evidencia EV11: GA1-220501096-01-AA1-EV11

**GA1-220501096-01-AA1-EV11 – FastAPI Seguridad: Autenticación, Middleware, CORS, Rate Limiting y Validación Avanzada**

### Descripción

EV11 añade autenticación basada en contraseñas bcrypt y tokens JWT, autorización por roles, limitación de solicitudes, CORS de orígenes permitidos y trazabilidad por solicitud. Las respuestas de usuario se serializan mediante `UserResponse`, que no incluye `hashed_password`.

Las cuentas existentes se conservan en la migración. Como EV10 no almacenaba contraseñas, reciben un marcador no autenticable (`!password-reset-required!`) y deben completar un proceso de restablecimiento antes de iniciar sesión; no se asignan contraseñas conocidas por defecto.

### Autenticación y autorización

- `POST /auth/register` crea cuentas con rol `user` y exige una contraseña de ocho o más caracteres, con mayúscula, minúscula y número, sin espacios.
- `POST /auth/login` acepta JSON (`email`, `password`) o formulario OAuth2 (`username`, `password`) y devuelve un bearer token.
- `GET /auth/me` devuelve el perfil activo autenticado, nunca el hash.
- `OAuth2PasswordBearer` usa `/auth/login` como `tokenUrl`, por lo que Swagger UI puede autorizar solicitudes con JWT.
- Las rutas verifican cuentas activas y los roles necesarios: `admin` o `support` pueden crear/actualizar dispositivos y gestionar consultas/devoluciones de préstamos; solo `admin` puede eliminar dispositivos. Las lecturas de usuarios requieren autenticación y las mutaciones del CRUD de usuarios requieren administrador.
- Los usuarios solo consultan sus propios préstamos; `admin` y `support` pueden consultar préstamos de cualquier usuario.

Las contraseñas se procesan con Passlib/bcrypt y los JWT se firman con la clave definida en el entorno. Copiar `.env.example` a `.env`, definir un `SECRET_KEY` aleatorio y mantener `.env` fuera del control de versiones. Si no se configura una clave, se genera una aleatoria por proceso: esto sirve para desarrollo de un solo proceso, pero invalida tokens al reiniciar y no debe usarse en despliegues con múltiples workers. `bcrypt<4.1` se fija para conservar compatibilidad con Passlib 1.7.4.

### Middleware, CORS y límites

El middleware mide la duración de cada solicitud (`X-Process-Time`), añade `X-App-Name`, genera o propaga `X-Request-ID` y registra método, ruta y código HTTP. CORS permite credenciales solo para `http://localhost:5173` y `http://localhost:3000`.

Los límites son `POST /auth/login` (5/minuto), `POST /auth/register` (3/minuto), `GET /users` (30/minuto) y `POST /loans` (10/minuto). Al superar el límite, SlowAPI responde `429 Too Many Requests`.

No se debe configurar `allow_origins=["*"]` junto con `allow_credentials=True` en producción. Los navegadores no permiten que una respuesta con credenciales use `Access-Control-Allow-Origin: *`; además, reflejar cualquier origen amplía innecesariamente qué sitios pueden realizar solicitudes autenticadas desde el navegador. Se deben enumerar los orígenes de confianza explícitos y separar la configuración de desarrollo de la de producción.

### Migración y ejecución

```powershell
pip install -r requirements.txt
alembic revision --autogenerate -m "add authentication fields to users"
alembic upgrade head
uvicorn app.main:app --reload
```

La revisión agrega `hashed_password` mediante una columna temporal nullable, marca las cuentas antiguas como pendientes de restablecimiento y luego aplica `NOT NULL`, preservando los registros existentes. Configurar las variables indicadas en `.env.example` antes del despliegue y sustituir la clave secreta de ejemplo por una generada criptográficamente.

### Casos de prueba EV11

Ejecutar las pruebas desde Swagger UI (`/docs`) o Postman/Thunder Client. Las 17 capturas adjuntas documentan los resultados de esta evidencia.

#### 1. Registro de cuenta válido

![Registro válido con respuesta HTTP 201](docs/images/EV11/01_auth_register_201.png)

`POST /auth/register` devuelve `201 Created` para una contraseña válida. La cuenta se crea con rol `user` y la respuesta no expone `hashed_password`; el resultado confirma el registro sin filtrar el hash.

#### 2. Validación de contraseña débil

![Registro rechazado por contraseña débil con respuesta HTTP 422](docs/images/EV11/02_auth_register_weak_password_422.png)

`POST /auth/register` devuelve `422 Unprocessable Entity` cuando la contraseña no cumple las reglas de longitud y complejidad. La validación rechaza los datos antes de crear una cuenta.

#### 3. Registro con correo duplicado

![Correo duplicado rechazado con respuesta HTTP 409](docs/images/EV11/03_auth_register_duplicate_email_409.png)

`POST /auth/register` devuelve `409 Conflict` si el correo ya está registrado. La restricción evita duplicar cuentas y conserva el usuario existente.

#### 4. Inicio de sesión OAuth2 mediante formulario

![Inicio de sesión OAuth2 con formulario y respuesta HTTP 200](docs/images/EV11/04_auth_login_form_200.png)

`POST /auth/login` recibe `username` y `password` como formulario OAuth2 y devuelve `200 OK` con un bearer JWT cuando las credenciales son válidas. Confirma la compatibilidad con el flujo de autorización de Swagger.

#### 5. Inicio de sesión con JSON

![Inicio de sesión JSON con respuesta HTTP 200](docs/images/EV11/05_auth_login_json_200.png)

`POST /auth/login` acepta `email` y `password` en JSON y responde `200 OK` con `access_token` de tipo `bearer`. El resultado valida el flujo de autenticación para clientes API.

#### 6. Rechazo de credenciales incorrectas

![Credenciales incorrectas rechazadas con respuesta HTTP 401](docs/images/EV11/06_auth_login_invalid_credentials_401.png)

`POST /auth/login` devuelve `401 Unauthorized` si el correo o la contraseña no son válidos, con un mensaje genérico que no revela cuál credencial falló.

#### 7. Consulta del perfil autenticado

![Perfil propio consultado con JWT y respuesta HTTP 200](docs/images/EV11/07_auth_me_200.png)

`GET /auth/me` devuelve `200 OK` con un JWT válido y cuenta activa. La respuesta contiene el perfil autenticado, pero omite el hash de contraseña.

#### 8. Ruta protegida sin token

![Solicitud protegida sin token rechazada con respuesta HTTP 401](docs/images/EV11/08_protected_route_missing_token_401.png)

Una solicitud a una ruta protegida sin bearer token devuelve `401 Unauthorized`. La prueba confirma que la dependencia de autenticación exige credenciales antes de conceder acceso.

#### 9. Creación de dispositivo con rol insuficiente

![Creación de dispositivo prohibida con respuesta HTTP 403](docs/images/EV11/09_devices_create_forbidden_403.png)

`POST /devices` devuelve `403 Forbidden` cuando el usuario autenticado no tiene rol `admin` ni `support`. RBAC bloquea la operación y evita cambios no autorizados.

#### 10. Solicitud de préstamo para otro usuario

![Préstamo para una cuenta ajena rechazado con respuesta HTTP 403](docs/images/EV11/10_loans_create_other_user_forbidden_403.png)

`POST /loans` devuelve `403 Forbidden` cuando un usuario sin rol de staff intenta solicitar un préstamo para una cuenta distinta de la propia. La validación de propiedad limita la operación a su titular.

#### 11. Límite de solicitudes excedido

![Rate limit excedido con respuesta HTTP 429](docs/images/EV11/11_rate_limit_exceeded_429.png)

Al superar el límite configurado del endpoint, SlowAPI responde `429 Too Many Requests`. Esta prueba verifica la protección contra solicitudes repetidas; `/auth/login` permite cinco intentos por minuto y `/auth/register`, tres.

#### 12. Cabeceras del middleware

![Respuesta HTTP 200 con cabeceras de trazabilidad del middleware](docs/images/EV11/12_middleware_headers_200.png)

La solicitud exitosa devuelve `200 OK` junto con `X-App-Name`, `X-Request-ID` y `X-Process-Time`. Las cabeceras confirman la identificación y medición de la solicitud.

#### 13. Preflight de CORS

![Respuesta al preflight CORS para un origen permitido](docs/images/EV11/13_cors_preflight_response.png)

La petición `OPTIONS` al origen permitido obtiene respuesta satisfactoria (`200 OK`) y las cabeceras CORS esperadas, incluido `Access-Control-Allow-Credentials: true`. Esto confirma el acceso desde los orígenes configurados en el middleware.

#### 14. Migración Alembic y conservación de datos

![Migración Alembic en SQLite con conservación de los registros](docs/images/EV11/14_alembic_sqlite_data_preservation.png)

Esta verificación de base de datos no es un endpoint HTTP y, por tanto, no tiene código de estado HTTP. La revisión Alembic agrega `hashed_password`, completa las cuentas existentes con el marcador de restablecimiento y conserva sus registros antes de aplicar `NOT NULL`.

#### 15. Swagger UI: configuración OAuth2

![Configuración del flujo OAuth2 en Swagger UI, paso 1](docs/images/EV11/15_swagger_oauth2_01.png)

La documentación OpenAPI expone OAuth2 con `tokenUrl=/auth/login`. La configuración permite a Swagger solicitar un JWT; la autenticación con credenciales válidas devuelve `200 OK`.

#### 16. Swagger UI: autorización con credenciales

![Autorización con OAuth2 en Swagger UI, paso 2](docs/images/EV11/16_swagger_oauth2_02.png)

Este paso del flujo envía las credenciales al endpoint OAuth2 y obtiene un bearer token con `200 OK`. El token queda disponible para las siguientes solicitudes protegidas.

#### 17. Swagger UI: acceso con bearer JWT

![Uso del bearer JWT en Swagger UI, paso 3](docs/images/EV11/17_swagger_oauth2_03.png)

Swagger adjunta el JWT a las solicitudes protegidas; con un token válido, la operación autorizada responde `200 OK`. Un token ausente o inválido se rechaza con `401 Unauthorized`, confirmando la autenticación del flujo.

### Reflexión sobre seguridad en APIs REST

La seguridad de una API REST requiere controles complementarios: almacenar hashes en lugar de contraseñas, autenticar cada solicitud protegida, validar el estado y rol del usuario, limitar intentos repetidos y restringir los orígenes del navegador. JWT facilita transmitir identidad entre solicitudes, pero depende de una clave secreta fuerte, expiraciones razonables y transporte HTTPS. El middleware de tiempo e identificador mejora la observabilidad sin sustituir auditorías ni controles de acceso. La validación por capas y las respuestas genéricas de autenticación reducen filtraciones, mientras las pruebas negativas verifican que las rutas rechacen credenciales ausentes, inválidas o insuficientes.

### Link de vídeo evidencia en YouTube

https://youtu.be/19KnasfEnxU
