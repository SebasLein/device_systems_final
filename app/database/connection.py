from collections.abc import Generator
import os

from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker


DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./device_systems.db")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)
if DATABASE_URL.startswith("sqlite"):
    @event.listens_for(engine, "connect")
    def enable_sqlite_foreign_keys(connection, _record) -> None:
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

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
                User(name="Carlos Gómez", email="carlos@example.com", role="admin", is_active=True, hashed_password="!password-reset-required!"),
                User(name="Ana López", email="ana@example.com", role="support", is_active=True, hashed_password="!password-reset-required!"),
                User(name="Beatriz Peña", email="beatriz@example.com", role="user", is_active=False, hashed_password="!password-reset-required!"),
            ]
        )
        db.commit()