# Structured Query Engine

InsightAI — Phase 5: API and SQL Integration  
Development session: December 24–25, 2026  
Latest verified local test run: December 25, 2026 (Türkiye local time)

## Purpose and scope

InsightAI supports two analytical workflows. The full-report workflow computes the existing retail summary using Pandas (default) or DuckDB. The structured query workflow computes a specific requested metric, optionally grouped, filtered, sorted and limited, using DuckDB. Both reuse the retail data pipeline.

A query plan is a typed description of analytical intent, not a string of executable SQL. This design provides a bounded interface for future natural-language-to-plan integration. LLM generation, arbitrary SQL execution, arbitrary schemas and public deployment are outside the current milestone.

## Architecture

```mermaid
flowchart TD
    A[CSV or XLSX + JSON plan] --> B[RequestSizeMiddleware]
    B --> C[POST /analysis/query]
    C --> D[QueryPlan validation]
    C --> E[Shared temporary dataset handling]
    D --> F[Query Service]
    E --> F
    F --> G[Retail loading, validation, classification and cleaning]
    F --> H[Query Builder]
    H --> I[CompiledQuery: SQL, parameters, required columns]
    G --> J[DuckDB executor]
    I --> J
    J --> K[JSON-compatible query result]
    K --> L[QueryResponse validation]
    L --> M[HTTP response]
```

| Module | Responsibility |
|---|---|
| `backend/query_plan.py` | Strict Pydantic models, allowed metrics and dimensions, filter validation and limits |
| `backend/query_builder.py` | Compile a validated plan into internally generated SELECT SQL, bound parameters and required columns |
| `backend/sql_engine.py` | Validate DataFrame inputs and columns, register cleaned data as `sales`, execute internally compiled queries and return DataFrame results |
| `backend/query_service.py` | Orchestrate retail loading/preprocessing, query execution and JSON-compatible result construction |
| `backend/api/schemas.py` | Validate query response structure, counts, column names and row values |
| `backend/api/routers/analysis.py` | Receive multipart data and JSON plan; validate plan; manage temporary files; call the service |
| `backend/api/middleware.py` | Limit declared and actual request-body size for both analytical POST routes |

The separate query service avoids computing unrelated full-report metrics. The existing report endpoint remains backward compatible, including engine selection.

## Query contract

| Field | Type / values | Default |
|---|---|---|
| `metric` | `row_count`, `total_revenue`, `total_orders`, `total_units_sold` | Required |
| `group_by` | `country`, `stock_code`, or null | null |
| `filters.country` | Non-empty string (1–200 characters after trimming), or null | null |
| `filters.stock_code` | Non-empty string (1–200 characters after trimming), or null | null |
| `sort_direction` | `asc` or `desc` | `desc` |
| `limit` | Integer from 1 to 1,000 inclusive | 100 |

Filters are exact matches; when both are supplied, both conditions must be satisfied. Grouping is optional and limited to one supported dimension. Sorting uses the metric and, for grouped results, a stable ascending group-key tie break, with nulls last. Unknown fields and unsupported values are rejected. Input validation is strict and models are frozen; plans are revalidated at the compilation/service boundaries.

### Metric semantics

Metrics are calculated over the validated and cleaned retail dataset after applying the plan's filters.

| Metric | Meaning |
|---|---|
| `row_count` | Number of matching cleaned sales records |
| `total_revenue` | Sum of Quantity × Price |
| `total_orders` | Count of distinct Invoice identifiers |
| `total_units_sold` | Sum of Quantity |

Grouped metrics are calculated within each group. Distinct order counts should not be added across groups to infer overall orders, because the same invoice may occur in multiple groups. The query output row limit is not a limit on input rows processed.

### Example plans

Overall total revenue:

```json
{"metric": "total_revenue"}
```

Top five countries by revenue:

```json
{
  "metric": "total_revenue",
  "group_by": "country",
  "sort_direction": "desc",
  "limit": 5
}
```

Total revenue for Turkey:

```json
{
  "metric": "total_revenue",
  "filters": {"country": "Turkey"}
}
```

Product quantities in Turkey, lowest first:

