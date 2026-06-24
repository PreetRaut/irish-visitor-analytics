# Irish Visitor Attractions Analytics Pipeline

> **Data source:** Fáilte Ireland Annual Visitor Attractions Survey 2023  
> **Tech stack:** Python · DuckDB · SQL · Pandas · Excel · Tableau Public

An end-to-end analytics pipeline that ingests, validates, transforms, and exports
363 Irish visitor attraction records into a Tableau-ready workbook — structured
around the same layered architecture used in production data platforms.

---

## What it does

**Ingestion (Bronze)** — Loads and validates the raw Fáilte Ireland CSV into DuckDB,
running seven automated data quality checks before any processing begins.

**Transformation (Silver → Gold)** — All analytical logic is written in SQL inside
DuckDB. Six Gold-layer views are produced using CTEs, window functions (`RANK`,
`FIRST_VALUE`, `SUM OVER`), `PARTITION BY`, and nested aggregations.

**Export** — All Gold views are written to a multi-sheet Excel workbook, ready to
connect directly to Tableau Public.

**Insights** — A final step queries the Gold layer and prints headline business
findings, including a full zoo & family attractions benchmark.

---

## Key findings

- **363 attractions** surveyed across 26 counties and 4 Fáilte Ireland brand regions
- **Historic Sites** is the largest category by attraction count (130), but
  **Natural Attractions** has the highest average attendance per site (289,154)
- **Dublin** accounts for the highest regional average (246,276 visits per attraction)
  despite having the fewest attractions of any region (60)
- **Dublin Zoo** (1,161,937 visits) is the #4 most-visited attraction in Ireland
  across all categories — and exceeds #2 + #3 in its own category combined

---

## Folder structure

```
irish-visitor-analytics/
├── run_pipeline.py          ← run this to execute the full pipeline
├── requirements.txt
├── .gitignore
├── data/
│   ├── raw/
│   │   └── failte_2023.csv  ← source data (Fáilte Ireland 2023)
│   └── processed/           ← generated output (gitignored)
│       └── Irish_Visitor_Attractions_2023_Tableau.xlsx
├── src/
│   ├── __init__.py
│   ├── ingest.py            ← Step 1: validate + load to DuckDB
│   ├── transform.py         ← Step 2: SQL Silver & Gold layers
│   ├── export.py            ← Step 3: write Gold to Excel
│   └── insights.py          ← Step 4: print business findings
└── database/                ← DuckDB file lives here (gitignored)
    └── .gitkeep
```

---

## Quick start

**Requirements:** Python 3.10 or later, Git

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/irish-visitor-analytics.git
cd irish-visitor-analytics

# 2. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate       # Mac/Linux
# venv\Scripts\activate        # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the full pipeline
python run_pipeline.py
```

The Excel output will appear at:
`data/processed/Irish_Visitor_Attractions_2023_Tableau.xlsx`

Open this in **Tableau Public** → Connect → Microsoft Excel.

---

## SQL techniques demonstrated

| Technique | Where used |
|---|---|
| CTE (`WITH ... AS`) | `gold_category_summary` |
| `RANK() OVER (ORDER BY ...)` | `gold_national_ranking` |
| `RANK() OVER (PARTITION BY ...)` | Within-category and within-region rank |
| `FIRST_VALUE() OVER (...)` | Gap vs category leader in `gold_zoo_spotlight` |
| `SUM() OVER ()` | Running % of national total |
| Cumulative window (`ROWS BETWEEN UNBOUNDED PRECEDING`) | Pareto running total |
| `NULLIF` (divide-by-zero guard) | Monthly visitor calculation |
| `CASE` statements | `Size_Band`, `Seasonality` derived columns |
| Nested aggregations | Region summary with `SUM(SUM(...)) OVER ()` |

---

## Data source

Fáilte Ireland, *Annual Visitor Attractions Survey – Analysis of 2023 Performance
and Attendances*. 373 attractions responded from a population of 512 (73% response
rate). This pipeline uses the 363 records that included a complete attendance figure.

[failteireland.ie/Research-Insights/Activities-Statistics-and-Reports.aspx](https://www.failteireland.ie/Research-Insights/Activities-Statistics-and-Reports.aspx)

> **Note:** Participation is voluntary. This is not a census of all Irish attractions —
> however, the largest and most-visited sites are well-represented in the data.
