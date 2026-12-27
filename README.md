# InsightAI — Intelligent Data Analysis Platform

![Python](https://img.shields.io/badge/Python-3.12.1-3776AB?logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-3.1.0-150458?logo=pandas&logoColor=white)
![DuckDB](https://img.shields.io/badge/DuckDB-2.0.1-FFF000?logo=duckdb&logoColor=black)
![FastAPI](https://img.shields.io/badge/FastAPI-REST%20API-009688?logo=fastapi)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-Interactive%20Charts-3F4F75?logo=plotly&logoColor=white)

![2,050 tests passed | 100% coverage | 27 analytical output fields | 5 interface languages | In Development](docs/assets/project-status.svg)

## Project Overview

InsightAI is an intelligent data analysis platform that turns retail transaction datasets into structured, interpretable business insights. It combines automated data quality checks and cleaning, sales and customer analytics, interchangeable Pandas and DuckDB engines, a typed REST API, and an interactive multilingual dashboard.

Users can analyze CSV or Excel files, inspect sales and data quality results, and build analytical queries by selecting metrics, grouping dimensions, filters, sorting and result limits without writing SQL. The CLI and API also produce structured reports for programmatic use.

The current implementation focuses on a validated retail schema and local execution. Natural-language querying, LLM-assisted explanations and production deployment are planned extensions, not currently available features.

**Quick navigation:** [Installation and Usage](#installation-and-usage) · [Dashboard](#interactive-dashboard) · [Architecture](#system-architecture) · [REST API](#rest-api) · [Testing](#testing-and-quality-assurance) · [Dataset](#dataset) · [License](#license)

## Project Highlights

- Automated retail validation, transaction classification, data quality assessment and configurable cleaning.
- 27 structured analytical output fields, including sales, product, customer and time-series metrics.
- Selectable Pandas and DuckDB report engines; report parity passed at six tested sizes from 1,000 to 525,461 raw records.
- Validated structured queries with four metrics, two grouping dimensions, exact-match filters, sorting, bounded results and internally generated parameterized DuckDB SQL.
- Interactive Streamlit dashboard with Plotly visualizations, data quality summaries, query forms, localized values and safe API error messages in five languages.
- FastAPI endpoints, Pydantic schemas, standardized JSON error responses, protected multipart upload routes and interactive OpenAPI documentation.
- Full first-worksheet validation: 525,461 transactions, 504,730 cleaned records and 96.05% retention.
- Recorded analytics execution improvement from 9.80 s to 0.91 s; profiling showed an 82.49% reduction in cumulative analytics execution time (workload-specific measurements).
- Verified full regression: 2,050 passing automated tests with 100% measured statement and branch coverage across the backend and frontend. See [Testing and Quality Assurance](#testing-and-quality-assurance).

## Current Project Status

| Component | Status |
|---|---|
| Data loading, validation, schema mapping and cleaning | Implemented |
| Sales, product, customer and time-series analytics | Implemented |
| Central Analysis Service, CLI and JSON reporting | Implemented |
| Pandas and DuckDB analytics engines | Implemented; real-data parity evaluated |
| Local REST API and structured query engine | Implemented and validated for the current retail scope |
| Interactive Streamlit dashboard and dynamic query builder | Implemented; ongoing UI refinement |
| Multilingual interface, localized formatting and API error messages | Implemented for application-controlled UI; language-switching regression tests passed |
| Natural-language queries and AI explanations | Planned |
| Production deployment, security and scalability validation | Planned |

The project is not advertised as a finished production service. Automated test evidence, real-data validation and local benchmark results are documented with their scope and limitations.

---

## Installation and Usage

The following commands are intended for local development and professional evaluation under the repository's [license terms](LICENSE).

### 1. Clone and Create an Environment

```bash
git clone https://github.com/dygozturk/InsightAI.git
cd InsightAI
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source .venv/bin/activate
```

Install the backend and frontend dependencies:

```bash
python -m pip install -r requirements.txt
python -m pip install -r requirements-frontend.txt
```

For local testing and coverage:

```bash
python -m pip install -r requirements-dev.txt
```

### 2. Prepare a Dataset

Download the [Online Retail II dataset](https://archive.ics.uci.edu/dataset/502/online+retail+ii) and place it at:

```text
data/raw/online_retail_II.xlsx
```

The dashboard and API can also accept compatible CSV or XLSX datasets through their upload interfaces. A three-row example is provided in [REST API](#rest-api).

### 3. Run the API and Interactive Dashboard

Start the API in one terminal, from the repository root with the virtual environment activated:

```bash
python -m uvicorn backend.api.main:app --host 127.0.0.1 --port 8000
```

In a second terminal, activate the same environment and run:

```bash
python -m streamlit run frontend/app.py --server.address 127.0.0.1
```

- Dashboard: http://127.0.0.1:8501
- API health: http://127.0.0.1:8000/health
- Interactive API documentation: http://127.0.0.1:8000/docs

These are local development services, not production deployment instructions.

### 4. Run the CLI Analysis Pipeline

Sample mode (default) or full first-worksheet mode:

```bash
python -m backend.data_exploration
python -m backend.data_exploration --full
```

Select an analytics engine explicitly:

```bash
python -m backend.data_exploration --sample-size 1000 --engine pandas
python -m backend.data_exploration --sample-size 1000 --engine duckdb
```

The program loads, validates, classifies and cleans records, computes analytical metrics, writes a JSON report and prints execution timings.

### 5. Run Automated Tests

Full test suite:

```bash
python -m pytest tests/ tests_frontend/ -q
```

Backend and frontend separately:

```bash
python -m pytest tests/ -q
python -m pytest tests_frontend/ -q
```

Coverage:

```bash
python -m pytest tests/ tests_frontend/ -q --cov=backend --cov=frontend --cov-branch --cov-report=term-missing
python -m coverage html
```

See [Testing and Quality Assurance](#testing-and-quality-assurance) for measured results and scope.

---

## Interactive Dashboard

The Streamlit application provides a visual interface for the local analytical API. Upload a CSV or XLSX file in the sidebar, check API availability, select the analytics engine and run a report.

| Tab | Main capabilities |
|---|---|
| Sales Analytics | Revenue, order, units-sold and average-order-value KPI cards; monthly and daily revenue; monthly orders; product and customer rankings |
| Data Quality | Pre-cleaning quality indicators, cleaning summary, retained/removed rows, remaining quality checks and dataset metadata |
| Query Builder | Four metrics, optional grouping by country or stock code, exact-match filters, sorting, 1–1,000 returned-row limit and localized results |

The query builder submits a structured plan to `/analysis/query`. It uses DuckDB independently of the report engine and does not accept arbitrary SQL. Query results are cleared when the source dataset changes; a report-engine change does not require clearing the structured query results.

The interface supports English, Türkçe, Deutsch, Italiano and Français through `frontend/i18n.py` and JSON catalogs in `frontend/locales/`. Each language contains 115 translation keys, including 22 API error-message keys. Internal API field names, stock codes, customer identifiers, country values and original product descriptions retain their original meaning. Number separators, date presentation and percentages are localized at the display layer.

`frontend/error_messages.py` maps known API error codes and recognized code/detail pairs to localized user-facing messages. Unrecognized details fall back to a general message for the error code; unknown codes use a generic API error message. The backend's error response contract is unchanged. Connection, report and query errors are rendered in the selected language, and existing results and errors survive language changes without repeating API requests. Application-controlled text is localized; framework-provided controls may still display their own default labels.

Run the API and dashboard in two terminals as described in [Installation and Usage](#installation-and-usage).

---

## Key Features

### 1. Data Loading and Validation

- CSV and Excel file loading
- Configurable worksheet selection
- Configurable row limits
- File existence validation
- File extension validation
- File size validation
- Empty dataset detection
- Invalid and corrupted file handling
- Required-column validation
- Retail dataset schema validation
- Automatic mapping of supported English and Turkish column aliases
- Detection of conflicting column mappings
- Preservation of leading zeros in identifier fields
- Data type normalization
- Sample and full-worksheet execution modes

### 2. Data Quality Assessment

- Missing value detection
- Duplicate record detection
- Invalid quantity detection
- Invalid price detection
- Transaction classification
- Data quality summary generation
- Structured quality reporting

Transactions are classified into three categories:

- **Sale:** Valid sales transactions.
- **Cancellation:** Cancelled transactions.
- **Review:** Transactions requiring further investigation.

### 3. Automated Data Cleaning

- Duplicate record removal
- Configurable missing customer handling
- Transaction-based filtering
- Cleaning pipeline execution
- Data retention analysis
- Before-and-after data quality comparison
- Cleaning summary generation

### 4. Sales and Product Analytics

- Total revenue
- Total orders
- Total units sold
- Average order value
- Average items per order
- Top-selling products
- Top revenue products
- Product description normalization
- Non-product transaction filtering for product rankings
- Shared product aggregation

### 5. Customer Analytics

- Unique customer count
- Average orders per customer
- Repeat customer count and rate
- Single-purchase customer count and rate
- Average revenue per customer
- Average units per customer
- Top revenue customers
- Customer revenue concentration
- Customer data coverage
- Customer revenue coverage
- Shared customer aggregation

### 6. Time-Series Analytics

- Daily revenue
- Daily order count
- Monthly revenue
- Monthly order count
- Monthly average order value
- Monthly units sold
- Month-over-month revenue growth
- Missing calendar-month detection
- Monthly coverage assessment
- Partial boundary-month detection
- Growth reliability classification
- Growth comparability assessment

### 7. Automated Reporting

- Structured JSON reports
- Report metadata
- Data quality summaries
- Data cleaning summaries
- Sales and customer metrics
- Product rankings
- Time-series analytics
- Human-readable console output
- JSON-compatible analytical results

### 8. Performance Optimization

- Shared sales metric calculations
- Shared product rankings
- Shared customer aggregations
- Shared daily aggregations
- Shared monthly aggregations
- Reuse of previously calculated values
- Reduction of redundant function calls
- Function-level performance profiling
- Before-and-after performance comparison

### 9. REST API and Request Protection

- FastAPI application with separate system and analysis routers
- Health endpoint for local service verification
- Multipart CSV and XLSX file uploads
- Separate Analysis Service and Query Service workflows that reuse the retail data pipeline
- Typed Pydantic response schemas and generated OpenAPI documentation
- Consistent JSON error responses and documented HTTP status codes
- Temporary upload file cleanup, including tested failure paths
- Endpoint-scoped ASGI middleware that checks declared and actual request sizes for both analytical POST endpoints
- Bounded in-memory spooling with temporary-file rollover for larger request bodies
- Replayed request-body chunks preserve data integrity for downstream processing
- Automated API, schema, error-handling, and request-limit regression tests

### 10. Validated Structured Query Engine

- Strict, immutable Pydantic query plans with allowlisted metrics and dimensions
- Four metrics: row count, total revenue, distinct orders and total units sold
- Optional grouping by country or stock code, exact-match filters, sorting and a bounded result limit
- SQL generated internally from fixed expressions and bound filter/limit parameters; no raw SQL input field
- In-memory DuckDB execution with external access disabled
- Required-column validation and input DataFrame preservation
- Dedicated Query Service that reuses retail validation, transaction classification and cleaning without generating the full analytical report
- Typed query responses with metadata, plan, columns and rows
- Multipart query endpoint with validated JSON plan, request protection and temporary-file cleanup
- Automated tests, manual Swagger verification and real-data API parity checks

See [Structured Query Engine](docs/query_engine.md) for the query contract, architecture, examples, validation results and scope.

### 11. Interactive Dashboard and Multilingual Interface

- Streamlit frontend connected to the local FastAPI service
- Dataset upload, health check and selectable report engine
- Sales KPI cards, monthly and daily revenue, monthly orders, product and customer ranking charts
- Data quality and cleaning KPI cards, row-retention chart and dataset metadata
- Dynamic query form with localized metric, grouping, filter, sort and limit controls
- Result tables, returned-row counts, query plans and metadata
- Five interface languages: English, Turkish, German, Italian and French
- Central JSON translation catalogs, with English fallback and stable internal identifiers
- Localized KPI values, percentages, chart labels, hover labels, date presentation and query tables
- Centralized localized API error messages with code-specific and generic fallbacks that avoid displaying unrecognized technical error details
- Independent analysis and query session state; changing the report engine does not change the structured query engine
- Language switching preserves current reports, query results and error state without additional API calls
- Translation catalog consistency, fallback behavior and language-switching regression tests

Translation applies to application-controlled display text, not the original dataset values or the API schema.

### 12. Software Quality

- Modular and reusable functions
- Type hints and function documentation
- Required-column validation
- Exception handling
- Input data integrity checks
- Automated unit and integration testing
- Parameterized testing
- Edge case testing
- Regression testing
- JSON serialization validation
- Cross-metric consistency checks
- Statement and branch coverage measurement
- HTML coverage reporting
- Frontend component, chart, formatter, query-builder, API-client, localization, error-message and Streamlit AppTest coverage

---

## System Architecture

The current system follows a modular data processing architecture.

```mermaid
flowchart TD
    FUI[Streamlit Dashboard] --> U[HTTP multipart upload]
    A[CSV or Excel Dataset] --> B[Alias-aware Data Loader]
    U --> R[ASGI Request Size Middleware]
    R --> V[FastAPI Analysis Router]
    V --> B
    B --> C[Central Analysis Service]
    D[DataFrame Input] --> C
    C --> M[Retail Schema Mapping]
    M --> E[Dataset Validation]
    E --> F[Transaction Classification]
    F --> G[Data Quality Assessment]
    G --> H[Data Cleaning Pipeline]
    H --> I["Selectable Analytics Engine: Pandas or DuckDB"]
    I --> J[Structured Report and AnalysisResult]
    J --> K[JSON-Compatible Service Output]
    J --> L[CLI Console and JSON Report File]
    K --> P[Pydantic Response Validation]
    P --> Q[HTTP JSON Response]
    Q --> W[Localized Dashboard KPIs and Charts]
    R -. Rejected request .-> X[Standardized JSON Error]
    V -. Validation or analysis failure .-> X
    X --> Y[Frontend Error Localization]
    Y --> Z[Localized User-Facing Error]
```

The modular design separates data loading, validation, preprocessing, analytical calculations, and reporting responsibilities.

This structure supports maintainability, testability, performance optimization, the current REST API and DuckDB analytics integration, the separate structured query workflow, the Streamlit dashboard, and future AI components.

### Structured Query Architecture

```mermaid
flowchart TD
    A[CSV or XLSX + JSON Query Plan] --> B[ASGI Request Size Middleware]
    B --> C[FastAPI Query Endpoint]
    C --> D[Validate QueryPlan]
    C --> E[Temporary Dataset File]
    D --> F[Query Service]
    E --> F
    F --> G[Load, Validate, Classify and Clean Retail Data]
    D --> H[Allowlisted Query Builder]
    H --> I[SQL + Bound Parameters + Required Columns]
    G --> J[In-memory DuckDB Executor]
    I --> J
    J --> K[Query Result Serialization]
    K --> L[QueryResponse Validation]
    L --> M[HTTP JSON Response]
```

The query path is separate from complete report generation. The executor runs generated SELECT statements over the registered cleaned DataFrame; the user specifies analytical intent through a strict plan rather than sending SQL text.

### Optimized Analytics Architecture

The central `generate_sales_summary()` function selects the analytics engine and coordinates reusable analytical components. The diagram below represents the shared analytical calculation flow.

```mermaid
flowchart TD
    A[Cleaned Dataset] --> B[generate_sales_summary]

    B --> C[calculate_sales_metrics]
    B --> D[calculate_product_rankings]
    B --> E[calculate_customer_metrics]
    B --> F[calculate_daily_metrics]
    B --> G[calculate_time_series_coverage]
    B --> H[calculate_monthly_metrics]

    C --> I[Structured Sales Summary]
    D --> I
    E --> I
    F --> I
    G --> I
    H --> I

    C -. Shared total revenue .-> E
    G -. Shared partial months .-> H

    I --> J[JSON-Compatible Output]
```

The optimized architecture reduces repeated DataFrame operations and redundant analytical calculations while preserving the existing analytical output structure.

---

## Central Analysis Service

`backend/analysis_service.py` coordinates validation, classification, quality assessment, cleaning, analytics, and report construction. Both the CLI and the REST API reuse the centralized workflow rather than independently repeating analytical operations.

| Interface | Purpose |
|---|---|
| `analyze_dataframe()` | Analyze a DataFrame and return a JSON-compatible report dictionary |
| `analyze_file()` | Load and analyze a CSV or Excel file |
| `analyze_dataframe_detailed()` | Return detailed intermediate results and timing information |
| `AnalysisResult` | Internal dataclass containing DataFrames, report and execution durations |

The service does not print console output or create physical report files. The CLI remains responsible for console presentation and report persistence, while the API returns structured JSON. Transaction classification is reused by the cleaning pipeline.

### Programmatic Usage

```python
from backend.analysis_service import analyze_file

report = analyze_file(
    "data/raw/online_retail_II.xlsx",
    sheet_name="Year 2009-2010",
    nrows=1000,
)
print(report["sales_metrics"]["total_revenue"])
```

```python
from backend.analysis_service import analyze_dataframe, analyze_dataframe_detailed

# df contains canonical retail columns or supported aliases.
report = analyze_dataframe(df)
details = analyze_dataframe_detailed(df)
print(details.report["sales_metrics"]["total_orders"])
```

### Detailed Analysis Result

The internal `AnalysisResult` dataclass contains ten fields:

| Field | Purpose |
|---|---|
| `validated_df` | Validated dataset |
| `classified_df` | Classified transactions |
| `cleaned_df` | Cleaned sales records |
| `report` | Structured report dictionary |
| `validation_duration` | Validation duration |
| `classification_duration` | Classification duration |
| `quality_duration` | Quality assessment duration |
| `cleaning_duration` | Cleaning duration |
| `analytics_duration` | Analytics duration |
| `total_duration` | Total service duration |

Durations are measured in seconds. The detailed result is an internal Python object, not a JSON API response; its report dictionary is JSON-compatible.

### Integration Validation

| Check | Sample (1,000 rows) | Full first worksheet (525,461 rows) |
|---|---|---|
| Top-level report schema parity | Passed | Passed |
| Quality metrics parity | Passed | Passed |
| Cleaning metrics parity | Passed | Passed |
| Sales metrics parity | Passed | Passed |
| Sales output fields | 27 | 27 |
| Strict JSON serialization | Passed | Passed |

Parity compares the three metric sections and top-level keys against pre-service reports, not changing metadata values.

### Recorded CLI Performance After Service Integration

| Stage | Sample | Full first worksheet |
|---|---:|---:|
| Data loading | 0.45 s | — |
| Validation | 0.04 s | — |
| Classification | 0.01 s | — |
| Data quality | 0.01 s | — |
| Cleaning | 0.02 s | — |
| Analytics | 0.17 s | — |
| Analysis service | 0.24 s | 6.75 s |
| Total execution | 1.39 s | 41.29 s |

These are individual local observations, not controlled benchmarks. Service time includes its internal stages; these durations must not be added again to total execution. Historical analytics optimization measurements below remain separate.

---

## REST API

InsightAI exposes local HTTP interfaces through `backend.api.main:app`. Full analytical reports use the Analysis Service; structured analytical requests use the Query Service. Both keep HTTP handling separate from the retail data pipeline and calculations.

### Run the API

From the repository root with the virtual environment activated and dependencies installed:

```bash
python -m uvicorn backend.api.main:app --reload
```

The development server is available locally at `http://127.0.0.1:8000`. The reload flag is for development, not production deployment.

| HTTP method | Route | Purpose |
|---|---|---|
| GET | `/health` | Check service availability |
| POST | `/analysis/upload` | Upload a CSV or XLSX dataset and return an analytical JSON report; optional engine query parameter (`pandas` or `duckdb`) |
| POST | `/analysis/query` | Upload a CSV or XLSX file and run a validated JSON query plan using DuckDB |
| GET | `/docs` | Interactive Swagger UI |
| GET | `/openapi.json` | Machine-readable API specification |

### Health Check

```powershell
curl.exe http://127.0.0.1:8000/health
```

Verified response (HTTP 200):

```json
{
  "status": "healthy",
  "service": "InsightAI API"
}
```

### Upload and Analyze a Dataset

Open `http://127.0.0.1:8000/docs` in a browser, expand **POST /analysis/upload**, select **Try it out**, choose `pandas` (default) or `duckdb` from the optional engine query parameter, choose a CSV or XLSX file, and select **Execute**. Unsupported engine values are rejected with HTTP 422.

For a reproducible small example, save the following UTF-8 content as `sample.csv` in the repository root:

```csv
Invoice,StockCode,Description,Quantity,InvoiceDate,Price,Customer ID,Country
001,85048,Kalem,2,2009-12-01,3.50,101,United Kingdom
001,22041,Defter,1,2009-12-01,5.00,101,United Kingdom
002,85048,Kalem,4,2009-12-02,3.50,102,France
```

Windows PowerShell:

```powershell
curl.exe -X POST "http://127.0.0.1:8000/analysis/upload" -F "file=@sample.csv;type=text/csv"
```

Linux or macOS:

```bash
curl -X POST "http://127.0.0.1:8000/analysis/upload" -F "file=@sample.csv;type=text/csv"
```

The request uses `multipart/form-data` and the required binary field is named `file`. The result includes these four top-level report sections:

| Section | Contents |
|---|---|
| `metadata` | Source, generation timestamp, report type, sample size |
| `quality_metrics` | Dataset dimensions, missing values, duplicates, invalid quantities and prices |
| `cleaning_metrics` | Raw and cleaned row counts, removed rows and retention rate |
| `sales_metrics` | Sales, customer, product and time-series analytics, including reliability indicators |

The three-row sample was successfully analyzed through Swagger UI. Both engine selections were manually verified with HTTP 200 using an equivalent three-row CSV. Selected values from the verified response are:

| Metric | Result |
|---|---:|
| Raw rows | 3 |
| Cleaned rows | 3 |
| Total revenue | 26 |
| Total orders | 2 |
| Total units sold | 7 |
| Total customers | 2 |
| Average order value | 13 |
| Retention rate | 100% |

The full response contains additional metrics. The example demonstrates analytical correctness for a small known dataset; it is not a scalability benchmark.

### Run a Structured Analytical Query

Open `http://127.0.0.1:8000/docs`, expand **POST /analysis/query**, choose **Try it out**, upload a CSV or XLSX file and enter a JSON object in the required `plan` form field.

The request contains `file` and `plan` as multipart form fields. The plan is JSON text, not an SQL statement or a standalone JSON request body. Example:

```json
{
  "metric": "total_revenue",
  "group_by": "country",
  "sort_direction": "desc",
  "limit": 5
}
```

| Plan field | Allowed values / constraints |
|---|---|
| `metric` | Required: `row_count`, `total_revenue`, `total_orders`, `total_units_sold` |
| `group_by` | `country`, `stock_code` or null (default) |
| `filters.country` | Optional exact-match country string |
| `filters.stock_code` | Optional exact-match stock-code string |
| `sort_direction` | `asc` or `desc` (default) |
| `limit` | Integer 1–1,000; default 100 |

Filter strings are stripped and constrained to 1–200 characters when supplied. Unknown fields, unsupported values and invalid types are rejected. The API plan text is limited to 8,192 characters.

With the three-row `sample.csv` above, the grouped revenue query produces France = 14 and United Kingdom = 12, in descending order. A separate three-row Swagger fixture using Turkey instead of United Kingdom was manually verified with France = 14 and Turkey = 12 (HTTP 200); an exact Turkey filter returned 12. The four top-level response fields are:

| Field | Purpose |
|---|---|
| `metadata` | Original source filename, raw/cleaned dataset rows, returned result rows |
| `query_plan` | Validated plan including defaults |
| `columns` | Ordered output column names |
| `rows` | JSON-compatible analytical result records |

An invalid plan with an unsupported metric was manually verified with HTTP 422:

```json
{
  "code": "unprocessable_entity",
  "detail": "Invalid query plan."
}
```

The query endpoint always uses the structured DuckDB path; the engine selector on the full-report upload endpoint continues to support Pandas (default) and DuckDB. See [Structured Query Engine](docs/query_engine.md) for additional examples and real-data validation.

### Response Validation and Error Handling

Pydantic schemas document and validate the API response structure. Shared error handling provides JSON with a machine-readable `code` and a human-readable `detail`.

| HTTP status | Meaning for this API |
|---|---|
| 200 | Successful health check, report analysis or structured query |
| 400 | Invalid filename, empty upload, or invalid request length declaration |
| 404 | Unknown endpoint |
| 405 | HTTP method not allowed |
| 413 | Upload or request exceeds its configured size limit |
| 415 | Unsupported file format |
| 422 | Invalid request, query plan or dataset |
| 500 | Internal server error |

Uploading an unsupported `.txt` file was verified to return the following response (HTTP 415):

```json
{
  "code": "unsupported_media_type",
  "detail": "Unsupported file format."
}
```

The HTTP status and error schema are exposed in OpenAPI for the documented report-upload and query error cases. Unexpected server errors are handled separately from invalid client input.

### ASGI Request-Size Protection

`backend/api/middleware.py` implements `RequestSizeMiddleware`, registered using `app.add_middleware(RequestSizeMiddleware)`. It applies to HTTP POST requests targeting `/analysis/upload` or `/analysis/query`.

- The request limit is derived from `MAX_FILE_SIZE_BYTES` plus 1 MiB of multipart overhead. This is a total request-body limit, distinct from the file-level validation limit.
- An invalid or negative Content-Length is rejected with HTTP 400; a declared size over the request limit is rejected with HTTP 413.
- The actual incoming body is counted as it arrives, including requests with no Content-Length or an understated length.
- A `SpooledTemporaryFile` keeps smaller bodies in memory and rolls larger bodies to temporary storage; it is closed when the request processing scope exits.
- Accepted request bodies are replayed in chunks to the downstream application. A client disconnect during buffering stops processing.
- Other routes and HTTP methods bypass this endpoint-specific guard.

The implementation is designed to reduce exposure to oversized upload requests. It is not a replacement for authentication, rate limiting, reverse-proxy limits, server timeouts, or capacity testing. Overall memory and temporary-storage usage also depend on concurrent requests.

---

## Retail Schema Mapping

`backend/schema_mapping.py` maps supported alternative column names to the canonical retail schema. Mapping is case-insensitive and normalizes whitespace. Unknown columns are preserved, and ambiguous mappings to the same canonical column are rejected rather than silently overwritten.

| Canonical column | Example supported aliases |
|---|---|
| Invoice | InvoiceNo, Order ID, Fatura No, Sipariş No |
| StockCode | Product Code, SKU, Ürün Kodu |
| Description | Product Name, Ürün Adı, Açıklama |
| Quantity | Qty, Units, Adet, Miktar |
| InvoiceDate | Order Date, Fatura Tarihi, Sipariş Tarihi |
| Price | Unit Price, Birim Fiyat |
| Customer ID | CustomerID, Customer Code, Müşteri No |
| Country | Country Name, Ülke |

The loader resolves identifier data types against actual input headers before reading records, helping preserve leading zeros in invoice, product and customer identifiers. Explicit dtype overrides are supported. Schema mapping is integrated with dataset validation, the Analysis Service and CLI workflows.

For example, a dataset using `Order ID`, `SKU` and `Unit Price` can be mapped to `Invoice`, `StockCode` and `Price`, respectively. The remaining required retail fields must also be present.

Mapping does not infer arbitrary business schemas or convert currencies, units or business meanings. The retail validation rules still apply. Leading zeros already lost in source data cannot be reconstructed.

### Post-mapping Regression Validation

| Check | Sample | Full first worksheet |
|---|---|---|
| Report schema parity | Passed | Passed |
| Quality metrics parity | Passed | Passed |
| Cleaning metrics parity | Passed | Passed |
| Sales metrics parity | Passed | Passed |
| Strict JSON serialization | Passed | Passed |
| Sales output fields | 27 | 27 |
| Recorded total execution | 0.66 s | 36.17 s |

The full run retained 504,730 of 525,461 records. These checks compare reports against the pre-service baseline. Execution times are individual local observations, not controlled benchmarks.

---

## Technology Stack

### Current Technologies

| Technology | Purpose |
|---|---|
| Python 3.12.1 | Core programming language |
| Pandas 3.1.0 | Data manipulation and default analytics engine |
| DuckDB 2.0.1 | Alternative SQL-based retail analytics engine and structured query executor |
| NumPy | Numerical operations and transaction classification |
| OpenPyXL | Excel file processing |
| FastAPI | REST endpoints, routing and OpenAPI generation |
| Starlette / ASGI | Request middleware and HTTP handling |
| Uvicorn | Local ASGI development server |
| Pydantic | Strict query-plan models, typed API query/report responses and error schemas |
| Streamlit | Interactive dashboard, session state and query form |
| Plotly | Interactive analytical visualizations |
| Requests | Frontend HTTP API client |
| Pandas Styler | Localized query-result display |
| JSON translation catalogs | UI internationalization and display localization |
| python-multipart | Multipart file upload parsing |
| httpx2 / TestClient | HTTP API integration testing |
| Pytest 9.2.0 | Automated software testing |
| pytest-cov 7.1.0 | Pytest coverage integration |
| coverage.py 7.18.0 | Statement and branch coverage measurement and HTML reporting |
| Dataclasses | Internal detailed analysis result model |
| JSON | Structured analytical reporting |
| cProfile | Python performance profiling |
| pstats | Profiling result analysis |
| Git | Version control |
| GitHub | Source code management |
| VS Code | Development environment |

### Planned Technologies

| Technology | Planned Purpose |
|---|---|
| Large Language Models | Natural-language analytical explanations |
| Docker and GitHub Actions | Containerization and continuous integration |

---

## Project Structure

```text
InsightAI/
│
├── backend/
│   ├── api/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── schemas.py
│   │   ├── errors.py
│   │   ├── middleware.py
│   │   └── routers/
│   │       ├── __init__.py
│   │       ├── system.py
│   │       └── analysis.py
│   ├── data_loader.py
│   ├── schema_mapping.py
│   ├── data_validation.py
│   ├── data_exploration.py
│   ├── data_quality.py
│   ├── data_cleaning.py
│   ├── data_pipeline.py
│   ├── analysis_service.py
│   ├── analytics.py
│   ├── analytics_engine.py
│   ├── sql_engine.py
│   ├── query_plan.py
│   ├── query_builder.py
│   ├── query_service.py
│   ├── analytics_benchmark.py
│   └── report_generator.py
│
├── frontend/
│   ├── __init__.py
│   ├── app.py
│   ├── api_client.py
│   ├── charts.py
│   ├── components.py
│   ├── error_messages.py
│   ├── formatters.py
│   ├── i18n.py
│   ├── query_builder.py
│   └── locales/
│       ├── en.json
│       ├── tr.json
│       ├── de.json
│       ├── it.json
│       └── fr.json
│
├── data/
│   └── raw/
│       └── online_retail_II.xlsx
│
├── reports/
│   ├── data_quality_report.json
│   ├── data_quality_report_full.json
│   ├── insightai_profile_before.prof
│   └── insightai_profile_after.prof
│
├── tests/
│   ├── test_data_quality.py
│   ├── test_analytics.py
│   ├── test_analytics_engine.py
│   ├── test_sql_engine.py
│   ├── test_query_plan.py
│   ├── test_query_builder.py
│   ├── test_query_executor.py
│   ├── test_query_service.py
│   ├── test_analytics_benchmark.py
│   ├── test_analysis_service.py
│   ├── test_data_exploration.py
│   ├── test_schema_mapping.py
│   ├── test_data_loader.py
│   ├── test_data_validation.py
│   ├── test_data_cleaning.py
│   ├── test_data_pipeline.py
│   ├── test_report_generator.py
│   ├── test_api.py
│   ├── test_api_schemas.py
│   ├── test_api_upload.py
│   ├── test_api_query.py
│   ├── test_api_query_schemas.py
│   ├── test_api_analysis_schemas.py
│   ├── test_api_errors.py
│   └── test_api_request_limits.py
│
├── tests_frontend/
│   ├── test_frontend_api_client.py
│   ├── test_frontend_app.py
│   ├── test_frontend_charts.py
│   ├── test_frontend_components.py
│   ├── test_frontend_error_messages.py
│   ├── test_frontend_formatters.py
│   ├── test_frontend_i18n.py
│   └── test_frontend_query_builder.py
│
├── htmlcov/  # Generated locally
├── .coverage  # Generated locally
├── docs/
│   ├── analytics_benchmark.md
│   ├── query_engine.md
│   ├── third_party_licenses.md
│   └── assets/
│       └── project-status.svg
├── requirements.txt
├── requirements-dev.txt
├── requirements-frontend.txt
├── .gitignore
├── LICENSE
└── README.md
```

The raw dataset, generated reports, profiling files, `.coverage` and `htmlcov/` are local runtime resources and are ignored by Git. The structure above highlights the main project components.

### Backend Modules

| Module | Responsibility |
|---|---|
| `data_loader.py` | CSV and Excel loading, alias-aware identifier types, file validation and input checks |
| `schema_mapping.py` | Canonical retail column mapping and conflict detection |
| `data_validation.py` | Dataset schema and data type validation |
| `data_exploration.py` | CLI orchestration, console reporting and report persistence |
| `analysis_service.py` | Central analysis workflow and detailed execution results |
| `data_quality.py` | Data quality assessment and transaction classification |
| `data_cleaning.py` | Reusable data cleaning operations |
| `data_pipeline.py` | Cleaning pipeline orchestration and summaries |
| `analytics.py` | Sales, customer, product, and time-series analytics; selectable summary engine |
| `analytics_engine.py` | Analytics engine interface and selection |
| `sql_engine.py` | Built-in DuckDB queries and internally compiled structured-query execution |
| `query_plan.py` | Strict metric, dimension, filter, sorting and result-limit validation |
| `query_builder.py` | Allowlisted SELECT compilation, bound parameters and required columns |
| `query_service.py` | Retail query preprocessing, execution and JSON-compatible result construction |
| `analytics_benchmark.py` | Repeated engine timing and report parity checks |
| `report_generator.py` | Structured JSON report generation |
| `api/main.py` | FastAPI application, router and middleware registration, error-handler setup |
| `api/schemas.py` | Typed report/query response and error models |
| `api/errors.py` | Centralized API error handling |
| `api/middleware.py` | Endpoint-specific request-size checks and body replay |
| `api/routers/system.py` | Health check endpoint |
| `api/routers/analysis.py` | Shared temporary uploads, report/query orchestration and HTTP response handling |

### Frontend Modules

| Module | Responsibility |
|---|---|
| `app.py` | Dashboard orchestration, language and session state, report and query submission |
| `api_client.py` | HTTP communication with the local API |
| `components.py` | Reusable KPI cards, visualizations and data quality panels |
| `charts.py` | Plotly figure construction and localized chart presentation |
| `query_builder.py` | Structured query form, response validation and localized result presentation |
| `formatters.py` | Numeric, percentage and date display formatting |
| `i18n.py` and `locales/` | Translation lookup, language normalization, cached JSON catalogs and fallback |
| `error_messages.py` | Safe localized error selection from known API codes and recognized detail messages |

---

## Dataset

The project uses the Online Retail II dataset from the UCI Machine Learning Repository.

**Source:** [Online Retail II — UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/502/online+retail+ii)

**Citation:** Chen, D. (2012). Online Retail II [Dataset]. UCI Machine Learning Repository. [https://doi.org/10.24432/C5CG6D](https://doi.org/10.24432/C5CG6D).

**Dataset license:** [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). This dataset is separate from InsightAI's original code. Cleaning, aggregation and derived analytical reports are produced by the project; the source dataset remains governed by its own license.

The dataset contains historical retail transactions from a UK-based online retailer.

### Dataset Attributes

| Column | Description |
|---|---|
| Invoice | Transaction or invoice identifier |
| StockCode | Product identifier |
| Description | Product description |
| Quantity | Number of units |
| InvoiceDate | Transaction date and time |
| Price | Unit price |
| Customer ID | Customer identifier |
| Country | Customer country |

### Dataset Worksheets

The Excel file contains two worksheets:

- Year 2009-2010
- Year 2010-2011

### Execution Modes

| Mode | Input Records | Purpose |
|---|---:|---|
| Sample | 1,000 | Controlled development and rapid validation |
| Full | 525,461 | Full first-worksheet validation and performance assessment |

The current full execution mode processes all records from the `Year 2009-2010` worksheet.

The second worksheet is not combined with the first worksheet in the current workflow.

---

## Data Quality and Cleaning Results

### Sample Dataset — Initial Data Quality

| Metric | Result |
|---|---:|
| Total records | 1,000 |
| Original columns | 8 |
| Missing values | 7 |
| Duplicate records | 28 |
| Non-positive quantity records | 46 |
| Non-positive price records | 4 |

### Transaction Classification

| Transaction Type | Count |
|---|---:|
| Sale | 954 |
| Cancellation | 42 |
| Review | 4 |
| Total | 1,000 |

### Sample Cleaning Results

| Metric | Result |
|---|---:|
| Original records | 1,000 |
| Cleaned records | 926 |
| Removed records | 74 |
| Data retention rate | 92.60% |
| Remaining duplicate records | 0 |
| Remaining missing customer identifiers | 2 |

### Full First-Worksheet Cleaning Results

| Metric | Result |
|---|---:|
| Original records | 525,461 |
| Cleaned records | 504,730 |
| Removed records | 20,731 |
| Data retention rate | 96.05% |
| Remaining duplicate records | 0 |

Missing customer identifiers are retained under the current cleaning configuration.

Customer-specific analytics exclude unknown customer identifiers where applicable, while overall sales analytics preserve valid transactions associated with unknown customers.

---

## Analytics Engine

The analytics engine contains reusable functions for calculating business performance indicators from cleaned transactional data.

### Sales and Product Analytics

| Metric | Description |
|---|---|
| Total Revenue | Total sales revenue |
| Average Order Value | Average revenue per order |
| Total Orders | Number of unique orders |
| Total Units Sold | Total transaction quantity |
| Average Items per Order | Average quantity per order |
| Top Selling Products | Products ranked by quantity |
| Top Revenue Products | Products ranked by generated revenue |

Non-product transaction codes are excluded from product rankings without removing their valid contributions to overall sales metrics.

### Customer Analytics

| Metric | Description |
|---|---|
| Total Customers | Number of unique known customers |
| Average Orders per Customer | Average order frequency |
| Repeat Customers | Customers with multiple orders |
| Repeat Customer Rate | Percentage of repeat customers |
| Average Revenue per Customer | Revenue per known customer |
| Top Revenue Customers | Customers ranked by revenue |
| Top Customer Revenue Share | Revenue concentration among top customers |
| Average Units per Customer | Average units purchased per known customer |
| Single Purchase Customers | Customers classified as single-order customers |
| Single Purchase Customer Rate | Percentage of single-purchase customers |
| Customer Data Coverage | Percentage of records with known customer identifiers |
| Customer Revenue Coverage | Percentage of revenue associated with known customers |

### Time-Series Analytics

| Metric | Description |
|---|---|
| Daily Revenue | Revenue aggregated by day |
| Daily Orders | Unique orders aggregated by day |
| Monthly Revenue | Revenue aggregated by month |
| Monthly Orders | Unique orders aggregated by month |
| Monthly AOV | Average order value for each month |
| Monthly Units Sold | Quantity aggregated by month |
| Monthly Revenue Growth | Month-over-month revenue change and comparability |
| Time-Series Coverage | Calendar-month coverage and partial-period information |

**Total structured sales metrics: 27**

The structured summary includes scalar metrics, analytical tables, and nested coverage information.

### Dual Analytics Engine

InsightAI supports interchangeable Pandas and DuckDB analytics engines across its analysis service, REST API and CLI.

Pandas remains the default for backward compatibility, while DuckDB provides an alternative SQL-based analytics implementation. The same validated and cleaned DataFrame feeds the selected engine, and both return the existing report structure. This does not expose arbitrary user-provided SQL.

Python service usage:

```python
from backend.analysis_service import analyze_file

report = analyze_file("sample.csv", engine="duckdb")
```

### CLI Usage

```bash
python -m backend.data_exploration --sample-size 1000 --engine pandas
python -m backend.data_exploration --sample-size 1000 --engine duckdb
```

### API Usage

- `POST /analysis/upload?engine=pandas`
- `POST /analysis/upload?engine=duckdb`

### Performance Benchmark

Both engines were evaluated on six dataset sizes, including the complete first worksheet containing 525,461 raw records. The benchmark measures the analytics stage on cleaned data (excluding Excel loading, validation and cleaning).

| Raw rows | Cleaned rows | Pandas median (s) | DuckDB median (s) | Report parity |
|---:|---:|---:|---:|---|
| 1,000 | 926 | 0.052921 | 0.103172 | PASS |
| 10,000 | 9,703 | 0.057936 | 0.121808 | PASS |
| 50,000 | 48,005 | 0.147068 | 0.221756 | PASS |
| 100,000 | 95,856 | 0.265232 | 0.308578 | PASS |
| 250,000 | 239,459 | 0.540925 | 0.585597 | PASS |
| 525,461 | 504,730 | 1.017290 | 1.108292 | PASS |

All six report parity checks passed. Pandas had the lower observed median at each tested size; this is a local, workload-specific result, not a universal performance claim. The default remains Pandas.

See the [Analytics Engine Benchmark](docs/analytics_benchmark.md) for methodology, hardware specifications, minimum and maximum timings, and detailed results.

### Real-Data Structured Query API Parity

The first 10,000 records from the 2009–2010 worksheet were exported in memory to CSV and submitted to both the default Pandas report endpoint and the structured DuckDB query endpoint through FastAPI TestClient.

| Measurement | Pandas report | DuckDB query | Result |
|---|---:|---:|---|
| Total revenue | 200,614.62 | 200,614.620000000055 | PASS (within tolerance) |
| Total distinct orders | 365 | 365 | PASS |
| Total units sold | 111,088 | 111,088.0 | PASS |
| Query row count vs query metadata | — | 9,703 | PASS |

The dataset contained 10,000 raw rows and 9,703 cleaned rows (97.03% retention). The returned query metadata recorded one result row for the ungrouped row-count query. Revenue comparison used relative tolerance 1e-9 and absolute tolerance 0.01; the remaining metrics matched numerically. Every API request in the check returned HTTP 200.

This check compares the two API calculation paths for three aggregate metrics and verifies row count against the query's metadata. It is not a full-workbook upload, load test or exhaustive parity test of all possible structured plans. The full-report benchmark above remains a separate measurement.

---

## Sample Business Insights

The following results were generated from the cleaned 1,000-record development sample.

### Sales Performance

| KPI | Result |
|---|---:|
| Total Revenue | 21,969.14 |
| Total Orders | 41 |
| Average Order Value | 535.83 |
| Total Units Sold | 11,170 |
| Average Items per Order | 272.44 |

### Customer Performance

| KPI | Result |
|---|---:|
| Total Customers | 37 |
| Average Orders per Customer | 1.08 |
| Repeat Customers | 3 |
| Repeat Customer Rate | 8.11% |
| Average Revenue per Customer | 593.72 |
| Top 10 Customer Revenue Share | 58.26% |
| Average Units per Customer | 301.84 |
| Single Purchase Customers | 34 |
| Single Purchase Customer Rate | 91.89% |
| Customer Data Coverage | 99.78% |
| Customer Revenue Coverage | 99.99% |

### Monthly Performance

| Month | Revenue | Orders | AOV | Units Sold | Revenue Growth |
|---|---:|---:|---:|---:|---|
| 2009-12 | 21,969.14 | 41 | 535.83 | 11,170 | N/A |

These results represent the development sample, not the complete retail dataset or full monthly business performance.

---

## Customer Coverage Analysis

Customer identifiers may be unavailable for otherwise valid transactions.

InsightAI distinguishes between overall sales performance and customer-specific analytical coverage.

### Customer Data Coverage

```text
Customer Data Coverage (%) =
(Number of Records with Known Customers / Total Records) * 100
```

### Customer Revenue Coverage

```text
Customer Revenue Coverage (%) =
(Revenue from Known Customers / Total Revenue) * 100
```

### Coverage Results

| Metric | Sample Dataset | Full First Worksheet |
|---|---:|---:|
| Customer Data Coverage | 99.78% | 79.43% |
| Customer Revenue Coverage | 99.99% | 85.65% |

These metrics provide context for interpreting customer-specific business insights.

---

## Month-over-Month Revenue Growth

Monthly revenue growth measures the percentage change in revenue compared with the previous consecutive calendar month.

The calculation follows:

```text
Growth Rate (%) =
((Current Revenue - Previous Revenue) / Previous Revenue) * 100
```

The implementation handles:

- Positive revenue growth
- Negative revenue growth
- Zero revenue growth
- Missing previous periods
- Zero previous-month revenue
- Non-consecutive calendar months
- Chronological ordering
- Missing dates
- Invalid date validation
- Decimal rounding
- Partial boundary periods

Undefined growth rates are preserved rather than incorrectly replaced with zero.

| Layer | Undefined Growth Representation |
|---|---|
| Pandas analytics | NaN |
| Python sales summary | None |
| JSON report | null |
| Console output | N/A |

This distinction ensures that unavailable growth calculations are not confused with an actual zero-percent change.

### Growth Reliability

Monthly growth records contain two additional fields:

- `GrowthStatus`
- `IsComparable`

| Growth Status | Description |
|---|---|
| `no_previous_month` | No previous month is available |
| `missing_previous_month` | The previous consecutive calendar month is missing |
| `zero_previous_revenue` | Previous-month revenue is zero |
| `partial_period` | The current or previous month is identified as a partial boundary period |
| `comparable` | The growth calculation satisfies the current comparability rules |

### Real-World Example

The full first worksheet ends on December 9, 2010.

December 2010 shows a calculated revenue decline of 70.11% compared with November 2010.

However, the month is incomplete and is therefore flagged as non-comparable.

```json
{
    "Month": "2010-12",
    "GrowthRate": -70.11,
    "GrowthStatus": "partial_period",
    "IsComparable": false
}
```

This mechanism preserves the calculated result while providing additional context for dashboard presentation and future AI-generated interpretations.

---

## Time-Series Coverage

Time-series coverage evaluates whether the expected calendar months between the first and last transaction dates are represented in the dataset.

The coverage analysis includes:

- Start date
- End date
- Observed months
- Expected months
- Missing month count
- Missing months
- Monthly coverage rate
- Partial month count
- Partial months

### Full First-Worksheet Coverage

| Metric | Result |
|---|---|
| Start Date | 2009-12-01 |
| End Date | 2010-12-09 |
| Observed Months | 13 |
| Expected Months | 13 |
| Missing Month Count | 0 |
| Monthly Coverage Rate | 100.00% |
| Partial Month Count | 1 |
| Partial Months | 2010-12 |

Monthly coverage measures the presence of calendar months rather than complete daily coverage.

Partial boundary-month detection is based on the first and last observed transaction dates and does not guarantee daily completeness.

---

## Performance Optimization

Performance optimization is an important part of the analytics engine development process.

The optimization process focused on identifying repeated calculations, reducing unnecessary DataFrame operations, sharing intermediate analytical results, and preserving analytical correctness.

### Optimization Strategies

| Area | Optimization |
|---|---|
| Sales metrics | Shared revenue, order, and quantity calculations |
| Product analytics | Shared filtering, descriptions, and product aggregation |
| Customer analytics | Shared customer-level aggregation |
| Daily analytics | Shared daily revenue and order aggregation |
| Monthly analytics | Shared monthly revenue, order, quantity, AOV, and growth calculations |
| Time-series coverage | Consolidated calendar coverage calculations |
| Sales summary | Reuse of previously calculated analytical values |
| Console reporting | Reuse of structured sales summary results |

### Performance Evaluation Dataset

| Metric | Result |
|---|---:|
| Input records | 525,461 |
| Cleaned sales records | 504,730 |
| Data retention rate | 96.05% |

### Normal Execution Performance

| Measurement | Before | After | Observed Reduction |
|---|---:|---:|---:|
| Data loading | 51.49 s | 28.51 s | 44.63% |
| Analytics execution | 9.80 s | 0.91 s | 90.71% |
| Total execution | 82.75 s | 35.36 s | 57.27% |

The recorded normal analytics execution time decreased from 9.80 seconds to 0.91 seconds, corresponding to an observed speedup of approximately 10.77x.

### Profiling Performance

Python's built-in `cProfile` and `pstats` modules were used to analyze function calls and cumulative execution times.

| Measurement | Before | After | Observed Reduction |
|---|---:|---:|---:|
| Total profiled execution | 260.962 s | 90.474 s | 65.33% |
| Profiled analytics summary | 10.666 s | 1.868 s | 82.49% |
| Total function calls | 117,602,360 | 111,518,462 | 5.17% |

The profiled `generate_sales_summary()` execution time improved by approximately 5.71x.

The recorded profiling runs also showed 6,083,898 fewer function calls.

### Function-Level Performance

The following measurements represent cumulative function execution times.

| Function | Before | After |
|---|---:|---:|
| `generate_sales_summary` | 10.666 s | 1.868 s |
| `filter_product_records` | 7.294 s | 0.791 s |
| `get_product_descriptions` | 3.648 s | 0.447 s |
| `calculate_total_orders` | 0.285 s | 0.028 s |
| `calculate_total_revenue` | 0.066 s | 0.003 s |
| `calculate_time_series_coverage` | 0.187 s | 0.032 s |
| `dataframe_to_records` | 0.074 s | 0.033 s |

Cumulative times include execution time spent in called functions and should not be added together to calculate total execution time.

### Redundant Function Call Reduction

| Function | Before | After |
|---|---:|---:|
| `filter_product_records` | 3 | 1 |
| `get_product_descriptions` | 3 | 1 |
| `calculate_total_revenue` | 8 | 1 |
| `calculate_total_orders` | 4 | 1 |
| `calculate_total_units_sold` | 3 | 1 |
| `detect_missing_months` | 1 | 0 |
| `detect_partial_boundary_months` | 2 | 0 |

Standalone analytical functions remain available where applicable, while the main summary workflow uses consolidated calculations.

### Optimized Analytics Components

| Component | Profiled Cumulative Time |
|---|---:|
| `calculate_product_rankings` | 1.313 s |
| `calculate_customer_metrics` | 0.179 s |
| `calculate_monthly_metrics` | 0.135 s |
| `calculate_daily_metrics` | 0.108 s |
| `calculate_time_series_coverage` | 0.032 s |
| `calculate_sales_metrics` | 0.031 s |

### Performance Measurement Limitations

The reported results represent individual local execution and profiling measurements rather than repeated controlled benchmarks.

Execution times may vary depending on:

- Hardware resources
- Operating system activity
- Background processes
- Memory availability
- File system performance
- Data caching
- Profiling overhead

The observed reduction in total execution and data loading times should not be attributed exclusively to analytics optimization.

Normal execution measurements and profiling measurements are evaluated separately.

### Reproduce Performance Profiling

Generate a profiling report:

```bash
python -m cProfile -o reports/insightai_profile_after.prof -m backend.data_exploration --full
```

Inspect analytics-related profiling results:

```bash
python -c "import pstats; pstats.Stats('reports/insightai_profile_after.prof').strip_dirs().sort_stats('cumulative').print_stats('analytics.py', 40)"
```

Inspect the historical baseline, if available locally:

```bash
python -c "import pstats; pstats.Stats('reports/insightai_profile_before.prof').strip_dirs().sort_stats('cumulative').print_stats('analytics.py', 40)"
```

Reproducing the original baseline requires the corresponding pre-optimization code revision.

Profiling files are generated locally and are not intended to be committed to the repository.

---

## JSON Report Example

InsightAI generates structured reports consumed by the CLI, REST API and dashboard, and designed to support future AI integrations.

The report contains four main sections:

```text
data_quality_report.json
├── metadata
├── quality_metrics
├── cleaning_metrics
└── sales_metrics
```

The following example contains selected fields from the generated sales metrics.

```json
{
    "sales_metrics": {
        "total_revenue": 21969.14,
        "average_order_value": 535.83,
        "total_orders": 41,
        "total_units_sold": 11170,
        "average_items_per_order": 272.44,
        "total_customers": 37,
        "repeat_customers": 3,
        "repeat_customer_rate": 8.11,
        "customer_data_coverage": 99.78,
        "customer_revenue_coverage": 99.99,
        "monthly_revenue": [
            {
                "Month": "2009-12",
                "Revenue": 21969.14
            }
        ],
        "monthly_orders": [
            {
                "Month": "2009-12",
                "Orders": 41
            }
        ],
        "monthly_aov": [
            {
                "Month": "2009-12",
                "AOV": 535.83
            }
        ],
        "monthly_units_sold": [
            {
                "Month": "2009-12",
                "Units": 11170
            }
        ],
        "monthly_revenue_growth": [
            {
                "Month": "2009-12",
                "GrowthRate": null,
                "GrowthStatus": "no_previous_month",
                "IsComparable": false
            }
        ],
        "time_series_coverage": {
            "start_date": "2009-12-01",
            "end_date": "2009-12-01",
            "observed_months": 1,
            "expected_months": 1,
            "missing_month_count": 0,
            "missing_months": [],
            "monthly_coverage_rate": 100.0,
            "partial_month_count": 1,
            "partial_months": [
                "2009-12"
            ]
        }
    }
}
```

### Generated Reports

Sample report:

```text
reports/data_quality_report.json
```

Full first-worksheet report:

```text
reports/data_quality_report_full.json
```

---

## Testing and Quality Assurance

InsightAI uses automated unit, parameterized, integration, regression and Streamlit AppTest tests, together with real-data validation and cross-engine parity checks.

### Verified Full-Suite Regression

The current implementation passed the full backend and frontend regression suite locally, with no missed statements or partial branches.

| Scope | Passing tests | Statements | Branches | Measured coverage |
|---|---:|---:|---:|---:|
| Backend | 1,749 | 1,546 | 420 | 100% |
| Frontend | 301 | 464 | 120 | 100% |
| **Full suite** | **2,050** | **2,010** | **540** | **100%** |

Full regression command:

```bash
python -m pytest tests/ tests_frontend/ -q --cov=backend --cov=frontend --cov-branch --cov-report=term-missing
```

Recorded local output:

```text
Name     Stmts    Miss    Branch    BrPart    Cover
TOTAL     2010       0       540         0     100%
2050 passed in 347.66s (0:05:47)
```

The status badges summarize verified local results, not a live CI or production-readiness assessment. Re-run the suite to verify future revisions.

### Localization Validation

Five-language translation and formatting checks, safe API error fallbacks and language-switching behavior are covered by the frontend regression suite. Selected test groups are shown below; their counts are included in the 301 frontend tests, not additional to them.

| Test group | Passing tests | Measured coverage of module |
|---|---:|---:|
| Streamlit application (`frontend.app`) | 26 | 100% |
| Localized API error messages (`frontend.error_messages`) | 122 | 100% |
| Translation utilities and catalog consistency (`frontend.i18n`) | 24 | 100% |

Tests exercise English fallback, unknown translation keys, matching translation placeholders across all five catalogs, error code/detail matching, generic error fallback, report/query state preservation, and error retranslation without repeated API calls. Manual local interface checks also confirmed localized connection errors and language switching.

### Testing Coverage Areas

- CSV and Excel file loading
- File validation
- Dataset schema validation
- Data type validation
- Data quality calculations
- Transaction classification
- Data cleaning operations
- Pipeline behavior
- Sales KPI calculations
- Product rankings
- Customer analytics
- Daily aggregations
- Monthly aggregations
- Revenue growth calculations
- Growth reliability classification
- Customer coverage calculations
- Time-series coverage calculations
- Missing calendar months
- Partial boundary periods
- Required-column validation
- Missing value handling
- Invalid date handling
- Empty DataFrame handling
- Zero denominator handling
- Decimal precision and rounding
- Chronological sorting
- Input data integrity
- DataFrame independence
- Sales summary schema validation
- Integration value testing
- Cross-metric consistency
- Legacy and optimized calculation parity
- Redundant function call prevention
- JSON serialization
- JSON round-trip validation
- Analysis Service input validation and error handling
- File and DataFrame analysis parity
- Detailed analysis result validation
- Classification reuse and regression checks
- Schema aliases, normalization and mapping conflicts
- Alias-aware identifier loading and dtype overrides
- Schema mapping integration across validation, service and CLI
- CLI argument handling and integration
- Sample and full first-worksheet report parity
- Additional uncovered statement and branch scenarios
- CLI entry-point execution modes
- Health endpoint, HTTP status codes and OpenAPI schema
- Multipart CSV/XLSX upload integration and temporary-file cleanup
- Typed API analysis response schema validation
- Standardized error responses and documented error statuses
- Request-size boundary values and malformed or negative Content-Length
- Oversized requests with missing or understated Content-Length
- Request-body replay, temporary-file spooling and client disconnect handling
- Middleware isolation for non-target paths and methods
- Pandas and DuckDB engine selection, default behavior and unsupported engine rejection
- SQL and Pandas calculation and report parity
- Engine propagation through Analysis Service, API and CLI
- OpenAPI engine query-parameter validation
- Repeated benchmark timing statistics and report parity checks
- Strict query-plan validation, field constraints and rejection of unsupported fields
- Allowlisted query compilation, bound parameters, required columns, stable sorting and result limits
- Structured DuckDB query results, filtering, grouping, input integrity and external-access configuration
- Query Service data preprocessing, CSV/XLSX handling and JSON-compatible output
- Query response structure, metadata consistency, expected columns, limit and row value types
- Query API multipart integration, plan errors and response validation
- Temporary-file cleanup and generic unexpected-error responses for the query endpoint
- Request-size regression tests across both analytical POST routes
- Frontend API client, chart, component and numeric formatter behavior
- Query form submission, result schema validation and presentation
- Streamlit AppTest workflows, analysis/query state isolation and dataset-change resets

- Five-language number, percentage, date and message localization
- Translation key and placeholder consistency, English fallback and unknown translation keys
- Known error code/detail mappings, safe generic messages and suppression of unrecognized technical details
- Health, report and query error retranslation and result preservation on language changes without additional API requests

Parameterized tests are used to validate multiple input scenarios while minimizing duplicated test code.

Strict JSON serialization is tested using:

```python
json.dumps(summary, allow_nan=False)
```

This helps identify invalid non-finite numerical values before serialization and API response generation.

### Backend Coverage Breakdown

| Backend module | Statements | Missing | Branches | Partial | Coverage |
|---|---:|---:|---:|---:|---:|
| `analysis_service.py` | 50 | 0 | 0 | 0 | 100% |
| `analytics.py` | 436 | 0 | 152 | 0 | 100% |
| `analytics_benchmark.py` | 23 | 0 | 10 | 0 | 100% |
| `analytics_engine.py` | 22 | 0 | 6 | 0 | 100% |
| `api/__init__.py` | 0 | 0 | 0 | 0 | 100% |
| `api/errors.py` | 26 | 0 | 4 | 0 | 100% |
| `api/main.py` | 15 | 0 | 0 | 0 | 100% |
| `api/middleware.py` | 62 | 0 | 16 | 0 | 100% |
| `api/routers/__init__.py` | 0 | 0 | 0 | 0 | 100% |
| `api/routers/analysis.py` | 58 | 0 | 12 | 0 | 100% |
| `api/routers/system.py` | 6 | 0 | 0 | 0 | 100% |
| `api/schemas.py` | 153 | 0 | 20 | 0 | 100% |
| `data_cleaning.py` | 17 | 0 | 6 | 0 | 100% |
| `data_exploration.py` | 205 | 0 | 34 | 0 | 100% |
| `data_loader.py` | 71 | 0 | 34 | 0 | 100% |
| `data_pipeline.py` | 23 | 0 | 4 | 0 | 100% |
| `data_quality.py` | 16 | 0 | 0 | 0 | 100% |
| `data_validation.py` | 85 | 0 | 40 | 0 | 100% |
| `query_builder.py` | 39 | 0 | 12 | 0 | 100% |
| `query_plan.py` | 19 | 0 | 0 | 0 | 100% |
| `query_service.py` | 25 | 0 | 2 | 0 | 100% |
| `report_generator.py` | 12 | 0 | 0 | 0 | 100% |
| `schema_mapping.py` | 34 | 0 | 16 | 0 | 100% |
| `sql_engine.py` | 149 | 0 | 52 | 0 | 100% |
| **Total** | **1,546** | **0** | **420** | **0** | **100%** |

### Frontend Coverage Breakdown

| Frontend module | Statements | Missing | Branches | Partial | Coverage |
|---|---:|---:|---:|---:|---:|
| `__init__.py` | 0 | 0 | 0 | 0 | 100% |
| `api_client.py` | 57 | 0 | 10 | 0 | 100% |
| `app.py` | 122 | 0 | 36 | 0 | 100% |
| `charts.py` | 75 | 0 | 18 | 0 | 100% |
| `components.py` | 75 | 0 | 20 | 0 | 100% |
| `error_messages.py` | 6 | 0 | 0 | 0 | 100% |
| `formatters.py` | 28 | 0 | 10 | 0 | 100% |
| `i18n.py` | 25 | 0 | 6 | 0 | 100% |
| `query_builder.py` | 76 | 0 | 20 | 0 | 100% |
| **Total** | **464** | **0** | **120** | **0** | **100%** |

These measurements were recorded locally with Python 3.12.1 on Windows. Coverage reflects executed statements and branch paths; it does not establish defect-free software, exhaustive testing or production readiness.

### Additional Quality Checks

```bash
python -m pip check
python -m compileall -q backend frontend tests tests_frontend
git diff --check
```

To generate an HTML coverage report after running pytest with coverage, use:

```bash
python -m coverage html
```

Open `htmlcov/index.html` in a browser. Coverage artifacts are generated locally and are not committed.

---

## Engineering Principles

InsightAI is developed with an emphasis on:

- Separation of concerns
- Modular software architecture
- Reusable analytical functions
- Data integrity
- Defensive programming
- Automated testing
- Reproducible analytical workflows
- Reliable and interpretable results
- Performance measurement
- Evidence-based optimization
- Backward-compatible analytical outputs
- Incremental development

The project prioritizes analytical correctness before introducing AI-generated interpretations.

Performance improvements are evaluated alongside regression tests and real dataset validation to reduce the risk of introducing incorrect analytical results.

---

## Current Limitations

- The current implementation supports the canonical retail schema and predefined English and Turkish aliases; arbitrary schemas are not automatically inferred.
- Sample business insights describe only the first 1,000 records.
- Full execution mode currently processes the first worksheet only.
- General scalability across arbitrary datasets has not yet been validated.
- Historical profiling results are individual local measurements. The dual-engine benchmark uses repeated local timings on six sizes of the same retail dataset; it does not establish performance across all workloads or hardware.
- Partial-month detection is a calendar-boundary heuristic.
- Monthly coverage does not guarantee complete daily coverage.
- Customer-specific analytics depend on available customer identifiers and valid invoice identifiers.
- Unknown customers are retained in overall sales analytics.
- The central Analysis Service is validated for the current retail schema; broader schema support and production readiness remain outside this milestone.
- Full measured code coverage does not guarantee correctness for every possible input or future integration.
- A working local REST API is available, but public deployment and production-readiness validation have not been completed.
- Current API routes expose health, full-report upload and structured query workflows. The latter supports four metrics, two grouping fields and two exact-match filters, not arbitrary SQL or arbitrary schemas.
- The request-size middleware protects POST /analysis/upload and POST /analysis/query; production-level concurrency, rate limiting, authentication, timeout and resource policies still need evaluation.
- The structured query result limit bounds returned rows, not necessarily the scan, aggregation, parsing or memory costs. External access is disabled in the DuckDB connection, but this is not a complete security sandbox.
- Structured query API parity was checked on a 10,000-row real-data CSV sample. Whole-workbook API scalability and exhaustive plan parity have not been established.
- Built-in SQL-based analytics and validated structured SELECT queries are implemented through DuckDB. No user-provided SQL is accepted; natural-language-to-plan generation remains planned.
- The local interactive dashboard includes localized application messages, API errors and analytical display formatting in five languages. Framework-provided labels, responsive presentation and representative large-dataset UI checks remain areas for refinement. Natural-language interfaces are not yet implemented.
- LLM integration is planned for a future development phase.

---

## Development Roadmap

| Area | Scope | Status |
|---|---|---|
| Data foundation | Retail loading, validation, aliases, quality assessment and cleaning | Implemented |
| Analytics engine | Sales, products, customers, time series, reliability and optimized summaries | Implemented |
| Service and reporting | Central analysis service, CLI and structured JSON reports | Implemented |
| API and structured SQL | Typed FastAPI endpoints, request protection, dual engines and validated query plans | Implemented for local retail scope |
| Visualization and dashboard | Sales and quality charts, query form, five-language formatting and API error messages | Core implementation validated; responsive refinements and representative UI checks planned |
| AI integration | Natural-language query plans, LLM explanations, grounded insights and analytical evaluation | Planned |
| Production readiness | CI, containerization, authentication, monitoring, capacity and security evaluation, deployment | Planned |

The next dashboard priorities are responsive presentation, refinement of framework-controlled UI labels where feasible, documentation and representative dataset UI checks. Planned AI evaluation includes at least 50 natural-language questions with a target of at least 90% accuracy; no AI accuracy result has been measured.

---

## Documentation

- [Analytics Engine Benchmark](docs/analytics_benchmark.md) — dual-engine timing methodology and report parity.
- [Structured Query Engine](docs/query_engine.md) — query contract, architecture, API examples, validation and limitations.
- [Third-Party License Inventory](docs/third_party_licenses.md) — dependency license metadata and verification scope.
- [Interactive OpenAPI documentation](http://127.0.0.1:8000/docs) — available while the local API is running.

## License

Copyright © 2026 Duygu Öztürk. All rights reserved.

InsightAI is publicly available for portfolio review and professional evaluation. The accompanying [LICENSE](LICENSE) permits local execution of the unmodified project solely for evaluation purposes; no broader permission is granted beyond applicable law, GitHub's Terms of Service or the copyright holder's express written permission.

The notice applies to original project materials for which the author holds the copyright. Third-party software, dependencies and datasets retain their respective terms. The Online Retail II dataset is separately licensed under CC BY 4.0; see [Dataset](#dataset).

---

## Author

**Duygu Öztürk** — Computer Engineering Graduate

Interests: Artificial Intelligence, Machine Learning, Data Analytics and Software Engineering.

GitHub: [dygozturk](https://github.com/dygozturk)

InsightAI is an independently developed portfolio project focused on reliable, interpretable analytical workflows and evidence-based engineering.
