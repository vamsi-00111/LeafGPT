from matplotlib.pylab import record

from config.CONFIG import settings

# print(settings.app_name)
# print(settings.aws_access_key_id)

# from helper.logs import logger

# logger.info(f"Application Name: {settings.app_name}")

# print(settings.classes  )


# from database.retriever import Retriever

# relevant_docs= Retriever().retrieve( "what are the solutions for spider mites in plants")
# print(relevant_docs)
# from app.chat_model import AgroDoctorChat

# model=AgroDoctorChat()
# print(model.chat(question="what are the solutions for gundekaya tegulu in plants", session_id="test_session"))


from database.crud_operations import (
    SessionLocal,
    DiagnosisRepository
)


def main():

    with SessionLocal() as session:

        repository = DiagnosisRepository(session)

        # 1. CREATE
        record = repository.upsert_record(
            user_id="test_user_001",
            username="test_farmer",
            plant_name="Tomato",
            disease_name="Early Blight",
            prescribed_medication="Test treatment recommendation"
        )

        if record is None:
            print("Record could not be created.")
            return

        record_id = record.id

    #     print("\nCREATED:")
    #     print(record_id, record.disease_name)

    #     # 2. READ ONE
    #     retrieved = repository.get_record(
    #         record_id=record_id,
    #         user_id="test_user_001"
    #     )

    #     print("\nRETRIEVED:")
    #     print(retrieved.disease_name if retrieved else "Not found")

    #     # 3. UPDATE
    #     updated = repository.update_record(
    #         record_id=record_id,
    #         user_id="test_user_001",
    #         disease_name="Late Blight",
    #         prescribed_medication="Updated test recommendation"
    #     )

    #     print("\nUPDATED:")
    #     print(updated.disease_name if updated else "Not found")

    #     # 4. UPSERT EXISTING RECORD
    #     upserted = repository.upsert_record(
    #         user_id="test_user_001",
    #         username="test_farmer",
    #         plant_name="Tomato",
    #         disease_name="Early Blight",
    #         prescribed_medication="Another test recommendation",
    #         record_id=record_id
    #     )

    #     print("\nUPSERTED:")
    #     print(upserted.disease_name if upserted else "Not found")

    #     # 5. READ ALL USER RECORDS
    #     records = repository.get_user_records(
    #         user_id="test_user_001"
    #     )

    #     print("\nUSER HISTORY:")

    #     for item in records:
    #         print(
    #             item.id,
    #             item.username,
    #             item.plant_name,
    #             item.disease_name,
    #             item.created_at
    #         )

        # 6. DELETE
        deleted = repository.delete_record(
            record_id=record_id,
            user_id="test_user_001"
        )

        print("\nDELETED:", deleted)


if __name__ == "__main__":
    main()