```json
{
  "metric": "total_units_sold",
  "group_by": "stock_code",
  "filters": {"country": "Turkey"},
  "sort_direction": "asc",
  "limit": 10
}
```

### Query compilation and execution

For example, the verified builder smoke test used the following plan:

```python
from backend.query_plan import QueryPlan
from backend.query_builder import build_query

compiled = build_query(
    QueryPlan(metric="row_count", group_by="country", limit=5)
)
print(compiled)
```

Its generated SQL was equivalent to:

```sql
SELECT "Country" AS "country", COUNT(*) AS "row_count"
FROM sales
GROUP BY "Country"
ORDER BY "row_count" DESC NULLS LAST, "country" ASC NULLS LAST
LIMIT ?
```

The corresponding parameters are `(5,)` and the required columns are `("Country",)`. Filter values are also bound as parameters rather than interpolated into SQL. SQL expressions, column references and sort tokens are selected internally from fixed mappings.

The shared DuckDB execution helper creates an in-memory connection with `enable_external_access=False`, registers the DataFrame as `sales`, executes the internal SQL with its parameters, obtains a result DataFrame and closes the connection. Existing predefined queries continue using the same execution helper.

## Python usage

From the repository root, with the virtual environment active:

```python
from backend.query_plan import QueryPlan
from backend.query_service import query_file

plan = QueryPlan(
    metric="total_revenue",
    group_by="country",
    limit=5,
)

result = query_file("sample.csv", plan)
print(result)
```

For an existing pandas DataFrame with canonical retail columns or supported aliases:

```python
from backend.query_plan import QueryPlan
from backend.query_service import query_dataframe

def revenue_for_turkey(df):
    plan = QueryPlan.model_validate({
        "metric": "total_revenue",
        "filters": {"country": "Turkey"},
    })
    return query_dataframe(df, plan)
```

The Query Service reuses validation, classification and cleaning from the retail pipeline. It returns metadata, the validated plan, ordered columns and result rows rather than generating a complete sales report.

## REST API usage

Start the local development server:

```bash
python -m uvicorn backend.api.main:app --reload
```

Open http://127.0.0.1:8000/docs and select **POST /analysis/query** → **Try it out**.

| Request field | Format |
|---|---|
| `file` | Required CSV or XLSX file |
| `plan` | Required JSON string representing a query plan, maximum 8,192 characters |

The request uses `multipart/form-data`, not a standalone JSON body. No raw SQL parameter is exposed. The query endpoint uses DuckDB; `POST /analysis/upload?engine=pandas` or `?engine=duckdb` remains available for complete reports.

Create a UTF-8 file named `sample.csv` with the following three rows:

```csv
Invoice,StockCode,Description,Quantity,InvoiceDate,Price,Customer ID,Country
001,85048,Kalem,2,2009-12-01,3.50,101,Turkey
001,22041,Defter,1,2009-12-01,5.00,101,Turkey
002,85048,Kalem,4,2009-12-02,3.50,102,France
```

Choose the file in Swagger, paste the country grouping plan from above in the `plan` field and select **Execute**. Linux/macOS curl equivalent:

```bash
curl -X POST http://127.0.0.1:8000/analysis/query \
  -F 'file=@sample.csv;type=text/csv' \
  -F 'plan={"metric":"total_revenue","group_by":"country","sort_direction":"desc","limit":5}'
```

Expected HTTP 200 response for this filename and data (the same values were manually verified using `insightai_query_test.csv`):

```json
{
  "metadata": {
    "source": "sample.csv",
    "raw_rows": 3,
    "cleaned_rows": 3,
    "result_rows": 2
  },
  "query_plan": {
    "metric": "total_revenue",
    "group_by": "country",
    "filters": {
      "country": null,
      "stock_code": null
    },
    "sort_direction": "desc",
    "limit": 5
  },
  "columns": ["country", "total_revenue"],
  "rows": [
    {"country": "France", "total_revenue": 14},
    {"country": "Turkey", "total_revenue": 12}
  ]
}
```

The filter-only Turkey plan returned total revenue 12, with three raw rows, three cleaned rows and one returned result row. The raw and cleaned row counts refer to preprocessing of the dataset; result rows count the output records, not the number of matching source rows.

