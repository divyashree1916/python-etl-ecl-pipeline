
import pandas as pd
from datetime import date
from sqlalchemy import text

from database import engine
from incremental_load import incremental_data_load


def test_historical_snapshots_load():

    test_loan_id = "HIST_TEST_001"

    test_data = pd.DataFrame([
        {
            "loan_id": test_loan_id,
            "ead": 620000,
            "pd": 0.02,
            "lgd": 0.45,
            "stage": 1,
            "reporting_date": date(2026, 9, 30),
            "ecl": 5580
        },
        {
            "loan_id": test_loan_id,
            "ead": 700000,
            "pd": 0.02,
            "lgd": 0.45,
            "stage": 1,
            "reporting_date": date(2026, 10, 31),
            "ecl": 6300
        }
    ])

    with engine.begin() as connection:

        # Ensure the synthetic test record does not already exist
        existing_count = connection.execute(
            text("""
                SELECT COUNT(*)
                FROM public.ecl_reporting
                WHERE loan_id = :loan_id
            """),
            {"loan_id": test_loan_id}
        ).scalar_one()

        assert existing_count == 0, (
            "Historical test records already exist."
        )

        # Load both historical snapshots
        loaded_count = incremental_data_load(
            test_data,
            connection
        )

        assert loaded_count == 2

        # Verify both reporting-date snapshots
        result = connection.execute(
            text("""
                SELECT loan_id, reporting_date, ead, ecl
                FROM public.ecl_reporting
                WHERE loan_id = :loan_id
                ORDER BY reporting_date
            """),
            {"loan_id": test_loan_id}
        ).fetchall()

        assert len(result) == 2

        assert result[0].reporting_date == date(2026, 9, 30)
        assert float(result[0].ead) == 620000
        assert float(result[0].ecl) == 5580

        assert result[1].reporting_date == date(2026, 10, 31)
        assert float(result[1].ead) == 700000
        assert float(result[1].ecl) == 6300

        print("Historical snapshots loaded and verified.")

        # Clean up synthetic records before transaction commit
        connection.execute(
            text("""
                DELETE FROM public.ecl_reporting
                WHERE loan_id = :loan_id
            """),
            {"loan_id": test_loan_id}
        )

    print("Historical snapshot test completed successfully.")
