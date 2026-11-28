
from sqlalchemy import select, update, delete
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session, sessionmaker

from database.schema import engine, DiagnosisRecord


# Session factory using your existing engine
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False
)


class DiagnosisRepository:

    def __init__(self, session: Session):
        self.session = session

    # CREATE / UPSERT
    def upsert_record(
        self,
        user_id: str,
        username: str,
        plant_name: str,
        disease_name: str,
        prescribed_medication: str,
        record_id: int | None = None
    ):

        values = {
            "user_id": user_id,
            "username": username,
            "plant_name": plant_name,
            "disease_name": disease_name,
            "prescribed_medication": prescribed_medication
        }

        if record_id is not None:
            values["id"] = record_id

        statement = insert(DiagnosisRecord).values(**values)

        if record_id is not None:

            statement = statement.on_conflict_do_update(
                index_elements=[DiagnosisRecord.id],

                # Only allow the owner to update their record
                set_={
                    "username": statement.excluded.username,
                    "plant_name": statement.excluded.plant_name,
                    "disease_name": statement.excluded.disease_name,
                    "prescribed_medication": (
                        statement.excluded.prescribed_medication
                    )
                },

                where=(
                    DiagnosisRecord.user_id == statement.excluded.user_id
                )
            )

        statement = statement.returning(DiagnosisRecord)

        try:
            result = self.session.execute(statement)
            record = result.scalar_one_or_none()

            if record is None:
                self.session.rollback()
                return None

            self.session.commit()
            return record

        except Exception:
            self.session.rollback()
            raise

    # READ: Retrieve one diagnosis
    def get_record(
        self,
        record_id: int,
        user_id: str
    ):

        statement = select(DiagnosisRecord).where(
            DiagnosisRecord.id == record_id,
            DiagnosisRecord.user_id == user_id
        )

        return self.session.execute(
            statement
        ).scalar_one_or_none()

    # READ: Retrieve all diagnoses for a user
    def get_user_records(
        self,
        user_id: str,
        limit: int = 50,
        offset: int = 0
    ):

        if limit <= 0 or offset < 0:
            raise ValueError("Invalid limit or offset")

        statement = (
            select(DiagnosisRecord)
            .where(DiagnosisRecord.user_id == user_id)
            .order_by(DiagnosisRecord.created_at.desc())
            .limit(limit)
            .offset(offset)
        )

        return list(
            self.session.execute(statement).scalars().all()
        )

    # UPDATE: Update an existing diagnosis
    def update_record(
        self,
        record_id: int,
        user_id: str,
        plant_name: str | None = None,
        disease_name: str | None = None,
        prescribed_medication: str | None = None
    ):

        values = {}

        if plant_name is not None:
            values["plant_name"] = plant_name

        if disease_name is not None:
            values["disease_name"] = disease_name

        if prescribed_medication is not None:
            values["prescribed_medication"] = prescribed_medication

        if not values:
            raise ValueError("No fields provided for update")

        statement = (
            update(DiagnosisRecord)
            .where(
                DiagnosisRecord.id == record_id,
                DiagnosisRecord.user_id == user_id
            )
            .values(**values)
            .returning(DiagnosisRecord)
        )

        try:
            result = self.session.execute(statement)
            record = result.scalar_one_or_none()

            if record is None:
                self.session.rollback()
                return None

            self.session.commit()
            return record

        except Exception:
            self.session.rollback()
            raise

    # DELETE: Delete one diagnosis
    def delete_record(
        self,
        record_id: int,
        user_id: str
    ):

        statement = delete(DiagnosisRecord).where(
            DiagnosisRecord.id == record_id,
            DiagnosisRecord.user_id == user_id
        )

        try:
            result = self.session.execute(statement)
            self.session.commit()

            return result.rowcount > 0

        except Exception:
            self.session.rollback()
            raise
