# device_systems_final

API REST desarrollada con **FastAPI** para la gestión del recurso **usuarios** dentro del sistema `device_systems`.

Proyecto elaborado como evidencia de aprendizaje **GA1-220501096-01-AA1-EV07 – Fundamentos de FastAPI: API REST para Gestión de Usuarios**.

---

## Descripción de la aplicación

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

---

## Estructura del proyecto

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

Finalmente, las pruebas realizadas con Thunder Client, Swagger UI y pytest me permitieron verificar los casos exitosos y los errores de validación. Considero que FastAPI es una herramienta adecuada para construir APIs REST porque combina una sintaxis clara, validación automática, documentación integrada y facilidad para organizar el proyecto.
