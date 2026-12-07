import pandas as pd


def incremental_data_transform(valid_df):
    df = valid_df.copy()
    # Transformations

    df['ecl'] = df['ead'] * df['pd'] * df['lgd']
    print("Incremental data transformation completed")
    print("Transformed records:", df)
    return df
