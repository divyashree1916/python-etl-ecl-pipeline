
import pandas as pd


def validate_loan_data(df):

    required_columns = [
        "loan_id", "ead", "pd", "lgd", "stage"
    ]

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    if df.empty:
        valid_df = df.copy()
        rejected_df = df.copy()
        rejected_df["rejection_reason"] = pd.Series(dtype="object")
        return valid_df, rejected_df

    valid_records = []
    rejected_records = []

    for _, row in df.iterrows():

        reasons = []

        if pd.isna(row["loan_id"]) or str(row["loan_id"]).strip() == "":
            reasons.append("Missing loan_id")

        if pd.isna(row["ead"]):
            reasons.append("Missing EAD")
        elif row["ead"] <= 0:
            reasons.append("EAD must be greater than zero")

        if pd.isna(row["pd"]):
            reasons.append("Missing PD")
        elif not 0 <= row["pd"] <= 1:
            reasons.append("PD must be between 0 and 1")

        if pd.isna(row["lgd"]):
            reasons.append("Missing LGD")
        elif not 0 <= row["lgd"] <= 1:
            reasons.append("LGD must be between 0 and 1")

        if pd.isna(row["stage"]):
            reasons.append("Missing stage")
        elif row["stage"] not in [1, 2, 3]:
            reasons.append("Stage must be 1, 2 or 3")

        record = row.to_dict()

        if reasons:
            record["rejection_reason"] = "; ".join(reasons)
            rejected_records.append(record)
        else:
            valid_records.append(record)

    valid_df = pd.DataFrame(valid_records)
    rejected_df = pd.DataFrame(rejected_records)

    return valid_df, rejected_df
