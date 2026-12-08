
# InsightAI — Intelligent Data Analysis Platform

![Python](https://img.shields.io/badge/Python-3.12.1-3776AB?logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-3.1.0-150458?logo=pandas&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-Data%20Processing-013243?logo=numpy&logoColor=white)
![Pytest](https://img.shields.io/badge/Tests-277%20Passed-success?logo=pytest)
![Analytics](https://img.shields.io/badge/Analytics-23%20Metrics-blue)
![Status](https://img.shields.io/badge/Status-In%20Development-orange)

## Project Overview

InsightAI is an intelligent data analysis platform designed to transform raw datasets into reliable, structured, and actionable business insights.

The long-term goal is to enable users to explore datasets, monitor business performance, and understand analytical results through natural-language questions without requiring advanced programming or data analysis knowledge.

The project currently focuses on building a reliable analytics foundation through modular software architecture, automated data quality assessment, data cleaning, business KPI calculation, structured reporting, and comprehensive automated testing.

Future development will integrate natural-language processing, large language models (LLMs), SQL-based analytics, and interactive dashboards.

---

## Current Project Status

The core data processing and retail analytics engine is currently operational.

| Component | Status |
|---|---|
| Project architecture | Completed |
| Data exploration | Implemented |
| Data quality assessment | Implemented |
| Transaction classification | Implemented |
| Data cleaning pipeline | Implemented |
| Sales analytics | Implemented |
| Customer analytics | Implemented |
| Time-series analytics | Implemented |
| JSON report generation | Implemented |
| Automated testing | 277 passing tests |
| REST API | Planned |
| SQL analytics engine | Planned |
| Interactive dashboard | Planned |
| AI-powered analytical explanations | Planned |

**Last updated:** December 8, 2026

---

## Key Features

### 1. Data Quality Assessment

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

### 2. Automated Data Cleaning

- Duplicate record removal
- Configurable missing customer handling
- Transaction-based filtering
- Cleaning pipeline execution
- Data retention analysis
- Before-and-after data quality comparison
- Cleaning summary generation

### 3. Sales and Customer Analytics

The analytics engine currently provides 23 structured sales metrics covering revenue, order performance, sales volume, customer behavior, product performance, and temporal trends.

### 4. Time-Series Analytics

- Daily revenue
- Monthly revenue
- Daily order count
- Monthly order count
- Monthly average order value
- Monthly units sold
- Month-over-month revenue growth

### 5. Automated Reporting

- Structured JSON reports
- Data quality summaries
- Data cleaning summaries
- Sales and customer metrics
- Human-readable console output
- JSON-compatible analytical results

### 6. Software Quality

- Modular and reusable functions
- Type hints and function documentation
- Required-column validation
- Exception handling
- Input data integrity checks
- Automated unit and integration testing
- JSON serialization validation

---

## System Architecture

The current system follows a modular data processing architecture.

```mermaid
flowchart TD
    A[Raw Excel Dataset] --> B[Data Exploration]
    B --> C[Data Quality Assessment]
    C --> D[Transaction Classification]
    D --> E[Data Cleaning Pipeline]
    E --> F[Cleaned Dataset]
    F --> G[Analytics Engine]
    G --> H[Sales Analytics]
    G --> I[Customer Analytics]
    G --> J[Time-Series Analytics]
    H --> K[Sales Summary]
    I --> K
    J --> K
    K --> L[JSON Report]
    K --> M[Console Output]
```

The modular design separates data validation, preprocessing, analytical calculations, and reporting responsibilities.

This structure supports maintainability, testability, and future integration with API and AI components.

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
| JSON | Structured analytical reporting |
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
│   ├── data_exploration.py
│   ├── data_quality.py
│   ├── data_cleaning.py
│   ├── data_pipeline.py
│   ├── analytics.py
│   └── report_generator.py
│
├── data/
│   └── raw/
│       └── online_retail_II.xlsx
│
├── reports/
│   └── data_quality_report.json
│
├── tests/
│   ├── test_data_quality.py
│   ├── test_analytics.py
│   └── ...
│
├── docs/
├── .gitignore
└── README.md
```

The raw dataset and generated reports are local runtime resources. The structure above highlights the main project components.

### Backend Modules

| Module | Responsibility |
|---|---|
| `data_exploration.py` | Dataset loading, workflow execution, and console reporting |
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

### Current Development Dataset

During development, the first 1,000 records from the `Year 2009-2010` worksheet are used for controlled testing and validation.

Full-dataset processing and performance optimization are planned for future development.

---

## Data Quality and Cleaning Results

The following results were obtained from the current 1,000-record development sample.

### Initial Data Quality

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

### Cleaning Pipeline Results

| Metric | Result |
|---|---:|
| Original records | 1,000 |
| Cleaned records | 926 |
| Removed records | 74 |
| Data retention rate | 92.60% |
| Remaining duplicate records | 0 |

Missing customer identifiers are retained under the current cleaning configuration. Customer-specific analytics exclude unknown customer identifiers where applicable.

---

## Analytics Engine

The analytics engine contains reusable functions for calculating business performance indicators from cleaned transactional data.

### Sales and Product Analytics

| Metric | Description |
|---|---|
| Total Revenue | Total sales revenue |
| Average Order Value | Average revenue per order |
| Total Orders | Number of unique orders |
| Total Units Sold | Total quantity of products sold |
| Average Items per Order | Average product quantity per order |
| Top Revenue Products | Products ranked by generated revenue |

The console reporting workflow also displays the top-selling products ranked by quantity.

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

### Time-Series Analytics

| Metric | Description |
|---|---|
| Daily Revenue | Revenue aggregated by day |
| Monthly Revenue | Revenue aggregated by month |
| Daily Orders | Unique orders aggregated by day |
| Monthly Orders | Unique orders aggregated by month |
| Monthly AOV | Average order value for each month |
| Monthly Units Sold | Product quantity aggregated by month |
| Monthly Revenue Growth | Month-over-month revenue change |

**Total structured sales metrics: 23**

---

## Sample Business Insights

The following results were generated from the cleaned development sample.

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

### Monthly Performance

| Month | Revenue | Orders | AOV | Units Sold | Revenue Growth |
|---|---:|---:|---:|---:|---|
| 2009-12 | 21,969.14 | 41 | 535.83 | 11,170 | N/A |

These results represent the current development sample, not the complete retail dataset or the full monthly business performance.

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
- Missing and invalid dates
- Decimal rounding

Undefined growth rates are preserved rather than incorrectly replaced with zero.

| Layer | Undefined Growth Representation |
|---|---|
| Pandas analytics | NaN |
| Python sales summary | None |
| JSON report | null |
| Console output | N/A |

This distinction ensures that unavailable growth calculations are not confused with an actual zero-percent change.

---

## JSON Report Example

InsightAI generates structured reports suitable for future API, dashboard, and AI integrations.

The following example contains selected fields from the generated sales metrics.

```json
{
    "sales_metrics": {
        "total_revenue": 21969.14,
        "average_order_value": 535.83,
        "total_orders": 41,
        "total_units_sold": 11170,
        "total_customers": 37,
        "repeat_customers": 3,
        "repeat_customer_rate": 8.11,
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
                "GrowthRate": null
            }
        ]
    }
}
```

The complete report is generated at:

```text
reports/data_quality_report.json
```

---

## Testing and Quality Assurance

Automated testing is a core part of the development process.

The project currently has **277 passing automated tests**.

### Testing Coverage Areas

- Data quality calculations
- Transaction classification
- Data cleaning operations
- Pipeline behavior
- Sales KPI calculations
- Customer analytics
- Time-series aggregations
- Required-column validation
- Missing value handling
- Invalid date handling
- Empty DataFrame handling
- Zero denominator handling
- Decimal rounding
- Chronological sorting
- Input data integrity
- Sales summary schema validation
- Integration value testing
- Cross-metric consistency
- JSON serialization
- JSON round-trip validation

Parameterized tests are used to validate multiple input scenarios while minimizing duplicated test code.

Strict JSON serialization is tested using:

```python
json.dumps(summary, allow_nan=False)
```

This helps identify invalid non-finite numerical values before future API integration.

### Latest Verified Test Result

```text
277 passed
```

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

```bash
python -m pip install pandas numpy openpyxl pytest
```

### 5. Prepare the Dataset

Download the Online Retail II dataset and place the Excel file in:

```text
data/raw/online_retail_II.xlsx
```

### 6. Run the Analysis Pipeline

```bash
python -m backend.data_exploration
```

The program performs data exploration, quality assessment, cleaning, analytics, and report generation.

### 7. Run Automated Tests

```bash
python -m pytest tests/ -v
```

---

## Development Roadmap

### Phase 1 — Project Foundation

- [x] Repository initialization
- [x] Virtual environment setup
- [x] Modular backend architecture
- [x] Dataset exploration
- [x] Project documentation

### Phase 2 — Data Quality and Preprocessing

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
- [x] Daily and monthly revenue analytics
- [x] Daily and monthly order analytics
- [x] Monthly average order value
- [x] Monthly units sold
- [x] Month-over-month revenue growth
- [ ] Additional analytical metrics
- [ ] Full-dataset validation
- [ ] Performance optimization

### Phase 4 — API and SQL Integration

- [ ] FastAPI backend
- [ ] CSV and Excel upload endpoints
- [ ] Dataset schema validation
- [ ] DuckDB integration
- [ ] SQL-based analytical queries
- [ ] API response validation

### Phase 5 — Visualization and Dashboard

- [ ] Interactive KPI dashboard
- [ ] Revenue trend visualization
- [ ] Customer behavior visualization
- [ ] Product performance charts
- [ ] Dynamic filtering
- [ ] User-friendly web interface

### Phase 6 — Artificial Intelligence Integration

- [ ] Natural-language data queries
- [ ] LLM integration
- [ ] AI-generated analytical explanations
- [ ] Context-aware business insights
- [ ] Analytical result validation
- [ ] AI response evaluation

### Phase 7 — Deployment and Production Readiness

- [ ] Continuous integration
- [ ] Containerization
- [ ] Logging and monitoring
- [ ] Security improvements
- [ ] Deployment
- [ ] End-to-end testing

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
- Incremental development

The project prioritizes analytical correctness before introducing AI-generated interpretations.

---

## Current Limitations

- The current implementation is designed around the Online Retail II dataset schema.
- Development results are based on a limited 1,000-record sample.
- Full-dataset scalability has not yet been validated.
- The analytics engine does not yet provide a public REST API.
- Interactive dashboards and natural-language interfaces are not yet implemented.
- LLM integration is planned for a future development phase.

---

## Documentation

Project documentation is maintained in the `docs/` directory.

Documentation supports the development process through technical notes, implementation decisions, progress tracking, testing strategies, and future development planning.

---

## Author

**Duygu Ozturk**

Computer Engineering Graduate

Interested in Artificial Intelligence, Machine Learning, Data Analytics, and Software Engineering.

GitHub: https://github.com/dygozturk

---

*InsightAI is an independently developed portfolio project focused on building a reliable foundation for intelligent, data-driven decision support.*
