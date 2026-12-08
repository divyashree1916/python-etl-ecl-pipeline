
from sqlalchemy import text
from database import engine
from extract import extract_loan_data
from validate import validate_loan_data
from transform import calculate_ecl


def load_ecl_data(df, connection):

    if df.empty:
        print("No valid records available for loading.")
        return 0

    required_columns = [
        "loan_id",
        "ead",
        "pd",
        "lgd",
        "stage",
        "ecl",
        "reporting_date"
    ]

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    if df.duplicated(
        subset=["loan_id", "reporting_date"]
    ).any():
        raise ValueError(
            "Duplicate loan_id and reporting_date combinations found."
        )

    insert_query = text("""
        INSERT INTO public.ecl_reporting
        (
            loan_id,
            ead,
            pd,
            lgd,
            stage,
            ecl,
            reporting_date
        )
        VALUES
        (
            :loan_id,
            :ead,
            :pd,
            :lgd,
            :stage,
            :ecl,
            :reporting_date
        )
        ON CONFLICT (loan_id, reporting_date)
        DO UPDATE SET
            ead = EXCLUDED.ead,
            pd = EXCLUDED.pd,
            lgd = EXCLUDED.lgd,
            stage = EXCLUDED.stage,
            ecl = EXCLUDED.ecl,
            loaded_at = CURRENT_TIMESTAMP
    """)

    records = df[required_columns].to_dict(
        orient="records"
    )

    connection.execute(insert_query, records)

    print(f"Successfully loaded {len(records)} records.")

    return len(records)


if __name__ == "__main__":

    source_df = extract_loan_data("2026-10-31")

    valid_df, rejected_df = validate_loan_data(source_df)

    print(f"Valid records: {len(valid_df)}")
    print(f"Rejected records: {len(rejected_df)}")

    transformed_df = calculate_ecl(valid_df)

    try:
        with engine.begin() as connection:
            load_ecl_data(transformed_df, connection)

    except Exception as error:
        print("Loading failed:", error)
        raise
