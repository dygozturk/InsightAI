from dataclasses import FrozenInstanceError

import pytest

from pydantic import ValidationError

from backend.query_plan import (
    QueryPlan,
    QueryFilters,
    DEFAULT_QUERY_LIMIT,
    MAX_QUERY_LIMIT,
)

from backend.query_builder import (
    CompiledQuery,
    build_query,
)


@pytest.mark.parametrize(
    "metric, expression, columns",
    [
        (
            "row_count",
            "COUNT(*)",
            (),
        ),
        (
            "total_revenue",
            'COALESCE(SUM(CAST("Quantity" AS DOUBLE) '
            '* CAST("Price" AS DOUBLE)), 0.0)',
            ("Quantity", "Price"),
        ),
        (
            "total_orders",
            'COUNT(DISTINCT "Invoice")',
            ("Invoice",),
        ),
        (
            "total_units_sold",
            'COALESCE(SUM("Quantity"), 0)',
            ("Quantity",),
        ),
    ],
)
def test_build_query_metrics(
    metric,
    expression,
    columns,
):
    result = build_query(
        QueryPlan(metric=metric)
    )

    assert isinstance(result, CompiledQuery)

    assert result.sql == (
        f'SELECT {expression} AS "{metric}" '
        "FROM sales LIMIT ?"
    )

    assert result.parameters == (
        DEFAULT_QUERY_LIMIT,
    )

    assert result.required_columns == columns


@pytest.mark.parametrize(
    "dimension,column",
    [
        ("country", "Country"),
        ("stock_code", "StockCode"),
    ],
)
@pytest.mark.parametrize(
    "direction",
    ["asc", "desc"],
)
def test_build_query_grouping(
    dimension,
    column,
    direction,
):
    plan = QueryPlan(
        metric="row_count",
        group_by=dimension,
        sort_direction=direction,
        limit=5,
    )

    result = build_query(plan)

    assert result.sql == (
        f'SELECT "{column}" AS "{dimension}", '
        'COUNT(*) AS "row_count" FROM sales '
        f'GROUP BY "{column}" '
        f'ORDER BY "row_count" {direction.upper()} '
        f'NULLS LAST, "{dimension}" ASC NULLS LAST '
        "LIMIT ?"
    )

    assert result.parameters == (5,)

    assert result.required_columns == (column,)


@pytest.mark.parametrize(
    "filters,conditions,parameters,columns",
    [
        (
            {},
            "",
            (),
            (),
        ),
        (
            {"country": "Turkey"},
            ' WHERE "Country" = ?',
            ("Turkey",),
            ("Country",),
        ),
        (
            {"stock_code": "001"},
            ' WHERE "StockCode" = ?',
            ("001",),
            ("StockCode",),
        ),
        (
            {
                "country": "Turkey",
                "stock_code": "001",
            },
            ' WHERE "Country" = ? AND "StockCode" = ?',
            ("Turkey", "001"),
            ("Country", "StockCode"),
        ),
    ],
)
def test_build_query_filters(
    filters,
    conditions,
    parameters,
    columns,
):
    plan = QueryPlan(
        metric="row_count",
        filters=filters,
        limit=20,
    )

    result = build_query(plan)

    assert result.sql == (
        'SELECT COUNT(*) AS "row_count" FROM sales'
        f"{conditions} LIMIT ?"
    )

    assert result.parameters == parameters + (20,)

    assert result.required_columns == columns


def test_build_query_grouping_and_filters():
    plan = QueryPlan(
        metric="total_orders",
        group_by="country",
        filters={
            "country": "Turkey",
            "stock_code": "001",
        },
        limit=10,
    )

    result = build_query(plan)

    assert result.sql == (
        'SELECT "Country" AS "country", '
        'COUNT(DISTINCT "Invoice") AS "total_orders" '
        'FROM sales '
        'WHERE "Country" = ? AND "StockCode" = ? '
        'GROUP BY "Country" '
        'ORDER BY "total_orders" DESC NULLS LAST, '
        '"country" ASC NULLS LAST LIMIT ?'
    )

    assert result.parameters == (
        "Turkey",
        "001",
        10,
    )

    assert result.required_columns == (
        "Invoice",
        "Country",
        "StockCode",
    )


def test_build_query_parameterized_filter():
    value = "Cote d'Ivoire"

    plan = QueryPlan(
        metric="row_count",
        filters={"country": value},
    )

    result = build_query(plan)

    assert value not in result.sql

    assert '"Country" = ?' in result.sql

    assert result.parameters == (
        value,
        DEFAULT_QUERY_LIMIT,
    )


@pytest.mark.parametrize(
    "limit",
    [1, MAX_QUERY_LIMIT],
)
def test_build_query_limit_boundaries(limit):
    result = build_query(
        QueryPlan(
            metric="row_count",
            limit=limit,
        )
    )

    assert result.sql.endswith("LIMIT ?")

    assert result.parameters == (limit,)


@pytest.mark.parametrize(
    "invalid_plan",
    [None, {}, [], "row_count"],
)
def test_build_query_invalid_input(invalid_plan):
    with pytest.raises(
        TypeError,
        match="Input must be a QueryPlan",
    ):
        build_query(invalid_plan)


@pytest.mark.parametrize(
    "update",
    [
        {"metric": "invalid"},
        {"group_by": "invalid"},
        {"sort_direction": "invalid"},
        {"limit": MAX_QUERY_LIMIT + 1},
    ],
)
def test_build_query_revalidates_model(update):
    plan = QueryPlan(
        metric="row_count"
    ).model_copy(
        update=update,
    )

    with pytest.raises(ValidationError):
        build_query(plan)


def test_build_query_revalidates_filters():
    filters = QueryFilters().model_copy(
        update={"country": 123}
    )

    plan = QueryPlan(
        metric="row_count"
    ).model_copy(
        update={"filters": filters}
    )

    with pytest.raises(ValidationError):
        build_query(plan)


def test_compiled_query_is_immutable():
    result = build_query(
        QueryPlan(metric="row_count")
    )

    with pytest.raises(FrozenInstanceError):
        result.sql = "SELECT 1"
