import os
import sys
import duckdb
import pandas as pd

RAW_CSV = os.path.join("data", "raw", "failte_2023.csv")
DB_PATH = os.path.join("database", "attractions.duckdb")


def run():
    print("\n🔵  STEP 1 — Ingest & Validate")
    print("─" * 45)

    if not os.path.exists(RAW_CSV):
        print(f"   ❌  File not found: {RAW_CSV}")
        sys.exit(1)

    df = pd.read_csv(RAW_CSV)
    print(f"   Rows loaded  : {len(df):,}")
    print(f"   Columns      : {list(df.columns)}")

    print("\n   Running data quality checks...")
    passed = 0
    failed = 0

    def check(label, condition):
        nonlocal passed, failed
        if condition:
            print(f"   ✅  {label}")
            passed += 1
        else:
            print(f"   ❌  {label}")
            failed += 1

    check("File has at least 300 rows",            len(df) >= 300)
    check("No completely empty rows",              df.dropna(how="all").shape[0] == len(df))
    check("Attendance_2023 is numeric",            "Attendance_2023" in df.columns and pd.api.types.is_numeric_dtype(df["Attendance_2023"]))
    check("No negative attendance values",         (df["Attendance_2023"] >= 0).all())
    check("Every row has a County",                df["County"].notna().all())
    check("Every row has a Category",              df["Category"].notna().all())
    check("Admission values are valid",            df["Admission"].isin(["Free", "Fee charging"]).all())

    print(f"\n   Checks passed: {passed} / {passed + failed}")

    if failed > 0:
        print(f"\n   ❌  {failed} check(s) failed — review raw data before continuing.")
        sys.exit(1)

    os.makedirs("database", exist_ok=True)
    conn = duckdb.connect(DB_PATH)
    conn.execute("DROP TABLE IF EXISTS bronze_attractions")
    conn.execute("CREATE TABLE bronze_attractions AS SELECT * FROM df")
    row_count = conn.execute("SELECT COUNT(*) FROM bronze_attractions").fetchone()[0]
    conn.close()

    print(f"\n   ✅  bronze_attractions → {row_count:,} rows  ({DB_PATH})")


if __name__ == "__main__":
    run()
