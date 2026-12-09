import pandas as pd

from database.connection import get_connection
from database.schema import init_schema
from energy_etl.extract import extract_data
from energy_etl.load import prepare_records, upsert_records
from energy_etl.params import QueryParams
from energy_etl.transform import transform_data


FINISH_RUN_SQL = """
UPDATE etl_runs
SET status = %s,
    rows_processed = %s,
    error_message = %s,
    finished_at = statement_timestamp(),
    duration_seconds = EXTRACT(EPOCH FROM statement_timestamp() - started_at)
WHERE id = %s
"""


def run_pipeline(params: QueryParams) -> pd.DataFrame | None:
    with get_connection() as conn:
        with conn.transaction():
            init_schema(conn)
            row = conn.execute("INSERT INTO etl_runs DEFAULT VALUES RETURNING id").fetchone()
            if row is None:
                raise RuntimeError("Could not register the pipeline run.")
            run_id = row[0]

        try:
            print(f"Extracting data from {params.start_date} to {params.end_date}...")
            raw_json = extract_data(params=params)
            df = transform_data(raw_json=raw_json, params=params) if raw_json else None
            records = prepare_records(df) if df is not None and not df.empty else []

            with conn.transaction():
                loaded_rows = upsert_records(conn, records) if records else 0
                conn.execute(FINISH_RUN_SQL, ("success", loaded_rows, None, run_id))
        except Exception as error:
            try:
                with conn.transaction():
                    conn.execute(FINISH_RUN_SQL, ("failed", 0, str(error), run_id))
            except Exception as audit_error:
                error.add_note(f"Could not update audit for run {run_id}: {audit_error}")
            raise

    print(f"Pipeline run {run_id} finished: {loaded_rows} rows upserted.")
    return df
