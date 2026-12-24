import pytest

from pydantic import ValidationError

from backend.api.schemas import QueryResponse


@pytest.fixture
def query_response_payload():
    return {
        "metadata": {
            "source": "sample.csv",
            "raw_rows": 6,
            "cleaned_rows": 3,
            "result_rows": 2,
        },
        "query_plan": {
            "metric": "total_revenue",
            "group_by": "country",
            "filters": {
                "country": None,
                "stock_code": None,
            },
            "sort_direction": "desc",
            "limit": 2,
        },
        "columns": [
            "country",
            "total_revenue",
        ],
        "rows": [
            {
                "country": "France",
                "total_revenue": 30.0,
            },
            {
                "country": "Turkey",
                "total_revenue": 17.0,
            },
        ],
    }


def test_query_response_valid_grouped(
    query_response_payload,
):
    response = QueryResponse.model_validate(
        query_response_payload
    )

    assert response.model_dump(
        mode="json"
    ) == query_response_payload


@pytest.mark.parametrize(
    "metric,value",
    [
        ("row_count", 3),
        ("total_revenue", 47.0),
        ("total_orders", 3),
        ("total_units_sold", 6),
    ],
)
def test_query_response_valid_scalar(
    query_response_payload,
    metric,
    value,
):
    payload = query_response_payload

    payload["metadata"]["result_rows"] = 1

    payload["query_plan"]["metric"] = metric

    payload["query_plan"]["group_by"] = None

    payload["columns"] = [metric]

    payload["rows"] = [{metric: value}]

    response = QueryResponse.model_validate(
        payload
    )

    assert response.rows == [{metric: value}]


def test_query_response_null_dimension(
    query_response_payload,
):
    query_response_payload["rows"][0][
        "country"
    ] = None

    response = QueryResponse.model_validate(
        query_response_payload
    )

    assert response.rows[0]["country"] is None


def test_query_response_empty_result(
    query_response_payload,
):
    query_response_payload["rows"] = []

    query_response_payload["metadata"][
        "result_rows"
    ] = 0

    response = QueryResponse.model_validate(
        query_response_payload
    )

    assert response.rows == []


def test_query_response_json_schema():
    schema = QueryResponse.model_json_schema()

    assert set(schema["properties"]) == {
        "metadata",
        "query_plan",
        "columns",
        "rows",
    }


@pytest.mark.parametrize(
    "location,value,message",
    [
        (
            ("columns",),
            ["total_revenue", "country"],
            "Result columns do not match query plan",
        ),
        (
            ("metadata", "cleaned_rows"),
            7,
            "Cleaned rows exceed raw rows",
        ),
        (
            ("metadata", "result_rows"),
            1,
            "Result row count mismatch",
        ),
        (
            ("query_plan", "limit"),
            1,
            "Result exceeds query limit",
        ),
        (
            ("rows", 0),
            {"total_revenue": 30.0},
            "Result row columns mismatch",
        ),
        (
            ("rows", 0, "row_count"),
            1,
            "Result row columns mismatch",
        ),
        (
            ("rows", 0, "total_revenue"),
            "30.0",
            "Metric value must be numeric",
        ),
        (
            ("rows", 0, "total_revenue"),
            None,
            "Metric value must be numeric",
        ),
        (
            ("rows", 0, "country"),
            123,
            "Dimension value must be text or null",
        ),
    ],
)
def test_query_response_inconsistent_results(
    query_response_payload,
    location,
    value,
    message,
):
    target = query_response_payload

    for key in location[:-1]:
        target = target[key]

    target[location[-1]] = value

    with pytest.raises(
        ValidationError,
        match=message,
    ):
        QueryResponse.model_validate(
            query_response_payload
        )


@pytest.mark.parametrize(
    "location,value",
    [
        (("metadata", "raw_rows"), -1),
        (("metadata", "result_rows"), "2"),
        (("metadata", "source"), ""),
        (("unknown_field",), "value"),
        (("metadata", "unknown_field"), 1),
        (("columns",), ["unsupported"]),
        (("query_plan", "metric"), "invalid"),
        (("rows", 0, "total_revenue"), True),
        (("rows", 0, "total_revenue"), float("inf")),
        (("rows", 0, "total_revenue"), float("nan")),
    ],
)
def test_query_response_invalid_fields(
    query_response_payload,
    location,
    value,
):
    target = query_response_payload

    for key in location[:-1]:
        target = target[key]

    target[location[-1]] = value

    with pytest.raises(ValidationError):
        QueryResponse.model_validate(
            query_response_payload
        )
