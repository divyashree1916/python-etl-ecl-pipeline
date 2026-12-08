
from validate import validate_loan_data


def incremental_data_validate(df):

    valid_df, invalid_df = validate_loan_data(df)

    print("Incremental data validation completed")
    print("Number of valid records:", len(valid_df))
    print("Number of invalid records:", len(invalid_df))

    print("\nValid records:")
    print(valid_df)

    print("\nInvalid records:")
    print(invalid_df)

    return valid_df, invalid_df
