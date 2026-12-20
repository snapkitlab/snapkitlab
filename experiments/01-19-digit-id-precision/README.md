# Experiment 01: 19-Digit ID Precision Loss Across JavaScript, Python/pandas & Excel OOXML

Reproducible scripts, fixtures, raw benchmark timings, and standalone CI assertions for studying 64-bit Snowflake / 19-digit order ID precision loss across JSON, JavaScript, Python/`pandas`, CSV, and `.xlsx` (OOXML).

## Tested Environment
- **OS**: Windows x64 (`win32 x64`)
- **Node.js**: `v24.14.0` (`V8 13.6.233.17-node.41`)
- **Python**: `3.11.9`
- **pandas**: `3.0.2`
- **SheetJS (`xlsx`)**: `0.18.5`

## Quick Reproduction
```bash
# 1. Display vs stored integer + 4 distributions of 100,000 19-digit IDs (zero dependencies)
node experiments/01-19-digit-id-precision/01_distribution_experiment.mjs

# 2. 8-case adversarial suite + 100,000-row (11.61 MB) 7-run benchmark + .xlsx fixtures
node experiments/01-19-digit-id-precision/02_js_parsers_benchmark.mjs

# 3. Python json.loads, pandas 3.0.2 nullable-column matrix, CSV & .xlsx XML inspection
python experiments/01-19-digit-id-precision/03_python_pandas_and_ooxml.py

# 4. Standalone CI precision assertions (zero external dependencies)
node --test experiments/01-19-digit-id-precision/04_ci_precision_assertions.test.mjs
```

## Summary of Verified Results

### 1. Four 100,000-ID Distributions Under Native `JSON.parse`
| Simulated Distribution (100,000 Distinct 19-Digit IDs) | Unique After `JSON.parse` | Duplicates | Exact Matches vs Original |
| :--- | :---: | :---: | :---: |
| 1. Sequential (`+1`) | 392 | 99,608 | 391 |
| 2. Bursts of 100 (`1,000` bursts spaced by `2^22`) | 1,000 | 99,000 | 1,000 |
| 3. Spaced by `2^22` (aligned to `256`) | 100,000 | 0 | 100,000 |
| 4. Spaced by `2^22` (**offset `+1`**) | **100,000** | **0** | **0** |

### 2. 100,000-Row (`11.61 MB` UTF-8) JavaScript Benchmark (2 warmup + 7 timed runs)
| Approach | Median (Min–Max) | 7 Timed Runs (ms) | Unique `order_id` | Unique Array `sku_id` |
| :--- | :---: | :--- | :---: | :---: |
| Native `JSON.parse` | **36.1 ms** (33.1–70.8) | `[47.6, 34.4, 36.1, 44.6, 33.7, 70.8, 33.1]` | 392 / 100,000 | 392 / 100,000 |
| Naive Regex *(colon removed from notes)* | **48.0 ms** (43.8–64.6) | `[47.3, 64.6, 48.0, 58.3, 47.0, 56.7, 43.8]` | 100,000 / 100,000 | 392 / 100,000 |
| `JSON.parse` reviver (`context.source`) | **305.5 ms** (273.7–346.8) | `[324.4, 291.9, 309.2, 285.9, 273.7, 346.8, 305.5]` | 100,000 / 100,000 | 100,000 / 100,000 |
| Single-pass Lexer + `JSON.parse` | **103.4 ms** (98.1–107.4) | `[98.1, 100.2, 101.4, 107.4, 104.7, 103.4, 104.5]` | 100,000 / 100,000 | 100,000 / 100,000 |

## Known Scope & Limitations
- Datasets are synthetically generated to expose precision boundaries; real-world collision rates depend on how your IDs are generated and distributed.
- Timings depend on CPU, OS, Node/V8 version, and JSON payload shape.
- Both safe parsers explicitly target **plain decimal** large integers and >15-significant-digit decimals; scientific notation literals (e.g., `1.869745231982731265e18`) are intentionally out of scope.
- Desktop Microsoft Excel / WPS interactive GUI save behavior was not automated in this repo; spreadsheet findings here verify SheetJS-generated OOXML (`xl/worksheets/sheet1.xml`) and raw CSV bytes, while desktop Excel default auto-conversion behavior references Microsoft Support documentation.

## Related Resources
- [Preventing 19-digit ID precision loss in JSON, pandas, and Excel (Full Bilingual Study)](https://snapkitlab.com/guides/prevent-excel-json-19-digit-id-precision-loss)
- [Browser-based JSON to Excel converter with 19-digit string protection](https://snapkitlab.com/json-to-excel)
