
from validate import validate_loan_data


def calculate_ecl(valid_df):

    valid_df = valid_df.copy()

    valid_df["ecl"] = (
        valid_df["ead"] *
        valid_df["pd"] *
        valid_df["lgd"]
    )

    valid_df["ecl"] = valid_df["ecl"].round(2)

    return valid_df


if __name__ == "__main__":

    source_df = __import__(
        "extract"
    ).extract_loan_data("2026-10-31")

    valid_df, rejected_df = validate_loan_data(source_df)

    transformed_df = calculate_ecl(valid_df)

    print("\nTRANSFORMED ECL DATA:")
    print(transformed_df[
        ["loan_id", "ead", "pd", "lgd", "stage", "ecl"]
    ])
