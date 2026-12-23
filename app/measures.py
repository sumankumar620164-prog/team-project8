from datetime import datetime
from pathlib import Path
import duckdb
import pandas as pd
import numpy as np

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR.parent / "TB_tickets_Nov25_Oct26"
DB_PATH = PROJECT_DIR / "civicpulse_loader.duckdb"


def calculate_measures(sla_hours=24):

   
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found: {DB_PATH}"
        )


    con = duckdb.connect(str(DB_PATH))

    try:
       
        df = con.execute(
            "SELECT * FROM raw_tickets"
        ).fetchdf()

    finally:
        con.close()

   
    def parse_dates(series):
        text = series.astype("string").str.strip()

        formats = [
            "%Y-%m-%dT%H:%M:%S",
            "%d-%m-%Y %H:%M",
            "%d/%m/%y %I:%M %p"
        ]

        parsed = pd.Series(
            pd.NaT,
            index=series.index,
            dtype="datetime64[ns]"
        )

        for fmt in formats:
            missing = parsed.isna() & text.notna()

            parsed.loc[missing] = pd.to_datetime(
                text.loc[missing],
                format=fmt,
                errors="coerce"
            )

        return parsed

    df["CREATED"] = parse_dates(df["CREATED"])
    df["CLOSED"] = parse_dates(df["CLOSED"])   

    
    volume = df["TICKET_ID"].nunique()

    
    closed_tickets = df[
        df["CLOSED"].notna()
        & df["CREATED"].notna()
        & (df["CLOSED"] >= df["CREATED"])
    ].copy()

    
    closed_tickets["close_hours"] = (
        closed_tickets["CLOSED"]
        - closed_tickets["CREATED"]
    ).dt.total_seconds() / 3600

    
    median_close_time = (
        closed_tickets["close_hours"].median()
    )

   
    p90_close_time = (
        closed_tickets["close_hours"].quantile(0.90)
    )

    
    open_backlog = df["CLOSED"].isna().sum()

    
    closed_within_sla = np.sum(
        closed_tickets["close_hours"] <= sla_hours
    )

    total_closed = len(closed_tickets)

    sla_percentage = (
        (closed_within_sla / total_closed) * 100
        if total_closed > 0 else np.nan
    )

    
    measures = pd.DataFrame({
        "Measure": [
            "Ticket Volume",
            "Median Time to Close (Hours)",
            "P90 Time to Close (Hours)",
            "Open Backlog",
            "Closed Within SLA (%)"
        ],
        "Value": [
            volume,
            median_close_time,
            p90_close_time,
            open_backlog,
            sla_percentage
        ]
    })

    return measures


if __name__ == "__main__":

    result = calculate_measures(sla_hours=24)

    print("\nTARANG BROADBAND - TICKET MEASURES")
    print("=" * 45)
    print(result.to_string(index=False))
