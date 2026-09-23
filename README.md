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

> **Pendiente:** pegar captura de la estructura de carpetas y archivos.

<!-- ![Estructura del proyecto](docs/images/EV09/estructura_actualizada.png) -->

#### Base de datos SQLite

> **Pendiente:** pegar captura de `device_systems.db` y de la tabla `users`.

<!-- ![Base de datos SQLite](docs/images/EV09/database.png) -->

#### Swagger UI (`/docs`)

> **Pendiente:** pegar captura general de Swagger UI con el grupo `Users` desplegado.

<!-- ![Swagger UI](docs/images/EV09/swagger_ui.png) -->

#### ReDoc (`/redoc`)

> **Pendiente:** pegar captura general de ReDoc.

<!-- ![ReDoc](docs/images/EV09/redoc_schemas.png) -->

#### Evidencia de endpoints

> **Pendiente:** pegar una captura por cada operación exitosa.

<!-- ![GET usuarios](docs/images/EV09/get_lista.png) -->
<!-- ![POST usuario](docs/images/EV09/post_crear_usuario.png) -->
<!-- ![PUT usuario](docs/images/EV09/put_actualizacion.png) -->
<!-- ![PATCH usuario](docs/images/EV09/patch_update.png) -->
<!-- ![DELETE usuario](docs/images/EV09/delete_user_204.png) -->

#### Evidencia de filtros y eliminación

> **Pendiente:** pegar capturas de filtro por rol, filtro por estado y consulta posterior a DELETE con respuesta `404`.

<!-- ![Filtro por rol](docs/images/EV09/filter_role_200.png) -->
<!-- ![Filtro por estado](docs/images/EV09/filter_active_200.png) -->
<!-- ![Usuario eliminado](docs/images/EV09/deleted_user_404.png) -->

#### Evidencia de errores controlados

> **Pendiente:** pegar capturas de `404`, correo duplicado `400`, datos inválidos `422` y PATCH vacío `400`.

<!-- ![Error 404](docs/images/EV09/error_404.png) -->
<!-- ![Email duplicado](docs/images/EV09/error_400_duplicate.png) -->
<!-- ![Datos inválidos](docs/images/EV09/error_422.png) -->
<!-- ![PATCH vacío](docs/images/EV09/error_400_empty_patch.png) -->

### Reflexión EV09 sobre persistencia

La persistencia transforma la API de un ejercicio temporal en un servicio capaz de conservar información entre reinicios. SQLAlchemy permite trabajar con entidades y sesiones de forma estructurada, mientras Pydantic mantiene un contrato claro y validado para los clientes. La combinación de constraints, transacciones, manejo de errores y documentación OpenAPI mejora la confiabilidad, trazabilidad y mantenibilidad de la aplicación.

---

## Referencias de reconstrucción histórica

- EV07 recuperada del commit `0d67f38`.
- EV08 recuperada del commit `1e61c0d`.
- EV09 integrada desde los commits `e8dd49c`, `709e203`, `aef5321` y `34ff36f`.