### Response validation and errors

The response model validates metadata counts, expected columns, the returned row count and its limit, row key consistency and metric/dimension value types. Numerical output is checked for JSON-compatible finite values. The original uploaded filename is returned as the source rather than the private temporary path.

| HTTP status | Example |
|---|---|
| 200 | Valid structured query |
| 400 | Invalid filename, empty file or invalid declared request length |
| 413 | Configured request/file size exceeded |
| 415 | Unsupported file format |
| 422 | Invalid plan, missing/invalid input or invalid/unreadable dataset |
| 500 | Unexpected internal error or invalid server response |

The manually verified invalid-plan response was HTTP 422:

```json
{
  "code": "unprocessable_entity",
  "detail": "Invalid query plan."
}
```

Shared exception handling produces standardized JSON errors without exposing unexpected internal exception messages in the response.

## Security and reliability design

| Implemented control | Purpose |
|---|---|
| Strict query-plan schema and unknown-field rejection | Constrain the accepted analytical request |
| Fixed SQL expression/identifier mappings | Prevent callers from supplying executable SQL syntax |
| Bound values and limits | Keep filter values as data rather than SQL expressions |
| Required-column checks | Reject incompatible DataFrames before execution |
| In-memory connection with external access disabled | Restrict DuckDB external file/network access for this execution path |
| Temporary file context management | Clean up upload files on normal completion and tested failure paths |
| File-type, filename and size validation | Reject invalid uploads within the supported local workflow |
| ASGI declared/actual request-size checks | Limit multipart request-body size for both analytical POST endpoints |
| Typed response and centralized error handling | Validate the response contract and standardize failure responses |

The in-memory connection and allowlisted SELECT generation are defense-in-depth controls, not a claim that the database or application is a complete security sandbox. The result limit does not necessarily bound parsing, sorting, aggregation, scanning, execution time or memory. User authentication, authorization, rate limiting, timeout/resource policies, concurrency testing and deployment hardening remain separate production-readiness requirements.

## Verified test results

The following counts summarize local focused test runs. The SQL engine suite is a regression suite; request-limit tests include the original 13 cases plus nine new parameterized cases.

| Suite | Passing tests |
|---|---:|
| Query plan | 45 |
| Query builder | 26 |
| Query executor | 35 |
| Existing SQL engine regression | 132 |
| Query service | 26 |
| API query response schemas | 27 |
| API query endpoint | 33 |
| API request limits (both routes) | 22 |

Focused query plan, builder, executor and existing SQL regression tests: 238 passed, 207 statements and 64 branches, 100% measured coverage.

Full backend progression:

| Milestone | Passing tests |
|---|---:|
| Previous engine-benchmark baseline | 1,548 |
| Query plan, builder and executor | 1,654 |
| Query Service | 1,680 |
| Query API and response/request-limit integration | 1,749 |

The full backend run added 201 tests relative to the prior baseline. The final command was:

```bash
python -m pytest tests/ -q --cov=backend --cov-branch --cov-report=term-missing
```

Observed result (Windows, Python 3.12.1):

```text
Name     Stmts    Miss    Branch    BrPart    Cover
TOTAL     1546       0       420         0     100%
1749 passed in 81.46s (0:01:21)
```

| Measured module | Statements | Branches | Missing statements / partial branches | Coverage |
|---|---:|---:|---:|---:|
| query_plan.py | 19 | 0 | 0 / 0 | 100% |
| query_builder.py | 39 | 12 | 0 / 0 | 100% |
| sql_engine.py | 149 | 52 | 0 / 0 | 100% |
| query_service.py | 25 | 2 | 0 / 0 | 100% |
| api/routers/analysis.py | 58 | 12 | 0 / 0 | 100% |
| api/schemas.py | 153 | 20 | 0 / 0 | 100% |
| api/middleware.py | 62 | 16 | 0 / 0 | 100% |
| **Full backend** | **1,546** | **420** | **0 / 0** | **100%** |

The reported coverage describes the measured backend, not exhaustive test correctness, performance or security. The dependency versions used during this development phase include Python 3.12.1, Pandas 3.1.0 and DuckDB 2.0.1.

