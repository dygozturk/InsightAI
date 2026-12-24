import pandas as pd
import pytest

from pydantic import ValidationError

import backend.sql_engine as sql_module

from backend.query_plan import QueryPlan

from backend.sql_engine import (
    execute_query_plan,
    execute_predefined_query,
)


@pytest.fixture
def query_dataset():
    return pd.DataFrame({
        "Invoice": [
            "001", "001", "002",
            "003", "004", "005",
        ],
        "StockCode": [
            "001", "002", "001",
            "002", "003", "003",
        ],
        "Country": [
            "Turkey",
            "Turkey",
            "France",
            "France",
            "Cote d'Ivoire",
            "Turkey",
        ],
        "Quantity": [2, 1, 4, 3, 1, 2],
        "Price": [3.5, 5.0, 3.5, 5.0, 10.0, 10.0],
    })


@pytest.mark.parametrize(
    "metric,expected",
    [
        ("row_count", 6),
        ("total_revenue", 71),
        ("total_orders", 5),
        ("total_units_sold", 13),
    ],
)
def test_execute_query_metrics(
    query_dataset,
    metric,
    expected,
):
    result = execute_query_plan(
        query_dataset,
        QueryPlan(metric=metric),
    )

    assert isinstance(result, pd.DataFrame)

    assert len(result) == 1

    assert result[metric].iloc[0] == pytest.approx(
        expected
    )


@pytest.mark.parametrize(
    "metric,dimension,direction,groups,values",
    [
        (
            "total_revenue",
            "country",
            "desc",
            ["Turkey", "France", "Cote d'Ivoire"],
            [32, 29, 10],
        ),
        (
            "total_revenue",
            "country",
            "asc",
            ["Cote d'Ivoire", "France", "Turkey"],
            [10, 29, 32],
        ),
        (
            "total_revenue",
            "stock_code",
            "desc",
            ["003", "001", "002"],
            [30, 21, 20],
        ),
        (
            "total_orders",
            "country",
            "desc",
            ["France", "Turkey", "Cote d'Ivoire"],
            [2, 2, 1],
        ),
    ],
)
def test_execute_query_grouping(
    query_dataset,
    metric,
    dimension,
    direction,
    groups,
    values,
):
    result = execute_query_plan(
        query_dataset,
        QueryPlan(
            metric=metric,
            group_by=dimension,
            sort_direction=direction,
        ),
    )

    assert result[dimension].tolist() == groups

    assert result[metric].tolist() == pytest.approx(
        values
    )


@pytest.mark.parametrize(
    "filters,expected",
    [
        ({"country": "Turkey"}, 32),
        ({"stock_code": "001"}, 21),
        (
            {
                "country": "Turkey",
                "stock_code": "001",
            },
            7,
        ),
        ({"country": "Cote d'Ivoire"}, 10),
    ],
)
def test_execute_query_filters(
    query_dataset,
    filters,
    expected,
):
    result = execute_query_plan(
        query_dataset,
        QueryPlan(
            metric="total_revenue",
            filters=filters,
        ),
    )

    assert result["total_revenue"].iloc[
        0
    ] == pytest.approx(expected)


@pytest.mark.parametrize(
    "metric",
    [
        "row_count",
        "total_revenue",
        "total_orders",
        "total_units_sold",
    ],
)
def test_execute_query_no_matching_rows(
    query_dataset,
    metric,
):
    result = execute_query_plan(
        query_dataset,
        QueryPlan(
            metric=metric,
            filters={"country": "Unknown"},
        ),
    )

    assert result[metric].iloc[0] == pytest.approx(0)


def test_execute_query_empty_group(
    query_dataset,
):
    result = execute_query_plan(
        query_dataset,
        QueryPlan(
            metric="row_count",
            group_by="country",
            filters={"country": "Unknown"},
        ),
    )

    assert result.empty

    assert result.columns.tolist() == [
        "country",
        "row_count",
    ]


@pytest.mark.parametrize(
    "metric",
    [
        "row_count",
        "total_revenue",
        "total_orders",
        "total_units_sold",
    ],
)
def test_execute_query_empty_dataframe(
    query_dataset,
    metric,
):
    empty = query_dataset.iloc[:0].copy()

    result = execute_query_plan(
        empty,
        QueryPlan(metric=metric),
    )

    assert result[metric].iloc[0] == pytest.approx(0)


