import pytest

from pydantic import ValidationError

from backend.api.schemas import AnalysisResponse


@pytest.fixture
def analysis_payload():
    return {
        "metadata": {
            "generated_at": "2026-12-17T16:00:00+00:00",
            "source": "sample.csv",
            "report_type": "data_quality",
            "sample_size": 3,
        },
        "quality_metrics": {
            "total_rows": 3,
            "total_columns": 10,
            "missing_values": 0,
            "duplicate_rows": 0,
            "invalid_quantity": 0,
            "invalid_price": 0,
        },
        "cleaning_metrics": {
            "raw_rows": 3,
            "cleaned_rows": 3,
            "removed_rows": 0,
            "retention_rate": 100.0,
            "remaining_duplicates": 0,
            "remaining_missing_customers": 0,
        },
        "sales_metrics": {
            "total_revenue": 26.0,
            "average_order_value": 13.0,
            "total_orders": 2,
            "top_selling_products": [
                {
                    "StockCode": "85048",
                    "Description": "Kalem",
                    "Quantity": 6,
                }
            ],
            "top_revenue_products": [
                {
                    "StockCode": "85048",
                    "Description": "Kalem",
                    "Revenue": 21.0,
                }
            ],
            "total_units_sold": 7,
            "average_items_per_order": 3.5,
            "total_customers": 2,
            "average_orders_per_customer": 1.0,
            "repeat_customers": 0,
            "repeat_customer_rate": 0.0,
            "average_revenue_per_customer": 13.0,
            "top_revenue_customers": [
                {
                    "Customer ID": "102",
                    "Revenue": 14.0,
                }
            ],
            "top_customer_revenue_share": 100.0,
            "average_units_per_customer": 3.5,
            "single_purchase_customers": 2,
            "single_purchase_customer_rate": 100.0,
            "daily_revenue": [
                {"Date": "2009-12-01", "Revenue": 12.0},
            ],
            "monthly_revenue": [
                {"Month": "2009-12", "Revenue": 26.0},
            ],
            "monthly_orders": [
                {"Month": "2009-12", "Orders": 2},
            ],
            "daily_orders": [
                {"Date": "2009-12-01", "Orders": 1},
            ],
            "monthly_aov": [
                {"Month": "2009-12", "AOV": 13.0},
            ],
            "monthly_units_sold": [
                {"Month": "2009-12", "Units": 7},
            ],
            "monthly_revenue_growth": [
                {
                    "Month": "2009-12",
                    "GrowthRate": None,
                    "GrowthStatus": "no_previous_month",
                    "IsComparable": False,
                }
            ],
            "customer_data_coverage": 100.0,
            "customer_revenue_coverage": 100.0,
            "time_series_coverage": {
                "start_date": "2009-12-01",
                "end_date": "2009-12-02",
                "observed_months": 1,
                "expected_months": 1,
                "missing_month_count": 0,
                "missing_months": [],
                "monthly_coverage_rate": 100.0,
                "partial_month_count": 1,
                "partial_months": ["2009-12"],
            },
        },
    }


def test_valid_analysis_response(analysis_payload):
    result = AnalysisResponse.model_validate(
        analysis_payload
    )

    assert result.model_dump(
        by_alias=True
    ) == analysis_payload


@pytest.mark.parametrize(
    "section",
    [
        "metadata",
        "quality_metrics",
        "cleaning_metrics",
        "sales_metrics",
    ],
)
def test_analysis_missing_section(
    analysis_payload,
    section,
):
    del analysis_payload[section]

    with pytest.raises(ValidationError) as exc_info:
        AnalysisResponse.model_validate(
            analysis_payload
        )

    assert exc_info.value.errors()[0]["loc"] == (
        section,
    )

