import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
SOURCE_DIR = PROJECT_DIR / "data"
OUTPUT_DIR = PROJECT_DIR / "dashboard_data"

OUTPUT_DIR.mkdir(exist_ok=True)

files = sorted(SOURCE_DIR.glob("TB_tickets_*.csv"))
files = [f for f in files if f.name != "TB_tickets_targets.csv"]

id_mapping = {}
next_id = 1

for file in files:
    df = pd.read_csv(file, dtype=str)

    # Retain only dashboard-required columns
    columns = [
        "TICKET_ID", "CREATED", "CLOSED",
        "ISSUE", "AREA", "STATE", "VIA"
    ]

    df = df[columns].copy()

    # Replace original ticket IDs with anonymised IDs.
    # Repeated IDs receive the same anonymised ID.
    new_ids = []

    for original_id in df["TICKET_ID"]:
        if pd.isna(original_id) or not original_id.strip():
            new_ids.append(None)
            continue

        if original_id not in id_mapping:
            id_mapping[original_id] = f"TICKET_{next_id:06d}"
            next_id += 1

        new_ids.append(id_mapping[original_id])

    df["TICKET_ID"] = new_ids

    # Save sanitised monthly file
    output_file = OUTPUT_DIR / file.name
    df.to_csv(output_file, index=False)

    print("Sanitised:", file.name)

print("\nSanitisation completed.")
print("Files saved in:", OUTPUT_DIR)
