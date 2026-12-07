
import pandas as pd
from sqlalchemy import text
from incremental_validate import incremental_data_validate
from incremental_transform import incremental_data_transform
from incremental_load import incremental_data_load
from database import engine


query = text("""
select loan_id, ead, pd, lgd, stage, reporting_date,updated_at
from public.loan_master
where updated_at>(
select last_successful_watermark 
from etl_watermark
where pipeline_name = :pipeline_name)
order by updated_at """)

with engine.connect() as connection:
    df = pd.read_sql(
        query,
        connection,
        params={"pipeline_name": "loan_etl_pipeline"}
    )

print("Incremental extraction completed")
print("Number of changed records:", len(df))
print(df)

# Validation
valid_df, invalid_df = incremental_data_validate(df)

# Transformation
transformed_data = incremental_data_transform(valid_df)
print("Final transformed valid records:", transformed_data)

# Load
loaded_data = incremental_data_load(transformed_data)
print("Final loaded valid records:", loaded_data)
