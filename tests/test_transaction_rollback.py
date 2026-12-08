
import pandas as pd
from datetime import date, datetime, timedelta
from sqlalchemy import text

from database import engine
from incremental_load import incremental_data_load
from incremental_reject_load import incremental_reject_load
from incremental_extract import update_watermark, PIPELINE_NAME


REJECT_LOAN_ID = "RB_REJECT_001"
VALID_LOAN_ID = "RB_VALID_001"


# Read the current watermark and ensure test records do not exist
with engine.connect() as connection:

    old_watermark = connection.execute(
        text("""
            SELECT last_successful_watermark
            FROM public.etl_watermark
            WHERE pipeline_name = :pipeline_name
        """),
        {"pipeline_name": PIPELINE_NAME}
    ).scalar_one()

    rejected_existing = connection.execute(
        text("""
            SELECT COUNT(*)
            FROM public.etl_rejected_records
            WHERE loan_id = :loan_id
        """),
        {"loan_id": REJECT_LOAN_ID}
    ).scalar_one()

    valid_existing = connection.execute(
        text("""
            SELECT COUNT(*)
            FROM public.ecl_reporting
            WHERE loan_id = :loan_id
        """),
        {"loan_id": VALID_LOAN_ID}
    ).scalar_one()


if rejected_existing or valid_existing:
    raise RuntimeError(
        "Test records already exist. Resolve them before running this test."
    )


print("Original watermark:", old_watermark)


new_watermark = old_watermark + timedelta(seconds=1)


invalid_df = pd.DataFrame([{
    "loan_id": REJECT_LOAN_ID,
    "ead": 100000,
    "pd": 1.20,
    "lgd": 0.50,
    "stage": 2,
    "reporting_date": date(2026, 11, 30),
    "updated_at": datetime.now(),
    "rejection_reason": "Intentional rollback test"
}])


valid_df = pd.DataFrame([{
    "loan_id": VALID_LOAN_ID,
    "ead": 200000,
    "pd": 0.02,
    "lgd": 0.45,
    "stage": 1,
    "reporting_date": date(2026, 11, 30),
    "ecl": 1800
}])


rollback_triggered = False


try:

    with engine.begin() as connection:

        rejected_count = incremental_reject_load(
            invalid_df,
            connection
        )

        assert rejected_count == 1
        print("Rejected record inserted inside transaction.")

        loaded_count = incremental_data_load(
            valid_df,
            connection
        )

        assert loaded_count == 1
        print("Valid record inserted inside transaction.")

        update_watermark(
            connection,
            old_watermark,
            new_watermark
        )

        print("Watermark updated inside transaction.")

        raise RuntimeError(
            "Intentional failure to test rollback."
        )


except RuntimeError as error:

    if str(error) != "Intentional failure to test rollback.":
        raise

    rollback_triggered = True
    print("\nExpected rollback triggered:", error)


assert rollback_triggered, "Rollback was not triggered."


# Verify database state after rollback
with engine.connect() as connection:

    rejected_count = connection.execute(
        text("""
            SELECT COUNT(*)
            FROM public.etl_rejected_records
            WHERE loan_id = :loan_id
        """),
        {"loan_id": REJECT_LOAN_ID}
    ).scalar_one()

    valid_count = connection.execute(
        text("""
            SELECT COUNT(*)
            FROM public.ecl_reporting
            WHERE loan_id = :loan_id
        """),
        {"loan_id": VALID_LOAN_ID}
    ).scalar_one()

    current_watermark = connection.execute(
        text("""
            SELECT last_successful_watermark
            FROM public.etl_watermark
            WHERE pipeline_name = :pipeline_name
        """),
        {"pipeline_name": PIPELINE_NAME}
    ).scalar_one()


print("\n--- ROLLBACK VERIFICATION ---")
print("Rejected test records remaining:", rejected_count)
print("Valid test records remaining:", valid_count)
print("Original watermark:", old_watermark)
print("Current watermark:", current_watermark)


assert rejected_count == 0, "Rejected record was not rolled back."
assert valid_count == 0, "Valid record was not rolled back."
assert current_watermark == old_watermark, "Watermark was not rolled back."

print("\nSUCCESS: All database changes were rolled back.")
