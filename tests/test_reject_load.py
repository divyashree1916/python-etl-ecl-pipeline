
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
from sqlalchemy import text

from database import engine
from incremental_reject_load import incremental_reject_load


def test_rejected_record_duplicate_prevention():

    test_loan_id = "RB_REJ_001"

    invalid_df = pd.DataFrame([{
        "loan_id": test_loan_id,
        "ead": 100000,
        "pd": 1.20,
        "lgd": 0.50,
        "stage": 2,
        "reporting_date": "2026-10-31",
        "updated_at": pd.Timestamp("2026-12-08 17:00:00"),
        "rejection_reason": "PD must be between 0 and 1"
    }])

    try:
        with engine.begin() as connection:

            first_insert = incremental_reject_load(
                invalid_df,
                connection
            )

            second_insert = incremental_reject_load(
                invalid_df,
                connection
            )

            assert first_insert == 1
            assert second_insert == 0

        with engine.connect() as connection:

            count = connection.execute(
                text("""
                    SELECT COUNT(*)
                    FROM public.etl_rejected_records
                    WHERE loan_id = :loan_id
                """),
                {"loan_id": test_loan_id}
            ).scalar_one()

            assert count == 1

        print("\nRejected-record duplicate test passed!")

    finally:
        with engine.begin() as connection:
            connection.execute(
                text("""
                    DELETE FROM public.etl_rejected_records
                    WHERE loan_id = :loan_id
                """),
                {"loan_id": test_loan_id}
            )


if __name__ == "__main__":
    test_rejected_record_duplicate_prevention()
