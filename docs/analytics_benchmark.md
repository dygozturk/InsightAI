# Analytics Engine Benchmark

## Overview

InsightAI supports two selectable analytics engines:
Pandas and DuckDB.

This benchmark evaluates their performance using
identical cleaned datasets and verifies report parity
before execution time measurements.

## Test Environment

- Benchmark date: December 23, 2026
- Operating system: Windows
- Processor: Intel Core i5-1035G1 @ 1.00 GHz
- Physical cores: 4
- Logical processors: 8
- Available system RAM: approximately 11.8 GiB
- Python: 3.12.1
- Pandas: 3.1.0
- DuckDB: 2.0.1

## Dataset

- Dataset: Online Retail II
- Worksheet: Year 2009-2010
- Total raw records: 525,461
- Total cleaned records: 504,730

## Methodology

- Identical cleaned DataFrames for both engines.
- One warm-up execution per engine.
- Report parity verification before timing.
- Five measured executions per engine.
- Alternating engine execution order.
- Timing with Python's perf_counter.
- Minimum, median and maximum execution times.
- Excel loading, validation and cleaning excluded.
- Analytics report generation and database connection
  overhead included.

## Benchmark Results

All execution times are reported in seconds.

| Raw rows | Cleaned rows | Pandas min | Pandas median | Pandas max | DuckDB min | DuckDB median | DuckDB max | Parity |
|---:|---:|---:|---:|---:|---:|---:|---:|:---:|
| 1,000 | 926 | 0.042516 | 0.052921 | 0.054093 | 0.080880 | 0.103172 | 0.118026 | PASS |
| 10,000 | 9,703 | 0.054365 | 0.057936 | 0.078558 | 0.107621 | 0.121808 | 0.134272 | PASS |
| 50,000 | 48,005 | 0.135930 | 0.147068 | 0.179618 | 0.193732 | 0.221756 | 0.250346 | PASS |
| 100,000 | 95,856 | 0.239828 | 0.265232 | 0.274931 | 0.291392 | 0.308578 | 0.331640 | PASS |
| 250,000 | 239,459 | 0.529447 | 0.540925 | 0.567841 | 0.552871 | 0.585597 | 0.608097 | PASS |
| 525,461 | 504,730 | 0.965616 | 1.017290 | 1.524063 | 0.976877 | 1.108292 | 1.332952 | PASS |

## Findings

- Pandas achieved lower median execution times across
  all six tested dataset sizes.
- The relative performance gap decreased at larger
  dataset sizes.
- All six report parity checks passed.
- Pandas remains the default analytics engine.
- DuckDB remains available as an alternative SQL-based
  analytics engine.

## Reproducing the Benchmark

Run the following Python code from the project root:

```python
from pathlib import Path

from backend.data_loader import RETAIL_DTYPES, load_dataset
from backend.data_validation import validate_retail_dataset
from backend.data_quality import classify_transactions
from backend.data_pipeline import clean_classified_transactions
from backend.analytics_benchmark import benchmark_analytics

raw_df = load_dataset(
    file_path=Path("data/raw/online_retail_II.xlsx"),
    sheet_name="Year 2009-2010",
    dtype=RETAIL_DTYPES,
)

sizes = [1000, 10000, 50000, 100000, 250000, len(raw_df)]

for size in dict.fromkeys(sizes):
    sample = raw_df.head(size).copy()
    validated = validate_retail_dataset(sample)
    classified = classify_transactions(validated)
    cleaned = clean_classified_transactions(classified)

    print("Raw rows:", len(sample))
    print(benchmark_analytics(cleaned, repeats=5))
```

The original measurements were collected in two batches:
1,000 to 100,000 rows, followed by 250,000 rows and
the complete worksheet.

## Limitations

Results depend on hardware, system load, dataset structure,
library versions and the current InsightAI implementation.

These measurements are not a universal comparison of
Pandas and DuckDB and do not include file loading or
data preprocessing time.

## Software Quality

- 1,548 passing tests
- 100% backend statement coverage
- 100% backend branch coverage
- 11 dedicated benchmark tests
