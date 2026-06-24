import os
import duckdb

DB_PATH = os.path.join("database", "attractions.duckdb")


def run():
    print("\n🟡  STEP 2 — Transform  (Silver → Gold)")
    print("─" * 45)

    conn = duckdb.connect(DB_PATH)

    # Silver: cleaned and enriched with derived columns
    conn.execute("""
        CREATE OR REPLACE VIEW silver_attractions AS
        SELECT
            County, Region, Attraction, Attendance_2023,
            Admission, Category, MonthsOpen2023,
            CASE
                WHEN Attendance_2023 >= 500000 THEN 'Major (500k+)'
                WHEN Attendance_2023 >= 100000 THEN 'Large (100k-500k)'
                WHEN Attendance_2023 >= 30000  THEN 'Medium (30k-100k)'
                ELSE                                'Small (<30k)'
            END AS Size_Band,
            CASE
                WHEN MonthsOpen2023 IS NULL THEN 'Year-round (untracked)'
                WHEN MonthsOpen2023 >= 12   THEN 'Year-round'
                WHEN MonthsOpen2023 >= 9    THEN 'Extended Season (9-11 months)'
                WHEN MonthsOpen2023 >= 6    THEN 'Peak Season (6-8 months)'
                ELSE                             'Limited Season (<6 months)'
            END AS Seasonality,
            ROUND(Attendance_2023::DOUBLE / NULLIF(MonthsOpen2023, 0), 0) AS Avg_Monthly_Visitors
        FROM bronze_attractions
    """)
    print("   ✅  silver_attractions")

    # Gold 1: national ranking with window functions
    conn.execute("""
        CREATE OR REPLACE VIEW gold_national_ranking AS
        SELECT
            Attraction, County, Region, Category, Admission,
            Attendance_2023, Size_Band, Seasonality, Avg_Monthly_Visitors,
            RANK() OVER (ORDER BY Attendance_2023 DESC) AS National_Rank,
            RANK() OVER (PARTITION BY Category ORDER BY Attendance_2023 DESC) AS Rank_In_Category,
            RANK() OVER (PARTITION BY Region   ORDER BY Attendance_2023 DESC) AS Rank_In_Region,
            ROUND(100.0 * Attendance_2023 / SUM(Attendance_2023) OVER (), 2) AS Pct_Of_National_Total
        FROM silver_attractions
    """)
    print("   ✅  gold_national_ranking")

    # Gold 2: category summary
    conn.execute("""
        CREATE OR REPLACE VIEW gold_category_summary AS
        WITH base AS (
            SELECT
                Category,
                COUNT(*)                          AS Attraction_Count,
                SUM(Attendance_2023)              AS Total_Attendance,
                ROUND(AVG(Attendance_2023), 0)    AS Avg_Attendance,
                ROUND(MEDIAN(Attendance_2023), 0) AS Median_Attendance,
                MAX(Attendance_2023)              AS Max_Attendance,
                MIN(Attendance_2023)              AS Min_Attendance,
                ROUND(AVG(MonthsOpen2023), 1)     AS Avg_Months_Open,
                SUM(CASE WHEN Admission = 'Free'         THEN 1 ELSE 0 END) AS Free_Count,
                SUM(CASE WHEN Admission = 'Fee charging' THEN 1 ELSE 0 END) AS Fee_Count
            FROM silver_attractions
            GROUP BY Category
        )
        SELECT
            *,
            RANK() OVER (ORDER BY Total_Attendance DESC) AS Rank_By_Total_Attendance,
            ROUND(100.0 * Total_Attendance / SUM(Total_Attendance) OVER (), 2) AS Pct_Of_All_Attendance
        FROM base
        ORDER BY Total_Attendance DESC
    """)
    print("   ✅  gold_category_summary")

    # Gold 3: region summary
    conn.execute("""
        CREATE OR REPLACE VIEW gold_region_summary AS
        SELECT
            Region,
            COUNT(*)                           AS Attraction_Count,
            SUM(Attendance_2023)               AS Total_Attendance,
            ROUND(AVG(Attendance_2023), 0)     AS Avg_Attendance_Per_Attraction,
            MAX(Attendance_2023)               AS Top_Attraction_Attendance,
            ROUND(100.0 * SUM(Attendance_2023) / SUM(SUM(Attendance_2023)) OVER (), 2) AS Pct_Of_National_Total,
            SUM(CASE WHEN Admission = 'Free'         THEN 1 ELSE 0 END) AS Free_Attractions,
            SUM(CASE WHEN Admission = 'Fee charging' THEN 1 ELSE 0 END) AS Fee_Attractions,
            SUM(CASE WHEN Size_Band = 'Major (500k+)'     THEN 1 ELSE 0 END) AS Major_Count,
            SUM(CASE WHEN Size_Band = 'Large (100k-500k)' THEN 1 ELSE 0 END) AS Large_Count,
            SUM(CASE WHEN Size_Band = 'Medium (30k-100k)' THEN 1 ELSE 0 END) AS Medium_Count,
            SUM(CASE WHEN Size_Band = 'Small (<30k)'      THEN 1 ELSE 0 END) AS Small_Count
        FROM silver_attractions
        GROUP BY Region
        ORDER BY Total_Attendance DESC
    """)
    print("   ✅  gold_region_summary")

    # Gold 4: county summary (map layer)
    conn.execute("""
        CREATE OR REPLACE VIEW gold_county_summary AS
        SELECT
            County, Region,
            COUNT(*)                         AS Attraction_Count,
            SUM(Attendance_2023)             AS Total_Attendance,
            ROUND(AVG(Attendance_2023), 0)   AS Avg_Attendance,
            MAX(Attendance_2023)             AS Top_Attraction_Attendance,
            SUM(CASE WHEN Category = 'Zoos, Aquariums, Open Farms' THEN Attendance_2023 ELSE 0 END) AS Zoo_Category_Attendance,
            SUM(CASE WHEN Admission = 'Free'         THEN 1 ELSE 0 END) AS Free_Count,
            SUM(CASE WHEN Admission = 'Fee charging' THEN 1 ELSE 0 END) AS Fee_Count
        FROM silver_attractions
        GROUP BY County, Region
        ORDER BY Total_Attendance DESC
    """)
    print("   ✅  gold_county_summary")

    # Gold 5: zoo & family attractions spotlight
    conn.execute("""
        CREATE OR REPLACE VIEW gold_zoo_spotlight AS
        WITH zoo_ranked AS (
            SELECT * FROM gold_national_ranking
            WHERE Category = 'Zoos, Aquariums, Open Farms'
        )
        SELECT
            Rank_In_Category, National_Rank, Attraction, County, Region,
            Attendance_2023, Admission, Seasonality, Avg_Monthly_Visitors,
            ROUND(
                100.0 * (Attendance_2023 - FIRST_VALUE(Attendance_2023) OVER (ORDER BY Attendance_2023 DESC))
                / FIRST_VALUE(Attendance_2023) OVER (ORDER BY Attendance_2023 DESC),
                1
            ) AS Pct_Vs_Category_Leader,
            ROUND(100.0 * Attendance_2023 / SUM(Attendance_2023) OVER (), 2) AS Pct_Of_Zoo_Category_Total,
            ROUND(
                100.0 * SUM(Attendance_2023) OVER (
                    ORDER BY Attendance_2023 DESC
                    ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
                ) / SUM(Attendance_2023) OVER (),
                1
            ) AS Cumulative_Pct
        FROM zoo_ranked
        ORDER BY Attendance_2023 DESC
    """)
    print("   ✅  gold_zoo_spotlight")

    # Gold 6: free vs fee analysis
    conn.execute("""
        CREATE OR REPLACE VIEW gold_admission_analysis AS
        SELECT
            Admission,
            COUNT(*)                          AS Attraction_Count,
            SUM(Attendance_2023)              AS Total_Attendance,
            ROUND(AVG(Attendance_2023), 0)    AS Avg_Attendance,
            ROUND(MEDIAN(Attendance_2023), 0) AS Median_Attendance,
            ROUND(AVG(MonthsOpen2023), 1)     AS Avg_Months_Open,
            ROUND(100.0 * SUM(Attendance_2023) / SUM(SUM(Attendance_2023)) OVER (), 2) AS Pct_Of_Total_Attendance
        FROM bronze_attractions
        GROUP BY Admission
    """)
    print("   ✅  gold_admission_analysis")

    conn.close()
    print("\n   All transformations complete.")


if __name__ == "__main__":
    run()
