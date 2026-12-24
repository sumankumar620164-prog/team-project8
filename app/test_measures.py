import pandas as pd
import numpy as np

# Small hand-made test data
df = pd.DataFrame({
    "TICKET_ID": ["T1", "T2", "T3", "T4"],
    "CREATED": pd.to_datetime([
        "2025-01-01 09:00",
        "2025-01-01 10:00",
        "2025-01-01 11:00",
        "2025-01-01 12:00"
    ]),
    "CLOSED": pd.to_datetime([
        "2025-01-01 10:00",
        "2025-01-01 14:00",
        "2025-01-01 23:00",
        None
    ])
})

# Expected values
volume = df["TICKET_ID"].nunique()

closed = df[df["CLOSED"].notna()].copy()
closed["close_hours"] = (
    closed["CLOSED"] - closed["CREATED"]
).dt.total_seconds() / 3600

median = closed["close_hours"].median()
p90 = closed["close_hours"].quantile(0.90)
backlog = df["CLOSED"].isna().sum()

within_sla = (closed["close_hours"] <= 24).sum()
sla_percentage = within_sla / len(closed) * 100

assert volume == 4
assert median == 4
assert abs(p90 - 10.4) < 0.001
assert backlog == 1
assert abs(sla_percentage - 100) < 0.001

print("All 5 measure tests passed!")