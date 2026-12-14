import psycopg

CREATE_TABLE_ENERGY = """
CREATE TABLE IF NOT EXISTS energy_prices (
    id BIGSERIAL PRIMARY KEY,
    metric_id TEXT NOT NULL,
    metric_type TEXT NOT NULL,
    datetime_utc TIMESTAMPTZ NOT NULL,
    value NUMERIC(12, 7) NOT NULL,
    unit TEXT NOT NULL,
    geo_limit TEXT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_energy_prices_metric_datetime UNIQUE (metric_id, datetime_utc)
);
"""

CREATE_INDEX_SQL = """
CREATE INDEX IF NOT EXISTS ix_energy_prices_datetime_utc
    ON energy_prices (datetime_utc);
"""

CREATE_AUDIT_TABLE = """
CREATE TABLE IF NOT EXISTS etl_runs (
    id BIGSERIAL PRIMARY KEY,
    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    finished_at TIMESTAMPTZ,
    duration_seconds DOUBLE PRECISION CHECK (duration_seconds >= 0),
    rows_processed INTEGER NOT NULL DEFAULT 0 CHECK (rows_processed >= 0),
    status TEXT NOT NULL DEFAULT 'running'
        CHECK (status IN ('running', 'success', 'failed')),
    error_message TEXT
);
"""

CREATE_TABLE_USERS = """
CREATE TABLE IF NOT EXISTS users(
    id BIGSERIAL PRIMARY KEY,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK(role IN ('analyst', 'admin'))
);
"""

def init_schema(conn: psycopg.Connection) -> None:
    with conn.cursor() as cur:
        cur.execute(CREATE_TABLE_ENERGY)
        cur.execute(CREATE_AUDIT_TABLE)
        cur.execute(CREATE_INDEX_SQL)
        cur.execute(CREATE_TABLE_USERS)
