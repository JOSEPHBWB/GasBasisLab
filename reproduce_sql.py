"""Recreate the frozen GasBasisLab price tables and spot-basis attribution in DuckDB."""
import csv
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb

ROOT = Path(__file__).resolve().parent
SQL = ROOT / "sql"


def verify_inputs():
    files = []
    for line in (ROOT / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        path = ROOT / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Input hash mismatch: {name}")
        files.append(path)
    return files


def query_tables():
    with duckdb.connect() as db:
        db.read_csv(str(ROOT / "raw_monthly.csv"), header=True, all_varchar=True).create_view("monthly_raw")
        db.read_csv(str(ROOT / "raw_peyto.csv"), header=True, all_varchar=True).create_view("peyto_raw")
        result = db.execute((SQL / "validate_inputs.sql").read_text())
        audit = dict(zip([column[0] for column in result.description], result.fetchone()))
        if any(audit.values()):
            raise ValueError(f"Invalid price inputs: {audit}")
        db.execute((SQL / "reconstruct_basis.sql").read_text())
        monthly = db.execute("""
            SELECT month, hh, COALESCE(aeco, ''), COALESCE(CAST(basis AS VARCHAR), '')
            FROM monthly_basis ORDER BY month
        """).fetchall()
        quarterly = db.execute("""
            SELECT quarter, printf('%.3f', fiveA_usd), printf('%.3f', hh),
                printf('%.3f', spot), printf('%.3f', sevenA_usd),
                printf('%.3f', last_day), printf('%.3f', settlement)
            FROM quarterly_basis ORDER BY quarter
        """).fetchall()
        yoy = db.execute("""
            SELECT quarter, basis_change, aeco_contribution, henry_hub_contribution, aeco_share_pct
            FROM spot_yoy ORDER BY quarter
        """).fetchall()
    return monthly, quarterly, yoy


def verify_reference(files, monthly, quarterly):
    # The original scripts generate README/briefs. Run in a temporary copy
    # so neither the tracked reports nor original outputs are overwritten.
    with TemporaryDirectory() as directory:
        folder = Path(directory)
        for path in files + [ROOT / "inputs.sha256"]:
            shutil.copy2(path, folder / path.name)
        for script in ("reproduce.py", "check.py"):
            subprocess.run([sys.executable, str(ROOT / script)], cwd=folder, check=True)
        for name, rows in (("monthly", monthly), ("quarterly", quarterly)):
            with (folder / "results" / f"{name}.csv").open(newline="", encoding="utf8") as f:
                expected = list(csv.reader(f))[1:]
            if expected != [list(row) for row in rows]:
                raise ValueError(f"SQL does not reproduce the Python {name} table")
    print("SQL parity: 33 monthly rows and 22 quarterly spreads")


def write_table(name, header, rows):
    results = ROOT / "results"
    results.mkdir(exist_ok=True)
    with (results / (name + ".csv")).open("w", newline="", encoding="utf8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


def main():
    files = verify_inputs()
    monthly, quarterly, yoy = query_tables()
    verify_reference(files, monthly, quarterly)
    if len(yoy) != 7:
        raise ValueError("Expected seven year-over-year quarterly comparisons")
    for quarter, change, aeco, hh, _ in yoy:
        if abs(change - (aeco + hh)) > 1e-10:
            raise ValueError(f"Attribution does not reconcile: {quarter}")
    write_table("sql_monthly", ["month", "hh", "aeco", "basis"], monthly)
    write_table("sql_quarterly", ["quarter", "fiveA_usd", "hh", "spot", "sevenA_usd", "last_day",
                                  "settlement"], quarterly)
    write_table("sql_spot_yoy", ["quarter", "basis_change", "aeco_contribution",
                                 "henry_hub_contribution", "aeco_share_pct"], yoy)
    _, change, _, _, share = yoy[-1]
    print(f"2026 Q3 YoY narrowing: ${change:.2f}/MMBtu; AECO share: {share:.1f}%")


if __name__ == "__main__":
    main()
