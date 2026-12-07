
import pandas as pd
from sqlalchemy import text

from database import engine


def extract_loan_data(reporting_date):

    query = text("""
        SELECT
            loan_id,
            ead,
            pd,
            lgd,
            stage,
            reporting_date
        FROM loan_master
        WHERE reporting_date = :reporting_date
        ORDER BY loan_id
    """)

    try:
        with engine.connect() as connection:

            df = pd.read_sql(
                query,
                connection,
                params={"reporting_date": reporting_date}
            )

        print("Data extraction successful!")
        print("Total records extracted:", len(df))

        return df

    except Exception as error:
        print("Data extraction failed:", error)
        return pd.DataFrame()


if __name__ == "__main__":

    loan_df = extract_loan_data("2026-10-31")

    print("\nExtracted Loan Data:")
    print(loan_df)

    print("\nDataFrame Information:")
    print(loan_df.info())