@pytest.mark.parametrize(
    "section,field,value",
    [
        ("metadata", "generated_at", ""),
        ("metadata", "source", ""),
        ("metadata", "report_type", "unknown"),
        ("metadata", "sample_size", 0),

        ("quality_metrics", "total_rows", 0),
        ("quality_metrics", "total_columns", -1),
        ("quality_metrics", "missing_values", -1),
        ("quality_metrics", "duplicate_rows", -1),
        ("quality_metrics", "invalid_quantity", -1),
        ("quality_metrics", "invalid_price", -1),

        ("cleaning_metrics", "raw_rows", 0),
        ("cleaning_metrics", "cleaned_rows", -1),
        ("cleaning_metrics", "removed_rows", -1),
        ("cleaning_metrics", "retention_rate", -1),
        ("cleaning_metrics", "retention_rate", 101),
        ("cleaning_metrics", "remaining_duplicates", -1),
        (
            "cleaning_metrics",
            "remaining_missing_customers",
            -1,
        ),
    ],
)
def test_analysis_invalid_values(
    analysis_payload,
    section,
    field,
    value,
):
    analysis_payload[section][field] = value

    with pytest.raises(ValidationError) as exc_info:
        AnalysisResponse.model_validate(
            analysis_payload
        )

    assert exc_info.value.errors()[0]["loc"] == (
        section,
        field,
    )

@pytest.mark.parametrize(
    "section",
    [
        None,
        "metadata",
        "quality_metrics",
        "cleaning_metrics",
    ],
)
def test_analysis_extra_fields(
    analysis_payload,
    section,
):
    if section is None:
        target = analysis_payload
        expected_location = ("unexpected_field",)
    else:
        target = analysis_payload[section]
        expected_location = (
            section,
            "unexpected_field",
        )

    target["unexpected_field"] = "unexpected value"

    with pytest.raises(ValidationError) as exc_info:
        AnalysisResponse.model_validate(
            analysis_payload
        )

    error = exc_info.value.errors()[0]

    assert error["type"] == "extra_forbidden"
    assert error["loc"] == expected_location

@pytest.mark.parametrize(
    "field,value,error_type",
    [
        ("total_revenue", -1, "greater_than_equal"),
        ("average_order_value", -1, "greater_than_equal"),
        ("total_orders", -1, "greater_than_equal"),
        ("total_units_sold", -1, "greater_than_equal"),
        ("average_items_per_order", -1, "greater_than_equal"),
        ("total_customers", -1, "greater_than_equal"),
        ("average_orders_per_customer", -1, "greater_than_equal"),
        ("repeat_customers", -1, "greater_than_equal"),
        ("repeat_customer_rate", -1, "greater_than_equal"),
        ("average_revenue_per_customer", -1, "greater_than_equal"),
        ("top_customer_revenue_share", -1, "greater_than_equal"),
        ("average_units_per_customer", -1, "greater_than_equal"),
        ("single_purchase_customers", -1, "greater_than_equal"),
        ("single_purchase_customer_rate", -1, "greater_than_equal"),
        ("customer_data_coverage", -1, "greater_than_equal"),
        ("customer_revenue_coverage", -1, "greater_than_equal"),

        ("repeat_customer_rate", 101, "less_than_equal"),
        ("top_customer_revenue_share", 101, "less_than_equal"),
        ("single_purchase_customer_rate", 101, "less_than_equal"),
        ("customer_data_coverage", 101, "less_than_equal"),
        ("customer_revenue_coverage", 101, "less_than_equal"),
    ],
)
def test_sales_metrics_invalid_numeric_values(
    analysis_payload,
    field,
    value,
    error_type,
):
    analysis_payload["sales_metrics"][field] = value

    with pytest.raises(ValidationError) as exc_info:
        AnalysisResponse.model_validate(
            analysis_payload
        )

    error = exc_info.value.errors()[0]

    assert error["loc"] == (
        "sales_metrics",
        field,
    )

    assert error["type"] == error_type

@pytest.mark.parametrize(
    "field",
    [
        "total_revenue",
        "average_order_value",
        "average_items_per_order",
        "average_orders_per_customer",
        "average_revenue_per_customer",
        "average_units_per_customer",
        "repeat_customer_rate",
        "top_customer_revenue_share",
        "single_purchase_customer_rate",
        "customer_data_coverage",
        "customer_revenue_coverage",
    ],
)
@pytest.mark.parametrize(
    "value",
    [
        pytest.param(float("nan"), id="nan"),
        pytest.param(float("inf"), id="positive_infinity"),
        pytest.param(float("-inf"), id="negative_infinity"),
    ],
)
def test_sales_metrics_non_finite_values(
    analysis_payload,
    field,
    value,
):
    analysis_payload["sales_metrics"][field] = value

    with pytest.raises(ValidationError) as exc_info:
        AnalysisResponse.model_validate(
            analysis_payload
        )

    error = exc_info.value.errors()[0]

    assert error["loc"] == (
        "sales_metrics",
        field,
    )

    assert error["type"] == "finite_number"

