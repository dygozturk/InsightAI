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
