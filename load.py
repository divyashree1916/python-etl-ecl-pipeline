
from sqlalchemy import text
from database import engine
from extract import extract_loan_data
from validate import validate_loan_data
from transform import calculate_ecl


def load_ecl_data(df):

    insert_query = text("""
        INSERT INTO ecl_reporting
        (loan_id, ead, pd, lgd, stage, ecl, reporting_date)
        VALUES
        (:loan_id, :ead, :pd, :lgd, :stage, :ecl, :reporting_date)
        ON CONFLICT (loan_id)
        DO UPDATE SET
            ead = EXCLUDED.ead,
            pd = EXCLUDED.pd,
            lgd = EXCLUDED.lgd,
            stage = EXCLUDED.stage,
            ecl = EXCLUDED.ecl,
            reporting_date = EXCLUDED.reporting_date,
            loaded_at = CURRENT_TIMESTAMP
    """)

    records = df[
        ["loan_id", "ead", "pd", "lgd",
         "stage", "ecl", "reporting_date"]
    ].to_dict(orient="records")

    try:
        with engine.begin() as connection:
            connection.execute(insert_query, records)

        print(f"Successfully loaded {len(records)} records.")

    except Exception as error:
        print("Loading failed:", error)
        raise


if __name__ == "__main__":

    source_df = extract_loan_data("2026-10-31")
    valid_df, rejected_df = validate_loan_data(source_df)
    transformed_df = calculate_ecl(valid_df)

    load_ecl_data(transformed_df)

