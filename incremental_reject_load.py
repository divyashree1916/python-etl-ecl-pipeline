

from unittest import result

import pandas as pd
from sqlalchemy import text


PIPELINE_NAME = "loan_etl_pipeline"


def incremental_reject_load(invalid_df, connection):

    if invalid_df.empty:
        print("No rejected records to store.")
        return 0

    required_columns = [
        'loan_id',
        'ead',
        'pd',
        'lgd',
        'stage',
        'reporting_date',
        'updated_at',
        'rejection_reason'
    ]

    missing_columns = [
        col for col in required_columns
        if col not in invalid_df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    df = invalid_df.copy()

    df['pipeline_name'] = PIPELINE_NAME
    df['source_updated_at'] = df['updated_at']

    insert_columns = [
        'pipeline_name',
        'loan_id',
        'ead',
        'pd',
        'lgd',
        'stage',
        'reporting_date',
        'source_updated_at',
        'rejection_reason'
    ]

    # Convert missing pandas values to Python None
    df = df.astype(object).where(pd.notna(df), None)

    records = df[insert_columns].to_dict(orient='records')

    query = text("""
        INSERT INTO public.etl_rejected_records (
            pipeline_name,
            loan_id,
            ead,
            pd,
            lgd,
            stage,
            reporting_date,
            source_updated_at,
            rejection_reason
        )
        VALUES (
            :pipeline_name,
            :loan_id,
            :ead,
            :pd,
            :lgd,
            :stage,
            :reporting_date,
            :source_updated_at,
            :rejection_reason
        )
        ON CONFLICT (
            pipeline_name,
            loan_id,
            source_updated_at,
            rejection_reason
        )
        DO NOTHING
    """)

    try:

        result = connection.execute(query, records)

        inserted_count = result.rowcount

        print("Rejected record loading completed")
        print("Records inserted:", inserted_count)
        print("Records skipped as duplicates:", len(records) - inserted_count)

        return inserted_count

    except Exception as error:
        print("Rejected record loading failed:", error)
        raise
