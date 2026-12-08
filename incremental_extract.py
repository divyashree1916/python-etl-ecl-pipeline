
import pandas as pd
from sqlalchemy import text

from database import engine
from incremental_validate import incremental_data_validate
from incremental_transform import incremental_data_transform
from incremental_load import incremental_data_load
from incremental_reject_load import incremental_reject_load


PIPELINE_NAME = "loan_etl_pipeline"


def extract_incremental_data(connection, low_watermark, high_watermark):
    query = text("""
        SELECT
            loan_id,
            ead,
            pd,
            lgd,
            stage,
            reporting_date,
            updated_at
        FROM public.loan_master
        WHERE updated_at > :low_watermark
          AND updated_at <= :high_watermark
        ORDER BY updated_at, loan_id
    """)

    return pd.read_sql(
        query,
        connection,
        params={
            "low_watermark": low_watermark,
            "high_watermark": high_watermark
        }
    )

def update_watermark(connection, low_watermark, high_watermark):

    query = text("""
        UPDATE public.etl_watermark
        SET last_successful_watermark = :high_watermark
        WHERE pipeline_name = :pipeline_name
          AND last_successful_watermark = :low_watermark
    """)

    result = connection.execute(
        query,
        {
            "high_watermark": high_watermark,
            "pipeline_name": PIPELINE_NAME,
            "low_watermark": low_watermark
        }
    )

    if result.rowcount != 1:
        raise RuntimeError(
            "Watermark update failed. "
            "The watermark may have been changed by another process."
        )

    print("Watermark updated successfully")
    print("New watermark:", high_watermark)

def run_incremental_etl():
    try:
        # Step 1: Capture fixed high watermark and extract data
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
            ).scalar_one_or_none()

            if low_watermark is None:
                raise ValueError(
                    f"No watermark found for {PIPELINE_NAME}"
                )

            df = extract_incremental_data(
                connection,
                low_watermark,
                high_watermark
            )

        print("Incremental extraction completed")
        print("Number of changed records:", len(df))

        # Step 2: Validate and transform
        valid_df, invalid_df = incremental_data_validate(df)

        print("Valid records:", len(valid_df))
        print("Invalid records:", len(invalid_df))

        transformed_data = incremental_data_transform(valid_df)

        # Step 3: Start one transaction for all database writes
        with engine.begin() as connection:

            rejected_count = incremental_reject_load(
                invalid_df,
                connection
            )

            print("Rejected records processed:", rejected_count)

            loaded_data = incremental_data_load(
                transformed_data,
                connection
            )

            print("Records loaded:", loaded_data)

            update_watermark(
                connection,
                low_watermark,
                high_watermark
            )

        # Transaction commits automatically when the block succeeds
        print("Incremental ETL completed successfully")

    except Exception as error:
        print("Incremental ETL failed:", error)
        raise
if __name__ == "__main__":
    run_incremental_etl()
