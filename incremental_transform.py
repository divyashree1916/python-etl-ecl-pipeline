
from transform import calculate_ecl


def incremental_data_transform(valid_df):

    if valid_df.empty:
        print("No valid records available for transformation")
        return calculate_ecl(valid_df)

    transformed_df = calculate_ecl(valid_df)

    print("Incremental data transformation completed")
    print("Transformed records:", len(transformed_df))
    print(transformed_df)

    return transformed_df
