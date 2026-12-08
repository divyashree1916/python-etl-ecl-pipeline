
def calculate_ecl(valid_df):

    if valid_df.empty:
        return valid_df.copy()

    df = valid_df.copy()

    required_columns = ["ead", "pd", "lgd"]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    df["ecl"] = (
        df["ead"] *
        df["pd"] *
        df["lgd"]
    ).round(2)

    return df


if __name__ == "__main__":

    from extract import extract_loan_data
    from validate import validate_loan_data

    source_df = extract_loan_data("2026-10-31")

    valid_df, rejected_df = validate_loan_data(source_df)

    transformed_df = calculate_ecl(valid_df)

    print("\nTRANSFORMED ECL DATA:")
    print(
        transformed_df[
            ["loan_id", "ead", "pd", "lgd", "stage", "ecl"]
        ]
    )
