import logging
import sys
from datetime import date
from zoneinfo import ZoneInfo

import pandas as pd

from energy_etl import pipeline
from energy_etl.logging_config import configure_logging
from energy_etl.params import QueryParams

logger = logging.getLogger(__name__)

MADRID_TZ = ZoneInfo("Europe/Madrid")
DISPLAY_DATE_FORMAT = "%Y-%m-%d %H:%M %Z"


def configure_display() -> None:
    pd.set_option('display.max_columns', None)
    pd.set_option('display.width', None)


def to_madrid_time(df: pd.DataFrame) -> pd.DataFrame:
    view = df.copy()
    datetimes = view["datetime"]
    if datetimes.dt.tz is not None:
        datetimes = datetimes.dt.tz_convert(MADRID_TZ)

    view["datetime"] = datetimes.dt.strftime(DISPLAY_DATE_FORMAT)
    return view


def main():
    configure_logging()
    params = QueryParams(
        start_date=date(2026, 11, 2),
        end_date=date(2026, 11, 4),
        time_trunc="hour",
    )

    try:
        df_result = pipeline.run_pipeline(params)
        configure_display()

        if df_result is not None and not df_result.empty:
            logger.info("Final result (Madrid time) - head:\n%s",
                        to_madrid_time(df_result.head(5)).to_string(index=False))
            logger.info("Final result (Madrid time) - tail:\n%s",
                        to_madrid_time(df_result.tail(5)).to_string(index=False))
    except Exception:
        logger.exception("CRITICAL ERROR: Pipeline failed.")
        sys.exit(1)


if __name__ == "__main__":
    main()
