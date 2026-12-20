"""Reproducible Experiment 03:
1. Python json.loads() vs float() upcast
2. pandas 3.0.2 nullable-column 19-digit ID corruption across 8 read_json / DataFrame / read_csv variants
3. Independent OOXML (xl/worksheets/sheet1.xml) inspection of SheetJS numeric vs string .xlsx exports
"""

import csv
import io
import json
import sys
import zipfile
from pathlib import Path

base_dir = Path(__file__).parent
fixture_dir = base_dir / "fixtures"

print("=== PYTHON ENVIRONMENT ===")
print("Python:", sys.version.split()[0])

raw_null = '[{"order_id": 1869745231982731264}, {"order_id": 1869745231982731265}, {"order_id": null}]'
records = json.loads(raw_null)
print("\n=== 1. STDLIB json.loads (ARBITRARY-PRECISION INT) ===")
print("row 0:", records[0]["order_id"], type(records[0]["order_id"]).__name__)
print("row 1:", records[1]["order_id"], type(records[1]["order_id"]).__name__)
print("distinct?:", records[0]["order_id"] != records[1]["order_id"])
print("float(row 0) == float(row 1)?:", float(records[0]["order_id"]) == float(records[1]["order_id"]))

try:
    import pandas as pd

    print(f"\n=== 2. PANDAS {pd.__version__} NULLABLE 19-DIGIT ID MATRIX ===")
    cases = [
        ("pd.read_json default", lambda: pd.read_json(io.StringIO(raw_null))),
        ("pd.read_json dtype='string'", lambda: pd.read_json(io.StringIO(raw_null), dtype={"order_id": "string"})),
        ("pd.read_json dtype=str", lambda: pd.read_json(io.StringIO(raw_null), dtype={"order_id": str})),
        ("pd.read_json dtype='Int64'", lambda: pd.read_json(io.StringIO(raw_null), dtype={"order_id": "Int64"})),
        ("pd.read_json dtype=False", lambda: pd.read_json(io.StringIO(raw_null), dtype=False)),
        ("pd.DataFrame(json.loads(...))", lambda: pd.DataFrame(json.loads(raw_null))),
        ("pd.DataFrame(json.loads(...), dtype=object)", lambda: pd.DataFrame(json.loads(raw_null), dtype=object)),
        (
            "pd.Series([r['order_id'] ...], dtype='Int64')",
            lambda: pd.DataFrame({"order_id": pd.Series([r["order_id"] for r in json.loads(raw_null)], dtype="Int64")}),
        ),
    ]
    for label, fn in cases:
        df = fn()
        print(f"  {label:46} | dtype={str(df['order_id'].dtype):8} | vals={df['order_id'].tolist()}")

    raw_csv_null = "order_id,amount\n1869745231982731264,129.99\n1869745231982731265,249.50\n,10.00\n"
    df_csv_def = pd.read_csv(io.StringIO(raw_csv_null))
    df_csv_str = pd.read_csv(io.StringIO(raw_csv_null), dtype={"order_id": str})
    print(f"  {'pd.read_csv default (1 empty cell)':46} | dtype={str(df_csv_def['order_id'].dtype):8} | vals={df_csv_def['order_id'].tolist()}")
    print(f"  {'pd.read_csv dtype=str (1 empty cell)':46} | dtype={str(df_csv_str['order_id'].dtype):8} | vals={df_csv_str['order_id'].tolist()}")
except ImportError:
    print("\npandas not installed; skipping pandas matrix.")

if (fixture_dir / "orders_raw.csv").exists():
    print("\n=== 3. RAW CSV BYTES VERIFICATION ===")
    with open(fixture_dir / "orders_raw.csv", "r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    print("CSV rows:", rows, "| distinct IDs?:", rows[1][0] != rows[2][0])

for fname in ["orders_numeric.xlsx", "orders_string.xlsx"]:
    p = fixture_dir / fname
    if p.exists():
        print(f"\n=== 4. OOXML SHEET1.XML ({fname}) ===")
        with zipfile.ZipFile(p, "r") as z:
            print(z.read("xl/worksheets/sheet1.xml").decode("utf-8"))