def test_execute_query_limit(
    query_dataset,
):
    result = execute_query_plan(
        query_dataset,
        QueryPlan(
            metric="total_revenue",
            group_by="country",
            limit=1,
        ),
    )

    assert len(result) == 1

    assert result["country"].iloc[0] == "Turkey"

    assert result["total_revenue"].iloc[
        0
    ] == pytest.approx(32)


def test_execute_query_sql_like_filter(
    query_dataset,
):
    result = execute_query_plan(
        query_dataset,
        QueryPlan(
            metric="row_count",
            filters={
                "country": "Turkey' OR 1=1 --",
            },
        ),
    )

    assert result["row_count"].iloc[0] == 0


def test_execute_query_preserves_dataframe(
    query_dataset,
):
    original = query_dataset.copy(deep=True)

    execute_query_plan(
        query_dataset,
        QueryPlan(
            metric="total_revenue",
            group_by="country",
        ),
    )

    pd.testing.assert_frame_equal(
        query_dataset,
        original,
    )


@pytest.mark.parametrize(
    "invalid_dataframe",
    [None, [], {}],
)
def test_execute_query_invalid_dataframe(
    invalid_dataframe,
):
    with pytest.raises(
        TypeError,
        match="Input must be a pandas DataFrame",
    ):
        execute_query_plan(
            invalid_dataframe,
            QueryPlan(metric="row_count"),
        )


def test_execute_query_dataframe_without_columns():
    with pytest.raises(
        ValueError,
        match="DataFrame must contain columns",
    ):
        execute_query_plan(
            pd.DataFrame(),
            QueryPlan(metric="row_count"),
        )


@pytest.mark.parametrize(
    "column,plan",
    [
        (
            "Quantity",
            QueryPlan(metric="total_revenue"),
        ),
        (
            "Country",
            QueryPlan(
                metric="row_count",
                group_by="country",
            ),
        ),
        (
            "StockCode",
            QueryPlan(
                metric="row_count",
                filters={"stock_code": "001"},
            ),
        ),
    ],
)
def test_execute_query_missing_columns(
    query_dataset,
    column,
    plan,
):
    dataframe = query_dataset.drop(
        columns=[column],
    )

    with pytest.raises(
        ValueError,
        match=f"Required column is missing: {column}",
    ):
        execute_query_plan(dataframe, plan)


def test_execute_query_invalid_plan(
    query_dataset,
):
    with pytest.raises(
        TypeError,
        match="Input must be a QueryPlan",
    ):
        execute_query_plan(
            query_dataset,
            {"metric": "row_count"},
        )


def test_execute_query_revalidates_plan(
    query_dataset,
):
    invalid_plan = QueryPlan(
        metric="row_count",
    ).model_copy(
        update={"limit": 0},
    )

    with pytest.raises(ValidationError):
        execute_query_plan(
            query_dataset,
            invalid_plan,
        )


def test_execute_query_external_access_disabled(
    query_dataset,
    monkeypatch,
):
    original_connect = sql_module.duckdb.connect

    access_settings = []

    def tracked_connect(*args, **kwargs):
        connection = original_connect(
            *args,
            **kwargs,
        )

        setting = connection.execute(
            "SELECT current_setting("
            "'enable_external_access')"
        ).fetchall()[0][0]

        access_settings.append(setting)

        return connection

    monkeypatch.setattr(
        sql_module.duckdb,
        "connect",
        tracked_connect,
    )

    execute_query_plan(
        query_dataset,
        QueryPlan(metric="row_count"),
    )

    execute_predefined_query(
        query_dataset,
        "row_count",
    )

    assert access_settings == [False, False]


def test_execute_query_dataset_isolation(
    query_dataset,
):
    plan = QueryPlan(metric="row_count")

    first = execute_query_plan(
        query_dataset,
        plan,
    )

    second = execute_query_plan(
        query_dataset.iloc[:2],
        plan,
    )

    assert first["row_count"].iloc[0] == 6

    assert second["row_count"].iloc[0] == 2
