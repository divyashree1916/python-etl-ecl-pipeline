
import pandas as pd
from extract import extract_loan_data


def validate_loan_data(df):

    valid_records = []
    rejected_records = []

    for _, row in df.iterrows():

        errors = []

        if pd.isna(row["loan_id"]):
            errors.append("Missing Loan ID")

        if pd.isna(row["ead"]) or row["ead"] <= 0:
            errors.append("Invalid EAD")

        if pd.isna(row["pd"]) or not 0 <= row["pd"] <= 1:
            errors.append("Invalid PD")

        if pd.isna(row["lgd"]) or not 0 <= row["lgd"] <= 1:
            errors.append("Missing or invalid LGD")

        if row["stage"] not in [1, 2, 3]:
            errors.append("Invalid Stage")

        record = row.to_dict()

        if errors:
            record["rejection_reason"] = "; ".join(errors)
            rejected_records.append(record)
        else:
            valid_records.append(record)

    valid_df = pd.DataFrame(valid_records)
    rejected_df = pd.DataFrame(rejected_records)

    return valid_df, rejected_df


if __name__ == "__main__":

    source_df = extract_loan_data("2026-10-31")

    valid_df, rejected_df = validate_loan_data(source_df)

    print("\nVALID RECORDS:")
    print(valid_df)

    print("\nREJECTED RECORDS:")
    print(rejected_df)

    print("\nVALID COUNT:", len(valid_df))
    print("REJECTED COUNT:", len(rejected_df))
