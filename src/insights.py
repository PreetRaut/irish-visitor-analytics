import os
import duckdb

DB_PATH = os.path.join("database", "attractions.duckdb")


def divider(title=""):
    if title:
        print(f"\n   ── {title} {'─' * (38 - len(title))}")
    else:
        print("   " + "─" * 43)


def run():
    print("\n🔎  STEP 4 — Business Insights")
    print("─" * 45)

    conn = duckdb.connect(DB_PATH)

    # Overview
    divider("Market Overview")
    total = conn.execute(
        "SELECT COUNT(*), SUM(Attendance_2023) FROM bronze_attractions"
    ).fetchone()
    print(f"   Attractions surveyed : {total[0]:,}")
    print(f"   Total visits (2023)  : {total[1]:,}")

    # Category breakdown
    divider("Attendance by Category")
    cats = conn.execute("""
        SELECT Category, Total_Attendance, Pct_Of_All_Attendance
        FROM gold_category_summary ORDER BY Rank_By_Total_Attendance
    """).fetchall()
    for c in cats:
        bar = "█" * int(float(c[2]) / 2)
        print(f"   {c[0]:<42}  {c[1]:>11,}  {float(c[2]):>5.1f}%  {bar}")

    # Regional split
    divider("Regional Split")
    regions = conn.execute("""
        SELECT Region, Attraction_Count, Total_Attendance,
               Pct_Of_National_Total, Avg_Attendance_Per_Attraction
        FROM gold_region_summary
    """).fetchall()
    for r in regions:
        print(f"   {r[0]:<30}  {r[1]:>3} attractions  "
              f"{r[2]:>11,} visits  "
              f"{float(r[3]):>5.1f}%  "
              f"avg {int(r[4]):,}/attraction")

    # Top 10 nationally
    divider("Top 10 Attractions Nationally")
    top10 = conn.execute("""
        SELECT National_Rank, Attraction, County, Category, Attendance_2023
        FROM gold_national_ranking WHERE National_Rank <= 10 ORDER BY National_Rank
    """).fetchall()
    for row in top10:
        print(f"   #{row[0]:<3}  {row[1]:<45}  {row[2]:<12}  {row[4]:>10,}")

    # Zoo spotlight
    divider("Zoo & Family Attractions — All 25")
    zoos = conn.execute("""
        SELECT Rank_In_Category, National_Rank, Attraction, County,
               Attendance_2023, Pct_Of_Zoo_Category_Total, Cumulative_Pct
        FROM gold_zoo_spotlight
    """).fetchall()
    print(f"   {'#Cat':>4}  {'#Nat':>4}  {'Attraction':<45}  "
          f"{'County':<12}  {'Visits':>10}  {'% Cat':>6}  {'Cum%':>5}")
    print("   " + "─" * 98)
    for z in zoos:
        print(f"   {z[0]:>4}  {z[1]:>4}  {z[2]:<45}  "
              f"{z[3]:<12}  {z[4]:>10,}  "
              f"{float(z[5]):>5.1f}%  "
              f"{float(z[6]):>4.1f}%")

    # Dublin Zoo deep-dive
    divider("Dublin Zoo — Key Figures")
    dz = conn.execute("""
        SELECT
            b.Attendance_2023,
            RANK() OVER (ORDER BY b.Attendance_2023 DESC) AS National_Rank,
            RANK() OVER (PARTITION BY b.Category ORDER BY b.Attendance_2023 DESC) AS Rank_In_Category,
            ROUND(100.0 * b.Attendance_2023 /
                (SELECT SUM(Attendance_2023) FROM bronze_attractions
                 WHERE Category = 'Zoos, Aquariums, Open Farms'), 1) AS Pct_Of_Zoo_Category,
            ROUND(b.Attendance_2023::DOUBLE / NULLIF(b.MonthsOpen2023, 0), 0) AS Avg_Monthly_Visitors
        FROM bronze_attractions b
        WHERE b.Attraction = 'Dublin Zoo'
    """).fetchone()
    print(f"   Attendance (2023)             : {dz[0]:,}")
    print(f"   National rank (all categories): #{dz[1]}")
    print(f"   Rank within Zoos category     : #{dz[2]}")
    print(f"   Share of zoo category total   : {float(dz[3]):.1f}%")
    print(f"   Avg monthly visitors          : {int(dz[4]):,}")

    second = conn.execute(
        "SELECT Attraction, Attendance_2023 FROM gold_zoo_spotlight WHERE Rank_In_Category = 2"
    ).fetchone()
    third = conn.execute(
        "SELECT Attraction, Attendance_2023 FROM gold_zoo_spotlight WHERE Rank_In_Category = 3"
    ).fetchone()
    combined = second[1] + third[1]
    print(f"\n   Dublin Zoo ({dz[0]:,}) exceeds")
    print(f"   #{2} {second[0]} ({second[1]:,})")
    print(f"   + #{3} {third[0]} ({third[1]:,})")
    print(f"   = {combined:,} combined  (+{dz[0] - combined:,} visits)")

    # Free vs fee
    divider("Free vs Fee Charging")
    fee = conn.execute("""
        SELECT Admission, Attraction_Count, Total_Attendance,
               Avg_Attendance, Median_Attendance, Avg_Months_Open, Pct_Of_Total_Attendance
        FROM gold_admission_analysis
    """).fetchall()
    for f in fee:
        print(f"   {f[0]:<16}  {f[1]:>3} attractions  "
              f"{f[2]:>12,} visits  "
              f"avg {int(f[3]):,}  median {int(f[4]):,}  "
              f"open {f[5]} months avg  "
              f"{float(f[6]):.1f}% of all visits")

    conn.close()
    divider()
    print("   ✅  Complete.")
    print("   Note: voluntary survey, 73% response rate — not a full census.")


if __name__ == "__main__":
    run()