### Development correction: DuckDB connection test

During executor testing, the external-access setting check used `fetchone()[0]`, leaving the result unfinished on the tested DuckDB version. The next operation on that connection failed with a resource-in-use exception. The test was corrected to consume the complete result with `fetchall()[0][0]`, after which the targeted test and the complete focused executor/SQL suites passed. This was a test-harness correction; disabling external access was preserved.

## Real-data API parity

The first 10,000 records from the `Year 2009-2010` worksheet of `data/raw/online_retail_II.xlsx` were read locally, serialized in memory as `retail_sample.csv` and submitted with FastAPI TestClient. Full-report upload used its default Pandas engine; structured queries used DuckDB.

| Measure | Observed |
|---|---:|
| Raw records | 10,000 |
| Cleaned records | 9,703 |
| Removed records | 297 |
| Retention | 97.03% |

| Check | Pandas report | DuckDB query | Result |
|---|---:|---:|---|
| Total revenue | 200,614.62 | 200,614.620000000055 | PASS |
| Distinct total orders | 365 | 365 | PASS |
| Total units sold | 111,088 | 111,088.0 | PASS |
| Row count vs query metadata | — | 9,703 | PASS |

All requests returned HTTP 200. The revenue check used `math.isclose(actual, expected, rel_tol=1e-9, abs_tol=0.01)`; order and unit values were compared for numerical equality. The row-count result was verified against its own query metadata. The small floating-point difference in revenue is within the stated tolerance.

### Reproduce the real-data check

Run the following Python code from the repository root with the development dependencies and the local dataset available. It uses an in-memory CSV sample; it does not require a running Uvicorn server.

```python
import json
import math
from pathlib import Path

import pandas as pd
from fastapi.testclient import TestClient

from backend.api.main import app

df = pd.read_excel(
    Path("data/raw/online_retail_II.xlsx"),
    sheet_name="Year 2009-2010",
    nrows=10_000,
)
content = df.to_csv(index=False).encode("utf-8")

def upload():
    return {"file": ("retail_sample.csv", content, "text/csv")}

with TestClient(app) as client:
    report_response = client.post("/analysis/upload", files=upload())
    assert report_response.status_code == 200, report_response.text
    metrics = report_response.json()["sales_metrics"]

    for metric in ("total_revenue", "total_orders", "total_units_sold"):
        response = client.post(
            "/analysis/query",
            files=upload(),
            data={"plan": json.dumps({"metric": metric})},
        )
        assert response.status_code == 200, response.text
        actual = response.json()["rows"][0][metric]
        expected = metrics[metric]
        if metric == "total_revenue":
            assert math.isclose(actual, expected, rel_tol=1e-9, abs_tol=0.01)
        else:
            assert actual == expected
        print(f"{metric}: Pandas={expected}, DuckDB={actual} -> PASS")

    response = client.post(
        "/analysis/query",
        files=upload(),
        data={"plan": json.dumps({"metric": "row_count"})},
    )
    assert response.status_code == 200, response.text
    result = response.json()
    assert result["rows"][0]["row_count"] == result["metadata"]["cleaned_rows"]
    print("Metadata:", result["metadata"])
    print("Row count: PASS")

print("ALL REAL DATA CHECKS PASSED")
```

This validation is limited to three aggregate cross-engine/API comparisons and one internal row-count consistency check on a real-data sample. It does not measure full-workbook multipart upload performance, concurrency or every grouping and filter combination. The separate [analytics benchmark](analytics_benchmark.md) covers full-report engine parity on six dataset sizes including the full first worksheet.

## Completion status and next phase

Phase 5 is complete for the current local retail analytics and structured query scope, as verified by focused and full backend tests, manual Swagger requests and the real-data API sample. Future visualization and AI phases can build on these typed interfaces. The application does not yet interpret free-form natural-language questions or provide a deployed production service.

Verified code milestones:
- `69195e6` — structured query plan, builder and execution
- `90c4dee` — integration with retail data processing
- `11c1859` — validated query API and request protection

Return to the [project README](../README.md).