@pytest.mark.parametrize(
    "field,value",
    [
        ("total_revenue", 0),
        ("average_order_value", 0),
        ("total_orders", 0),
        ("total_units_sold", 0),
        ("average_items_per_order", 0),
        ("total_customers", 0),
        ("average_orders_per_customer", 0),
        ("repeat_customers", 0),
        ("repeat_customer_rate", 0),
        ("average_revenue_per_customer", 0),
        ("top_customer_revenue_share", 0),
        ("average_units_per_customer", 0),
        ("single_purchase_customers", 0),
        ("single_purchase_customer_rate", 0),
        ("customer_data_coverage", 0),
        ("customer_revenue_coverage", 0),

        ("repeat_customer_rate", 100),
        ("top_customer_revenue_share", 100),
        ("single_purchase_customer_rate", 100),
        ("customer_data_coverage", 100),
        ("customer_revenue_coverage", 100),
    ],
)
def test_sales_metrics_valid_boundaries(
    analysis_payload,
    field,
    value,
):
    analysis_payload["sales_metrics"][field] = value

    result = AnalysisResponse.model_validate(
        analysis_payload
    )

    assert getattr(result.sales_metrics, field) == value
@pytest.mark.parametrize(
    "field",
    [
        "total_orders",
        "total_units_sold",
        "total_customers",
        "repeat_customers",
        "single_purchase_customers",
    ],
)
def test_sales_metrics_fractional_counts(
    analysis_payload,
    field,
):
    analysis_payload["sales_metrics"][field] = 1.5

    with pytest.raises(ValidationError) as exc_info:
        AnalysisResponse.model_validate(
            analysis_payload
        )

    error = exc_info.value.errors()[0]

    assert error["loc"] == (
        "sales_metrics",
        field,
    )

    assert error["type"] == "int_from_float"

@pytest.mark.parametrize(
    "section,field,value,error_type",
    [
        ("top_selling_products", "Quantity", -1, "greater_than_equal"),
        ("top_revenue_products", "Revenue", -1, "greater_than_equal"),
        ("top_revenue_customers", "Revenue", -1, "greater_than_equal"),
        ("daily_revenue", "Revenue", -1, "greater_than_equal"),
        ("monthly_revenue", "Revenue", -1, "greater_than_equal"),
        ("monthly_orders", "Orders", -1, "greater_than_equal"),
        ("daily_orders", "Orders", -1, "greater_than_equal"),
        ("monthly_aov", "AOV", -1, "greater_than_equal"),
        ("monthly_units_sold", "Units", -1, "greater_than_equal"),

        ("monthly_revenue_growth", "GrowthRate", float("nan"), "finite_number"),
        ("monthly_revenue_growth", "GrowthRate", float("inf"), "finite_number"),
        ("monthly_revenue_growth", "GrowthRate", float("-inf"), "finite_number"),
        ("monthly_revenue_growth", "GrowthStatus", "unknown", "literal_error"),
    ],
)
def test_sales_metrics_invalid_nested_values(
    analysis_payload,
    section,
    field,
    value,
    error_type,
):
    analysis_payload["sales_metrics"][section][0][field] = value

    with pytest.raises(ValidationError) as exc_info:
        AnalysisResponse.model_validate(
            analysis_payload
        )

    error = exc_info.value.errors()[0]

    assert error["loc"] == (
        "sales_metrics",
        section,
        0,
        field,
    )

    assert error["type"] == error_type

@pytest.mark.parametrize(
    "field,value,error_type",
    [
        ("observed_months", -1, "greater_than_equal"),
        ("expected_months", -1, "greater_than_equal"),
        ("missing_month_count", -1, "greater_than_equal"),
        ("partial_month_count", -1, "greater_than_equal"),
        ("monthly_coverage_rate", -1, "greater_than_equal"),
        ("monthly_coverage_rate", 101, "less_than_equal"),
        ("monthly_coverage_rate", float("nan"), "finite_number"),
        ("monthly_coverage_rate", float("inf"), "finite_number"),
        ("monthly_coverage_rate", float("-inf"), "finite_number"),
    ],
)
def test_time_series_coverage_invalid_values(
    analysis_payload,
    field,
    value,
    error_type,
):
    coverage = analysis_payload["sales_metrics"]["time_series_coverage"]
    coverage[field] = value

    with pytest.raises(ValidationError) as exc_info:
        AnalysisResponse.model_validate(
            analysis_payload
        )

    error = exc_info.value.errors()[0]

    assert error["loc"] == (
        "sales_metrics",
        "time_series_coverage",
        field,
    )

    assert error["type"] == error_type

