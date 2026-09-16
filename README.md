# device_systems_final

API REST desarrollada con **FastAPI** para la gestión del recurso **usuarios** dentro del sistema `device_systems`.

Proyecto elaborado como evidencia de aprendizaje **GA1-220501096-01-AA1-EV08 – FastAPI Intermedio**.

---

## Descripción de la aplicación

`device_systems_final` es un backend construido con FastAPI que expone una API REST para administrar los usuarios del sistema. Permite:

- Listar usuarios, con filtros por **rol** y **estado activo/inactivo**.
- Consultar un usuario específico por su **ID** (path parameter).
- **Registrar** un nuevo usuario, validando los datos con **Pydantic v2** y evitando **correos duplicados**.
- **Actualizar** un usuario completamente (`PUT`) o parcialmente (`PATCH`).
- **Eliminar** un usuario (`DELETE`) con respuesta `204 No Content`.
- Reutilizar la lógica de negocio mediante **Dependency Injection** con `Depends()`.
- Responder con errores HTTP consistentes (`400`, `404` y `422`) y documentación OpenAPI.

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
| Dependencias reutilizables (`Depends`)                 | `get_user_service`, `get_user_or_404`, `set_api_headers`                    |
| Response Models                                        | `UserResponse`, `UserListResponse` (ocultan `password`)                     |
| `model_dump()`                                         | Conversión de modelos en `app/routes/user_routes.py`                        |

---

## Estructura del proyecto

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

## Endpoints principales

| Método   | Ruta               | Descripción                                      | Respuesta exitosa |
| :------- | :----------------- | :----------------------------------------------- | :---------------- |
| `GET`    | `/users`           | Lista y filtra usuarios por `role` o `is_active` | `200 OK`          |
| `GET`    | `/users/{user_id}` | Consulta un usuario                              | `200 OK`          |
| `POST`   | `/users`           | Crea un usuario                                  | `201 Created`     |
| `PUT`    | `/users/{user_id}` | Reemplaza un usuario                             | `200 OK`          |
| `PATCH`  | `/users/{user_id}` | Actualiza campos enviados                        | `200 OK`          |
| `DELETE` | `/users/{user_id}` | Elimina un usuario                               | `204 No Content`  |

Los errores de usuario inexistente responden `404 Not Found`; los correos duplicados responden `400 Bad Request`; los roles no permitidos y demás esquemas inválidos son rechazados automáticamente con `422 Unprocessable Entity`. Un PATCH sin campos devuelve `400 Bad Request`.

## Ejecución

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

La documentación interactiva está disponible en `http://127.0.0.1:8000/docs` y el esquema OpenAPI en `http://127.0.0.1:8000/openapi.json`.

## Evidencias (capturas de pantalla)

![Terminal Corriendo](docs/images/terminal_corriendo.png)

![Navegador Funcionando](docs/images/navegador_funcionando.png)

### Swagger UI – Vista general de la documentación

![Swagger UI](docs/images/swagger_funcionando.png)

### Evidencia GET /users

![GET /users](docs/images/get_funcionando.png)

### Evidencia GET /users/{user_id}

![GET /users/{user_id}](docs/images/get_user_1.png)

### Evidencia POST /users

![POST /users](docs/images/post_users.png)

### Evidencia de validaciones y errores

![Errores de validación](docs/images/error_409.png)

![Errores de validación](docs/images/error_422.png)

### Evidencia de cabeceras HTTP

![Cabeceras HTTP](docs/images/headers_users1.png)

## Reflexión sobre el uso de FastAPI para construir APIs REST

Durante el desarrollo de la API para `device_systems` pude comprender de manera práctica cómo FastAPI facilita la creación de servicios REST. Una de las ventajas que más noté fue la rapidez con la que se pueden definir endpoints y obtener documentación automática mediante Swagger UI, lo cual ayuda tanto a desarrollar como a probar cada funcionalidad.

Pydantic fue fundamental para validar la información enviada por los usuarios. Por ejemplo, permitió verificar que el nombre tuviera una longitud mínima, que el correo tuviera un formato válido y que el rol correspondiera a uno de los valores permitidos. Esto evita que datos incorrectos lleguen a la lógica de la aplicación y mejora la confiabilidad de la API.

También entendí la importancia de utilizar `response_model`. Aunque durante el registro se recibe una contraseña, esta no debe mostrarse en las respuestas. Definir modelos de salida permitió controlar qué datos se exponen al cliente y mantener una respuesta más clara y segura.

El uso de parámetros de ruta y de consulta hizo posible consultar un usuario específico y filtrar la lista de usuarios por rol o estado. Por otra parte, las cabeceras personalizadas permitieron identificar la aplicación y su versión en cada respuesta, lo cual sería útil en un proyecto real para facilitar el mantenimiento y la comunicación entre servicios.

Finalmente, las pruebas realizadas con Swagger UI y solicitudes HTTP permitieron verificar los casos exitosos y los errores de validación. Considero que FastAPI es una herramienta adecuada para construir APIs REST porque combina una sintaxis clara, validación automática, documentación integrada y facilidad para organizar el proyecto.
