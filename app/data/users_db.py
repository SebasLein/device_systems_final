from typing import Dict, List

UserRecord = Dict[str, object]

users_db: List[UserRecord] = [
    {"id": 1, "name": "Carlos Gómez", "email": "carlos@example.com", "role": "admin", "is_active": True},
    {"id": 2, "name": "Ana López", "email": "ana@example.com", "role": "support", "is_active": True},
    {"id": 3, "name": "Beatriz Peña", "email": "beatriz@example.com", "role": "user", "is_active": False},
]
