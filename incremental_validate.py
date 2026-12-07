import pandas as pd


def incremental_data_validate(df):
    df = df.copy()
    # invalid conditions
    invalid_conditions = (
        df['loan_id'].isna() |
        (df['ead'] <= 0) |
        ~(df['pd'].between(0, 1)) |
        ~df['lgd'].between(0, 1) |
        ~df['stage'].isin([1, 2, 3])
    )

    valid_df = df[~invalid_conditions].copy()
    invalid_df = df[invalid_conditions].copy()

    print("Incremental data validation completed")
    print("Number of valid records:", len(valid_df))
    print("Number of invalid records:", len(invalid_df))
    print("Valid records:", valid_df)
    print("Invalid records:", invalid_df)
    return valid_df, invalid_df