@pytest.mark.parametrize("value", [0, 100])
def test_time_series_coverage_valid_boundaries(
    analysis_payload,
    value,
):
    coverage = analysis_payload["sales_metrics"]["time_series_coverage"]
    coverage["monthly_coverage_rate"] = value

    result = AnalysisResponse.model_validate(
        analysis_payload
    )

    assert (
        result.sales_metrics.time_series_coverage.monthly_coverage_rate
        == value
    )

def test_time_series_coverage_empty_period(
    analysis_payload,
):
    analysis_payload["sales_metrics"]["time_series_coverage"] = {
        "start_date": None,
        "end_date": None,
        "observed_months": 0,
        "expected_months": 0,
        "missing_month_count": 0,
        "missing_months": [],
        "monthly_coverage_rate": 0,
        "partial_month_count": 0,
        "partial_months": [],
    }

    result = AnalysisResponse.model_validate(
        analysis_payload
    )

    coverage = result.sales_metrics.time_series_coverage

    assert coverage.start_date is None
    assert coverage.end_date is None
    assert coverage.observed_months == 0
    assert coverage.expected_months == 0
    assert coverage.missing_months == []
    assert coverage.partial_months == []

@pytest.mark.parametrize(
    "field",
    [
        "total_revenue",
        "average_order_value",
        "total_orders",
        "top_selling_products",
        "top_revenue_products",
        "total_units_sold",
        "average_items_per_order",
        "total_customers",
        "average_orders_per_customer",
        "repeat_customers",
        "repeat_customer_rate",
        "average_revenue_per_customer",
        "top_revenue_customers",
        "top_customer_revenue_share",
        "average_units_per_customer",
        "single_purchase_customers",
        "single_purchase_customer_rate",
        "daily_revenue",
        "monthly_revenue",
        "monthly_orders",
        "daily_orders",
        "monthly_aov",
        "monthly_units_sold",
        "monthly_revenue_growth",
        "customer_data_coverage",
        "customer_revenue_coverage",
        "time_series_coverage",
    ],
)
def test_sales_metrics_missing_fields(
    analysis_payload,
    field,
):
    del analysis_payload["sales_metrics"][field]

    with pytest.raises(ValidationError) as exc_info:
        AnalysisResponse.model_validate(
            analysis_payload
        )

    error = exc_info.value.errors()[0]

    assert error["loc"] == (
        "sales_metrics",
        field,
    )

    assert error["type"] == "missing"

@pytest.mark.parametrize(
    "path",
    [
        (),
        ("top_selling_products", 0),
        ("top_revenue_products", 0),
        ("top_revenue_customers", 0),
        ("daily_revenue", 0),
        ("monthly_revenue", 0),
        ("monthly_orders", 0),
        ("daily_orders", 0),
        ("monthly_aov", 0),
        ("monthly_units_sold", 0),
        ("monthly_revenue_growth", 0),
        ("time_series_coverage",),
    ],
)
def test_sales_metrics_extra_fields(
    analysis_payload,
    path,
):
    target = analysis_payload["sales_metrics"]

    for key in path:
        target = target[key]

    target["unexpected_field"] = "unexpected value"

    with pytest.raises(ValidationError) as exc_info:
        AnalysisResponse.model_validate(
            analysis_payload
        )

    error = exc_info.value.errors()[0]

    assert error["loc"] == (
        "sales_metrics",
        *path,
        "unexpected_field",
    )

    assert error["type"] == "extra_forbidden"

