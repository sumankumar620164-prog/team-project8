from pathlib import Path
import subprocess
import sys
import shutil

import duckdb


def test_repeat_load(tmp_path):

    # Create an isolated temporary project
    workspace = tmp_path / "workspace"
    project_dir = workspace / "team-project8"
    app_dir = project_dir / "app"
    data_dir = workspace / "TB_tickets_Nov25_Oct26"

    app_dir.mkdir(parents=True)
    data_dir.mkdir(parents=True)

    # Copy the existing loader
    original_loader = (
        Path(__file__).resolve().parents[1]
        / "app"
        / "loader.py"
    )

    shutil.copy(original_loader, app_dir / "loader.py")

    # Create a sample monthly CSV
    csv_file = data_dir / "TB_tickets_Jan26.csv"

    csv_file.write_text(
        "TICKET_ID,CREATED,CLOSED,ISSUE,AREA,STATE,VIA,"
        "CUST_NAME,PHONE,CUST_ID,PLAN\n"
        "101,2026-01-01,2026-01-02,Network,Mumbai,Closed,"
        "App,Customer1,1234567890,C001,Gold\n"
        "102,2026-01-03,2026-01-04,Billing,Pune,Closed,"
        "Web,Customer2,1234567891,C002,Silver\n",
        encoding="utf-8"
    )

    # FIRST LOAD
    first_run = subprocess.run(
        [sys.executable, str(app_dir / "loader.py")],
        cwd=project_dir,
        capture_output=True,
        text=True,
        check=True
    )

    db_path = project_dir / "civicpulse_loader.duckdb"

    con = duckdb.connect(str(db_path))

    first_count = con.execute(
        "SELECT COUNT(*) FROM raw_tickets"
    ).fetchone()[0]

    con.close()

    print("\nFirst load row count:", first_count)
    print(first_run.stdout)

    # SECOND LOAD - SAME MONTH
    second_run = subprocess.run(
        [sys.executable, str(app_dir / "loader.py")],
        cwd=project_dir,
        capture_output=True,
        text=True,
        check=True
    )

    con = duckdb.connect(str(db_path))

    second_count = con.execute(
        "SELECT COUNT(*) FROM raw_tickets"
    ).fetchone()[0]

    log_count = con.execute(
        "SELECT COUNT(*) FROM run_log"
    ).fetchone()[0]

    con.close()

    print("Second load row count:", second_count)
    print(second_run.stdout)

    # ASSERTIONS
    assert first_count == second_count
    assert log_count == 1
    assert "Already loaded, skipping:" in second_run.stdout