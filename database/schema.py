
import os
from datetime import datetime

from config.CONFIG import settings
from sqlalchemy import (
    create_engine,
    String,
    BigInteger,
    DateTime,
    Text,
    Index,
    text,
    func,
)
from sqlalchemy.engine import make_url
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
)


DATABASE_URL = settings.render_database_url

if not DATABASE_URL:
    raise ValueError("DATABASE_URL is missing from .env")


# Normalize Render PostgreSQL URL for psycopg 3
db_url = make_url(DATABASE_URL)

if db_url.drivername in ("postgres", "postgresql"):
    db_url = db_url.set(drivername="postgresql+psycopg")


engine = create_engine(
    db_url,
    pool_pre_ping=True,
    connect_args={"sslmode": "require"},
)


SCHEMA_NAME = "agrodoctor"


class Base(DeclarativeBase):
    pass


class DiagnosisRecord(Base):

    __tablename__ = "diagnosis_records"

    __table_args__ = (
        Index("idx_diagnosis_user_id", "user_id"),
        Index("idx_diagnosis_created_at", "created_at"),
        {"schema": SCHEMA_NAME},
    )

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )

    user_id: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    username: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    plant_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    disease_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    prescribed_medication: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )


# Chat messages table
class ChatMessage(Base):

    __tablename__ = "chat_messages"

    __table_args__ = (
        Index("idx_chat_session_id", "session_id"),
        Index(
            "idx_chat_session_created",
            "session_id",
            "created_at",
        ),
        {"schema": SCHEMA_NAME},
    )

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )

    session_id: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    role: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )


def create_database_schema():

    try:
        print("Connecting to PostgreSQL...")

        with engine.begin() as connection:
            connection.execute(
                text(
                    f'CREATE SCHEMA IF NOT EXISTS "{SCHEMA_NAME}"'
                )
            )

        print(f"Schema '{SCHEMA_NAME}' created/verified.")

        Base.metadata.create_all(bind=engine)

        print("Database tables created successfully.")
        print("Table: agrodoctor.diagnosis_records")
        print("Table: agrodoctor.chat_messages")

    except Exception:
        print("Database schema creation failed.")
        raise


if __name__ == "__main__":
    create_database_schema()
