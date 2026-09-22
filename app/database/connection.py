from collections.abc import Generator
from pathlib import Path

from sqlalchemy import create_engine, select
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker


DATABASE_URL = f"sqlite:///{Path(__file__).resolve().parent.parent / 'device_systems.db'}"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


class Base(DeclarativeBase):
    pass


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def seed_database() -> None:
    from app.models.user_model import User

    with SessionLocal() as db:
        if db.scalar(select(User.id).limit(1)) is not None:
            return
        db.add_all(
            [
                User(name="Carlos Gómez", email="carlos@example.com", role="admin", is_active=True),
                User(name="Ana López", email="ana@example.com", role="support", is_active=True),
                User(name="Beatriz Peña", email="beatriz@example.com", role="user", is_active=False),
            ]
        )
        db.commit()