"""
Irish Visitor Attractions 2023 — Analytics Pipeline
Data source: Fáilte Ireland Annual Visitor Attractions Survey

Usage:
    python run_pipeline.py

Output:
    data/processed/Irish_Visitor_Attractions_2023_Tableau.xlsx
"""

import sys
import os
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.ingest    import run as ingest
from src.transform import run as transform
from src.export    import run as export
from src.insights  import run as insights

if __name__ == "__main__":
    print()
    print("=" * 50)
    print("  Irish Visitor Attractions 2023 — Pipeline")
    print("=" * 50)

    start = time.time()

    ingest()
    transform()
    export()
    insights()

    elapsed = round(time.time() - start, 2)
    print()
    print("=" * 50)
    print(f"  ✅  Complete in {elapsed}s")
    print("  Output → data/processed/Irish_Visitor_Attractions_2023_Tableau.xlsx")
    print("=" * 50)
    print()
