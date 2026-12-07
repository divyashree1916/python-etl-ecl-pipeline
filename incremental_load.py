from sqlalchemy import text
from database import engine


def incremental_data_load(transformed_df):

    if transformed_df.empty:
        print("No valid records to load.")
        return

    query = text("""
    Insert into public.ecl_reporting (
    loan_id, ead, pd, lgd, stage, reporting_date, ecl)
    values(:loan_id, :ead, :pd, :lgd, :stage, :reporting_date, :ecl)
    on conflict (loan_id) 
    do update set
    ead = excluded.ead,
    pd = excluded.pd,   
    lgd = excluded.lgd,
    stage = excluded.stage, 
    reporting_date = excluded.reporting_date,
    ecl = excluded.ecl,
    loaded_at = current_timestamp""")

    records = transformed_df[['loan_id', 'ead', 'pd', 'lgd', 'stage',
                       'reporting_date', 'ecl']].to_dict(orient='records')
    with engine.begin() as connection:
        connection.execute(query, records)
    print("Incremental data load completed")
    print("Number of records loaded:", len(records))
    return len(records)
