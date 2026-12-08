
from load import load_ecl_data


def incremental_data_load(transformed_df, connection):

    if transformed_df.empty:
        print("No valid records to load.")
        return 0

    records_loaded = load_ecl_data(
        transformed_df,
        connection
    )

    print("Incremental data load completed")
    print("Number of records loaded:", records_loaded)

    return records_loaded
