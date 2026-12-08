import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from sqlalchemy import text

from database import engine

from incremental_extract import (
    PIPELINE_NAME,
    extract_incremental_data
)
from incremental_validate import incremental_data_validate


def test_incremental_validation():

    # Step 1: Retrieve watermarks
    with engine.connect() as connection:

        high_watermark = connection.execute(
            text("SELECT CURRENT_TIMESTAMP")
        ).scalar_one()

        low_watermark = connection.execute(
            text("""
                SELECT last_successful_watermark
                FROM public.etl_watermark
                WHERE pipeline_name = :pipeline_name
            """),
            {"pipeline_name": PIPELINE_NAME}
        ).scalar_one()

        # Step 2: Extract incremental records
        df = extract_incremental_data(
            connection,
            low_watermark,
            high_watermark
        )

    # Step 3: Validate records
    valid_df, rejected_df = incremental_data_validate(df)

    # Step 4: Verify validation results
    assert len(valid_df) + len(rejected_df) == len(df)

    assert "rejection_reason" in rejected_df.columns

    print("\nIncremental validation test passed!")
    print("Extracted:", len(df))
    print("Valid:", len(valid_df))
    print("Rejected:", len(rejected_df))


if __name__ == "__main__":
    test_incremental_validation()
