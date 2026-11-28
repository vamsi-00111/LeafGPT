
import os
from datetime import datetime
from config.CONFIG import settings

from dotenv import load_dotenv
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


# Load environment variables



# Database configuration
DATABASE_URL = settings.render_database_url

if not DATABASE_URL:
    raise ValueError("DATABASE_URL is missing from .env")


# Normalize Render's PostgreSQL URL for psycopg 3
db_url = make_url(DATABASE_URL)

if db_url.drivername in ("postgres", "postgresql"):
    db_url = db_url.set(drivername="postgresql+psycopg")


# Create engine
engine = create_engine(
    db_url,
    pool_pre_ping=True,
    connect_args={"sslmode": "require"},
)


# PostgreSQL schema name
SCHEMA_NAME = "agrodoctor"


# ORM Base
class Base(DeclarativeBase):
    pass


# Diagnosis records table
class DiagnosisRecord(Base):

    __tablename__ = "diagnosis_records"

    __table_args__ = (
        Index("idx_diagnosis_user_id", "user_id"),
        Index("idx_diagnosis_created_at", "created_at"),
        {"schema": SCHEMA_NAME},
    )

    # Primary key
    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )

    # User information
    user_id: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    username: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    # Plant information
    plant_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    # Disease information
    disease_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    # AI prescribed medication / treatment
    prescribed_medication: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    # Automatically generated date and time
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )


def create_database_schema():

    try:
        print("Connecting to PostgreSQL...")

        with engine.begin() as connection:

            # Create schema if it doesn't exist
            connection.execute(
                text(
                    f'CREATE SCHEMA IF NOT EXISTS "{SCHEMA_NAME}"'
                )
            )

        print(f"Schema '{SCHEMA_NAME}' created/verified.")

        # Create tables
        Base.metadata.create_all(bind=engine)

        print("Database tables created successfully.")
        print("Table: agrodoctor.diagnosis_records")

    except Exception:
        print("Database schema creation failed.")
        raise

    finally:
        engine.dispose()


if __name__ == "__main__":
    create_database_schema()