@pytest.mark.parametrize(
    "section,field",
    [
        ("top_selling_products", "StockCode"),
        ("top_selling_products", "Description"),
        ("top_selling_products", "Quantity"),

        ("top_revenue_products", "StockCode"),
        ("top_revenue_products", "Description"),
        ("top_revenue_products", "Revenue"),

        ("top_revenue_customers", "Customer ID"),
        ("top_revenue_customers", "Revenue"),

        ("daily_revenue", "Date"),
        ("daily_revenue", "Revenue"),

        ("monthly_revenue", "Month"),
        ("monthly_revenue", "Revenue"),

        ("monthly_orders", "Month"),
        ("monthly_orders", "Orders"),

        ("daily_orders", "Date"),
        ("daily_orders", "Orders"),

        ("monthly_aov", "Month"),
        ("monthly_aov", "AOV"),

        ("monthly_units_sold", "Month"),
        ("monthly_units_sold", "Units"),

        ("monthly_revenue_growth", "Month"),
        ("monthly_revenue_growth", "GrowthRate"),
        ("monthly_revenue_growth", "GrowthStatus"),
        ("monthly_revenue_growth", "IsComparable"),

        ("time_series_coverage", "start_date"),
        ("time_series_coverage", "end_date"),
        ("time_series_coverage", "observed_months"),
        ("time_series_coverage", "expected_months"),
        ("time_series_coverage", "missing_month_count"),
        ("time_series_coverage", "missing_months"),
        ("time_series_coverage", "monthly_coverage_rate"),
        ("time_series_coverage", "partial_month_count"),
        ("time_series_coverage", "partial_months"),
    ],
)
def test_sales_metrics_missing_nested_fields(
    analysis_payload,
    section,
    field,
):
    target = analysis_payload["sales_metrics"][section]

    if isinstance(target, list):
        target = target[0]
        expected_location = (
            "sales_metrics",
            section,
            0,
            field,
        )
    else:
        expected_location = (
            "sales_metrics",
            section,
            field,
        )

    del target[field]

    with pytest.raises(ValidationError) as exc_info:
        AnalysisResponse.model_validate(
            analysis_payload
        )

    error = exc_info.value.errors()[0]

    assert error["loc"] == expected_location
    assert error["type"] == "missing"

@pytest.mark.parametrize(
    "rate,status,comparable",
    [
        (None, "no_previous_month", False),
        (None, "missing_previous_month", False),
        (None, "zero_previous_revenue", False),
        (None, "partial_period", False),
        (-25.0, "comparable", True),
        (0.0, "comparable", True),
        (50.0, "comparable", True),
        (150.0, "comparable", True),
    ],
)
def test_sales_metrics_valid_growth_scenarios(
    analysis_payload,
    rate,
    status,
    comparable,
):
    growth = analysis_payload["sales_metrics"]["monthly_revenue_growth"][0]

    growth["GrowthRate"] = rate
    growth["GrowthStatus"] = status
    growth["IsComparable"] = comparable

    result = AnalysisResponse.model_validate(
        analysis_payload
    )

    validated = result.sales_metrics.monthly_revenue_growth[0]

    assert validated.growth_rate == rate
    assert validated.growth_status == status
    assert validated.is_comparable == comparable

@pytest.mark.parametrize(
    "section",
    [
        "top_selling_products",
        "top_revenue_products",
    ],
)
def test_sales_metrics_nullable_description(
    analysis_payload,
    section,
):
    analysis_payload["sales_metrics"][section][0]["Description"] = None

    result = AnalysisResponse.model_validate(
        analysis_payload
    )

    products = getattr(result.sales_metrics, section)

    assert products[0].description is None

def test_sales_metrics_alias_serialization(
    analysis_payload,
):
    result = AnalysisResponse.model_validate(
        analysis_payload
    )

    assert (
        result.sales_metrics.top_selling_products[0].stock_code
        == "85048"
    )

    assert (
        result.sales_metrics.top_revenue_customers[0].customer_id
        == "102"
    )

    aliased = result.model_dump(by_alias=True)
    standard = result.model_dump(by_alias=False)

    assert aliased == analysis_payload

    product = standard["sales_metrics"]["top_selling_products"][0]

    assert product["stock_code"] == "85048"
    assert "StockCode" not in product

def test_sales_metrics_empty_lists(
    analysis_payload,
):
    list_fields = [
        "top_selling_products",
        "top_revenue_products",
        "top_revenue_customers",
        "daily_revenue",
        "monthly_revenue",
        "monthly_orders",
        "daily_orders",
        "monthly_aov",
        "monthly_units_sold",
        "monthly_revenue_growth",
    ]

    for field in list_fields:
        analysis_payload["sales_metrics"][field] = []

    result = AnalysisResponse.model_validate(
        analysis_payload
    )

    for field in list_fields:
        assert getattr(result.sales_metrics, field) == []
