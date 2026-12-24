import pytest

from pydantic import ValidationError

from backend.query_plan import (
    QueryPlan,
    QueryFilters,
    DEFAULT_QUERY_LIMIT,
    MAX_QUERY_LIMIT,
)


def test_query_plan_defaults():
    plan = QueryPlan(metric="total_revenue")

    assert plan.metric == "total_revenue"
    assert plan.group_by is None
    assert plan.filters.country is None
    assert plan.filters.stock_code is None
    assert plan.sort_direction == "desc"
    assert plan.limit == DEFAULT_QUERY_LIMIT


@pytest.mark.parametrize(
    "metric",
    [
        "row_count",
        "total_revenue",
        "total_orders",
        "total_units_sold",
    ],
)
def test_query_plan_valid_metrics(metric):
    plan = QueryPlan(metric=metric)

    assert plan.metric == metric


@pytest.mark.parametrize(
    "dimension",
    [
        None,
        "country",
        "stock_code",
    ],
)
def test_query_plan_valid_dimensions(dimension):
    plan = QueryPlan(
        metric="total_revenue",
        group_by=dimension,
    )

    assert plan.group_by == dimension


@pytest.mark.parametrize(
    "direction",
    ["asc", "desc"],
)
def test_query_plan_valid_sort_direction(direction):
    plan = QueryPlan(
        metric="total_revenue",
        sort_direction=direction,
    )

    assert plan.sort_direction == direction


@pytest.mark.parametrize(
    "limit",
    [1, DEFAULT_QUERY_LIMIT, MAX_QUERY_LIMIT],
)
def test_query_plan_valid_limits(limit):
    plan = QueryPlan(
        metric="total_revenue",
        limit=limit,
    )

    assert plan.limit == limit


def test_query_plan_filters():
    plan = QueryPlan(
        metric="total_revenue",
        filters={
            "country": "Turkey",
            "stock_code": "001",
        },
    )

    assert isinstance(plan.filters, QueryFilters)
    assert plan.filters.country == "Turkey"
    assert plan.filters.stock_code == "001"


def test_query_plan_filter_whitespace():
    filters = QueryFilters(
        country="  Turkey  ",
        stock_code="  001  ",
    )

    assert filters.country == "Turkey"
    assert filters.stock_code == "001"


@pytest.mark.parametrize(
    "values",
    [
        {"metric": "unknown"},
        {"metric": 123},
        {"group_by": "unknown"},
        {"group_by": 123},
        {"sort_direction": "invalid"},
        {"limit": 0},
        {"limit": -1},
        {"limit": MAX_QUERY_LIMIT + 1},
        {"limit": "10"},
        {"limit": 10.5},
        {"limit": True},
        {"limit": None},
        {"sql": "SELECT 1"},
        {"unknown_field": "value"},
        {"filters": None},
        {"filters": {"unknown_column": "value"}},
    ],
)
def test_query_plan_invalid_values(values):
    payload = {
        "metric": "total_revenue",
        **values,
    }

    with pytest.raises(ValidationError):
        QueryPlan.model_validate(payload)


def test_query_plan_missing_metric():
    with pytest.raises(ValidationError):
        QueryPlan.model_validate({})


@pytest.mark.parametrize(
    "filters",
    [
        {"country": ""},
        {"country": "   "},
        {"country": 123},
        {"country": "A" * 201},
        {"stock_code": ""},
        {"stock_code": "   "},
        {"stock_code": 123},
        {"stock_code": "A" * 201},
    ],
)
def test_query_plan_invalid_filters(filters):
    with pytest.raises(ValidationError):
        QueryPlan(
            metric="total_revenue",
            filters=filters,
        )


def test_query_plan_filter_special_characters():
    filters = QueryFilters(
        country="Cote d'Ivoire",
    )

    assert filters.country == "Cote d'Ivoire"


def test_query_plan_json_roundtrip():
    original = QueryPlan(
        metric="total_revenue",
        group_by="country",
        filters={"stock_code": "001"},
        sort_direction="asc",
        limit=25,
    )

    restored = QueryPlan.model_validate_json(
        original.model_dump_json()
    )

    assert restored == original


def test_query_plan_is_immutable():
    plan = QueryPlan(metric="total_revenue")

    with pytest.raises(ValidationError):
        plan.limit = 50


def test_query_filters_are_immutable():
    filters = QueryFilters(country="Turkey")

    with pytest.raises(ValidationError):
        filters.country = "France"


def test_query_plan_independent_default_filters():
    first = QueryPlan(metric="row_count")
    second = QueryPlan(metric="row_count")

    assert first.filters is not second.filters
