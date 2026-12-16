# InsightAI — Intelligent Data Analysis Platform

![Python](https://img.shields.io/badge/Python-3.12.1-3776AB?logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-3.1.0-150458?logo=pandas&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-Data%20Processing-013243?logo=numpy&logoColor=white)
![Pytest](https://img.shields.io/badge/Tests-1055%20Passed-success?logo=pytest)
![Coverage](https://img.shields.io/badge/Coverage-100%25-success)
![Analytics](https://img.shields.io/badge/Analytics-27%20Metrics-blue)
![Status](https://img.shields.io/badge/Status-In%20Development-orange)

## Project Overview

InsightAI is an intelligent data analysis platform designed to transform raw datasets into reliable, structured, and actionable business insights.

The long-term goal is to enable users to explore datasets, monitor business performance, and understand analytical results through natural-language questions without requiring advanced programming or data analysis knowledge.

The project currently focuses on building a reliable analytics foundation through modular software architecture, automated data quality assessment, data cleaning, business KPI calculation, structured reporting, performance optimization, and comprehensive automated testing.

Future development will integrate natural-language processing, large language models (LLMs), SQL-based analytics, and interactive dashboards.

---

## Project Highlights

- 1,055 passing automated tests
- 100% statement and branch coverage across all 10 current backend modules
- Automatic retail schema mapping with English and Turkish column aliases
- Identifier preservation during CSV and Excel loading
- 27 structured analytical output fields
- 525,461 real-world transaction records processed
- 504,730 cleaned sales records
- 96.05% data retention rate
- Analytics execution reduced from 9.80 seconds to 0.91 seconds in recorded normal runs
- 82.49% reduction in profiled analytics execution time
- Over 6 million fewer function calls in recorded profiling runs
- Centralized Analysis Service with CLI integration
- Sample and full first-worksheet report parity verified
- Modular and reusable analytics architecture
- Strict JSON-compatible analytical reporting

---

## Current Project Status

The core data processing and retail analytics engine is currently operational.

| Component | Status |
|---|---|
| Project architecture | Completed |
| Data exploration | Implemented |
| CSV and Excel data loading | Implemented |
| Dataset schema validation | Implemented |
| Data quality assessment | Implemented |
| Transaction classification | Implemented |
| Data cleaning pipeline | Implemented |
| Sales analytics | Implemented |
| Product analytics | Implemented |
| Customer analytics | Implemented |
| Time-series analytics | Implemented |
| Growth reliability assessment | Implemented |
| JSON report generation | Implemented |
| Automated testing | 1,055 passing tests |
| Statement and branch coverage | 100% (10 backend modules) |
| Retail schema mapping | Implemented and validated |
| Alias-aware identifier loading | Implemented and validated |
| Full first-worksheet validation | Completed |
| Analytics performance optimization | Completed |
| Analysis Service | Implemented and validated |
| CLI service integration | Implemented and validated |
| Data layer final validation | Completed for current retail scope |
| REST API | Planned |
| SQL analytics engine | Planned |
| Interactive dashboard | Planned |
| AI-powered analytical explanations | Planned |

**Last updated:** December 16, 2026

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

### 9. Software Quality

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

---

## System Architecture

The current system follows a modular data processing architecture.

```mermaid
flowchart TD
    A[CSV or Excel Dataset] --> B[Alias-aware Data Loader]
    B --> C[Central Analysis Service]
    D[DataFrame Input] --> C
    C --> M[Retail Schema Mapping]
    M --> E[Dataset Validation]
    E --> F[Transaction Classification]
    F --> G[Data Quality Assessment]
    G --> H[Data Cleaning Pipeline]
    H --> I[Analytics Engine]
    I --> J[Structured Report and AnalysisResult]
    J --> K[JSON-Compatible Service Output]
    J --> L[CLI Console and JSON Report File]
```

The modular design separates data loading, validation, preprocessing, analytical calculations, and reporting responsibilities.

This structure supports maintainability, testability, performance optimization, and future integration with API and AI components.

### Optimized Analytics Architecture

The central `generate_sales_summary()` function coordinates reusable analytical components.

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

`backend/analysis_service.py` coordinates validation, classification, quality assessment, cleaning, analytics, and report construction. The CLI reuses the centralized workflow rather than independently repeating analytical operations.

| Interface | Purpose |
|---|---|
| `analyze_dataframe()` | Analyze a DataFrame and return a JSON-compatible report dictionary |
| `analyze_file()` | Load and analyze a CSV or Excel file |
| `analyze_dataframe_detailed()` | Return detailed intermediate results and timing information |
| `AnalysisResult` | Internal dataclass containing DataFrames, report and execution durations |

The service does not print console output or create physical report files. The CLI remains responsible for presentation and report persistence. Transaction classification is reused by the cleaning pipeline.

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
| Pandas 3.1.0 | Data manipulation and analytics |
| NumPy | Numerical operations and transaction classification |
| OpenPyXL | Excel file processing |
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
| FastAPI | REST API development |
| DuckDB | SQL-based analytical queries |
| Plotly | Interactive data visualization |
| Large Language Models | Natural-language analytical explanations |
| Web frontend | User-facing analytical dashboard |

---

## Project Structure

```text
InsightAI/
│
├── backend/
│   ├── data_loader.py
│   ├── schema_mapping.py
│   ├── data_validation.py
│   ├── data_exploration.py
│   ├── data_quality.py
│   ├── data_cleaning.py
│   ├── data_pipeline.py
│   ├── analysis_service.py
│   ├── analytics.py
│   └── report_generator.py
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
│   ├── test_analysis_service.py
│   ├── test_data_exploration.py
│   ├── test_schema_mapping.py
│   ├── test_data_loader.py
│   ├── test_data_validation.py
│   ├── test_data_cleaning.py
│   ├── test_data_pipeline.py
│   └── test_report_generator.py
│
├── htmlcov/  # Generated locally
├── .coverage  # Generated locally
├── docs/
├── requirements.txt
├── requirements-dev.txt
├── .gitignore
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
| `analytics.py` | Sales, customer, product, and time-series analytics |
| `report_generator.py` | Structured JSON report generation |

---

## Dataset

The project uses the Online Retail II dataset from the UCI Machine Learning Repository.

Dataset source:

https://archive.ics.uci.edu/dataset/502/online+retail+ii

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

This mechanism preserves the calculated result while providing additional context for future dashboard and AI-generated interpretations.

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
| Automated tests at analytics optimization milestone | 750 passing |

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

InsightAI generates structured reports suitable for future API, dashboard, and AI integrations.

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

Automated testing is a core part of the development process.

The project currently has **1,055 passing automated tests** and **100% statement and branch coverage** for the measured backend modules.

### Testing Progress

| Date | Passing Tests |
|---|---:|
| December 8, 2026 | 277 |
| December 14, 2026 | 532 |
| December 15, 2026 | 744 |
| December 16, 2026 — Analytics milestone | 750 |
| December 16, 2026 — Service and CLI milestone | 859 |
| December 16, 2026 — Schema mapping | 935 |
| December 16, 2026 — Validation integration | 950 |
| December 16, 2026 — Loader integration | 1,000 |
| December 16, 2026 — Loader and service checks | 1,019 |
| December 16, 2026 — CLI schema integration | 1,031 |
| December 16, 2026 — Data layer coverage validation | 1,055 |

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

Parameterized tests are used to validate multiple input scenarios while minimizing duplicated test code.

Strict JSON serialization is tested using:

```python
json.dumps(summary, allow_nan=False)
```

This helps identify invalid non-finite numerical values before future API integration.

### Historical Service and CLI Milestone (859 Tests)

| Suite | Passing tests |
|---|---:|
| Analytics and existing data-layer suites | 750 |
| Analysis Service | 86 |
| CLI integration | 23 |
| Total | 859 |

Passing tests do not imply 100% code coverage.

### Historical Schema Integration Milestone (1,031 Tests)

The schema integration milestone added 172 passing tests to the earlier 859-test baseline.

### Latest Verified Test Result

The final coverage validation added 24 tests without changing production code.

```text
1055 passed in 60.39s (0:01:00)
```

### Data Layer Coverage Validation

| Measurement | Initial | Final |
|---|---:|---:|
| Passing tests | 1,031 | 1,055 |
| Statement coverage | 98% | 100% |
| Branch coverage | 97% | 100% |
| Combined coverage | 98% | 100% |
| Uncovered statements | 19 | 0 |
| Partial branches | 8 | 0 |
| Fully covered modules | 5/10 | 10/10 |

| Backend module | Statements | Branches | Combined coverage |
|---|---:|---:|---:|
| `analysis_service.py` | 50 | 0 | 100% |
| `analytics.py` | 434 | 152 | 100% |
| `data_cleaning.py` | 17 | 6 | 100% |
| `data_exploration.py` | 203 | 34 | 100% |
| `data_loader.py` | 71 | 34 | 100% |
| `data_pipeline.py` | 23 | 4 | 100% |
| `data_quality.py` | 16 | 0 | 100% |
| `data_validation.py` | 85 | 40 | 100% |
| `report_generator.py` | 12 | 0 | 100% |
| `schema_mapping.py` | 34 | 16 | 100% |
| **Total** | **945** | **286** | **100%** |

Verified locally on December 16, 2026, using Python 3.12.1 on Windows, pytest-cov 7.1.0 and coverage.py 7.18.0. The HTML report confirms zero missing or excluded statements and zero partial branches. Coverage badges are static snapshots of this verified run, not live CI results.

Full measured coverage does not guarantee defect-free software, exhaustive input testing, or production readiness. The result applies only to the current backend scope, not planned API, SQL, dashboard or AI components.

### Additional Quality Checks

Dependency consistency:

```bash
python -m pip check
```

Python syntax compilation:

```bash
python -m compileall -q backend tests
```

Git whitespace validation:

```bash
git diff --check
```

Automated tests, real dataset execution, and regression checks are used together to support analytical correctness.

---

## Installation and Usage

### 1. Clone the Repository

```bash
git clone https://github.com/dygozturk/InsightAI.git
cd InsightAI
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate the Virtual Environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source .venv/bin/activate
```

### 4. Install Dependencies

Install runtime dependencies:

```bash
python -m pip install -r requirements.txt
```

Install development and testing dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

### 5. Prepare the Dataset

Download the Online Retail II dataset from the UCI Machine Learning Repository.

Place the Excel file in:

```text
data/raw/online_retail_II.xlsx
```

### 6. Run the Analysis Pipeline

Run sample mode:

```bash
python -m backend.data_exploration
```

Run full first-worksheet mode:

```bash
python -m backend.data_exploration --full
```

The program performs:

1. Dataset loading
2. Dataset validation
3. Transaction classification
4. Data quality assessment
5. Data exploration and presentation of intermediate results
6. Data cleaning
7. Sales analytics
8. Product analytics
9. Customer analytics
10. Time-series analytics
11. JSON report generation
12. Performance reporting

### 7. Run Automated Tests

Run all tests:

```bash
python -m pytest tests/ -v
```

Run tests with compact output:

```bash
python -m pytest tests/ -q
```

Run analytics tests:

```bash
python -m pytest tests/test_analytics.py -v
```

---

Run service and CLI tests:

```bash
python -m pytest tests/test_analysis_service.py tests/test_data_exploration.py -v
```

---

Run schema mapping and input validation tests:

```bash
python -m pytest tests/test_schema_mapping.py tests/test_data_loader.py tests/test_data_validation.py -v
```

---

### 8. Measure Test Coverage

Run the complete suite with statement and branch coverage:

```bash
python -m pytest tests/ --cov=backend --cov-branch --cov-report=term-missing -q
```

Generate an HTML report from the latest coverage data:

```bash
python -m coverage html
```

Open `htmlcov/index.html` in a browser, or use Windows PowerShell:

```powershell
Start-Process htmlcov/index.html
```

The generated `.coverage` file and `htmlcov/` directory are excluded from Git. The latest local dependency, syntax compilation and Git whitespace checks passed.

---

## Development Roadmap

### Phase 1 — Project Foundation

- [x] Repository initialization
- [x] Virtual environment setup
- [x] Modular backend architecture
- [x] Dataset exploration
- [x] Project documentation
- [x] Dependency management

### Phase 2 — Data Quality and Preprocessing

- [x] CSV and Excel data loading
- [x] File validation
- [x] Dataset schema validation
- [x] English and Turkish retail column aliases
- [x] Schema mapping and conflict detection
- [x] Alias-aware identifier preservation
- [x] Data type normalization
- [x] Missing value analysis
- [x] Duplicate detection
- [x] Transaction classification
- [x] Reusable cleaning functions
- [x] Automated cleaning pipeline
- [x] Structured quality reporting

### Phase 3 — Analytics Engine

- [x] Revenue and order analytics
- [x] Product performance analytics
- [x] Sales volume analytics
- [x] Customer behavior analytics
- [x] Customer retention indicators
- [x] Customer data coverage
- [x] Customer revenue coverage
- [x] Daily revenue analytics
- [x] Daily order analytics
- [x] Monthly revenue analytics
- [x] Monthly order analytics
- [x] Monthly average order value
- [x] Monthly units sold
- [x] Month-over-month revenue growth
- [x] Missing month detection
- [x] Time-series coverage
- [x] Partial boundary-month detection
- [x] Growth reliability assessment
- [x] Shared sales calculations
- [x] Shared product rankings
- [x] Shared customer calculations
- [x] Shared daily calculations
- [x] Shared monthly calculations
- [x] Performance profiling
- [x] Performance optimization
- [x] Full first-worksheet validation
- [x] Regression testing
- [x] Structured JSON output validation

### Phase 4 — Analysis Service and Data Layer Integration

- [x] Central Analysis Service
- [x] Data loading and validation integration
- [x] Cleaning pipeline integration
- [x] Analytics engine integration
- [x] Centralized report generation
- [x] Service-level error handling
- [x] Service-level automated testing
- [x] Detailed analysis result and stage timings
- [x] CLI service integration and automated testing
- [x] Sample and full first-worksheet report parity
- [x] Schema mapping integration with validation, service and CLI
- [x] Post-mapping sample and full first-worksheet regression checks
- [x] Statement and branch coverage measurement
- [x] Additional coverage-focused regression tests
- [x] 100% measured backend coverage and HTML reporting
- [x] Data layer final validation for the current retail scope

### Phase 5 — API and SQL Integration

- [ ] FastAPI backend
- [ ] CSV and Excel upload endpoints
- [ ] API-level dataset schema validation
- [ ] Analytical result endpoints
- [ ] DuckDB integration
- [ ] SQL-based analytical queries
- [ ] API response validation
- [ ] API documentation
- [ ] API integration testing

### Phase 6 — Visualization and Dashboard

- [ ] Interactive KPI dashboard
- [ ] Revenue trend visualization
- [ ] Customer behavior visualization
- [ ] Product performance charts
- [ ] Time-series visualization
- [ ] Data quality visualization
- [ ] Dynamic filtering
- [ ] User-friendly web interface

### Phase 7 — Artificial Intelligence Integration

- [ ] Natural-language data queries
- [ ] LLM integration
- [ ] AI-generated analytical explanations
- [ ] Context-aware business insights
- [ ] Analytical result validation
- [ ] Growth reliability-aware interpretations
- [ ] AI response evaluation

### Phase 8 — Deployment and Production Readiness

- [ ] Continuous integration
- [ ] Containerization
- [ ] Logging and monitoring
- [ ] Security improvements
- [ ] End-to-end testing
- [ ] Deployment
- [ ] Release management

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
- Performance results are based on individual local measurements rather than repeated controlled benchmarks.
- Partial-month detection is a calendar-boundary heuristic.
- Monthly coverage does not guarantee complete daily coverage.
- Customer-specific analytics depend on available customer identifiers and valid invoice identifiers.
- Unknown customers are retained in overall sales analytics.
- The central Analysis Service is validated for the current retail schema; broader schema support and production readiness remain outside this milestone.
- Full measured code coverage does not guarantee correctness for every possible input or future integration.
- The analytics engine does not yet provide a public REST API.
- SQL-based analytical querying is not yet implemented.
- Interactive dashboards and natural-language interfaces are not yet implemented.
- LLM integration is planned for a future development phase.

---

## Documentation

Project documentation is maintained in the `docs/` directory.

Documentation supports the development process through:

- Project architecture documentation
- Technical implementation notes
- Development progress tracking
- Testing strategies
- Analytical calculation definitions
- Performance optimization decisions
- Profiling result analysis
- Regression validation
- Future development planning

---

## Author

**Duygu Ozturk**

Computer Engineering Graduate

Interested in Artificial Intelligence, Machine Learning, Data Analytics, and Software Engineering.

GitHub: https://github.com/dygozturk

---

*InsightAI is an independently developed portfolio project focused on building a reliable, scalable, and intelligent foundation for data-driven decision support.*
