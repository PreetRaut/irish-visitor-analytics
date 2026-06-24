import os
import duckdb
import pandas as pd

DB_PATH     = os.path.join("database", "attractions.duckdb")
OUTPUT_DIR  = os.path.join("data", "processed")
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "Irish_Visitor_Attractions_2023_Tableau.xlsx")

EXPORTS = [
    ("silver_attractions",      "All_Attractions"),
    ("gold_national_ranking",   "National_Ranking"),
    ("gold_category_summary",   "By_Category"),
    ("gold_region_summary",     "By_Region"),
    ("gold_county_summary",     "By_County"),
    ("gold_zoo_spotlight",      "Zoo_Family_Spotlight"),
    ("gold_admission_analysis", "Free_vs_Fee"),
]


def run():
    print("\n🟢  STEP 3 — Export to Excel")
    print("─" * 45)

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    conn = duckdb.connect(DB_PATH)

    with pd.ExcelWriter(OUTPUT_FILE, engine="openpyxl") as writer:
        for view_name, sheet_name in EXPORTS:
            df = conn.execute(f"SELECT * FROM {view_name}").df()
            df.to_excel(writer, sheet_name=sheet_name, index=False)
            print(f"   ✅  {sheet_name:<30}  {len(df):>4} rows")

    conn.close()
    file_size_kb = round(os.path.getsize(OUTPUT_FILE) / 1024, 1)
    print(f"\n   📊  Saved → {OUTPUT_FILE}  ({file_size_kb} KB)")


if __name__ == "__main__":
    run()
