import json

import pandas as pd
import pytest

from pydantic import ValidationError

import backend.query_service as query_module

import backend.analysis_service as analysis_module

from backend.query_plan import QueryPlan

from backend.query_service import (
    query_dataframe,
    query_file,
)


@pytest.fixture
def retail_dataset():
    return pd.DataFrame({
        "Invoice": [
            "001", "002", "003",
            "C004", "005", "001",
        ],
        "StockCode": [
            "001", "002", "003",
            "001", "005", "001",
        ],
        "Description": [
            "Kalem", "Defter", "Silgi",
            "Kalem", "Cetvel", "Kalem",
        ],
        "Quantity": [2, 3, 1, -1, 1, 2],
        "Price": [5.0, 10.0, 7.0, 5.0, 0.0, 5.0],
        "Customer ID": [
            "101", "102", "103",
            "101", "104", "101",
        ],
        "Country": [
            "Turkey", "France", "Turkey",
            "Turkey", "Turkey", "Turkey",
        ],
        "InvoiceDate": pd.to_datetime([
            "2010-01-01",
            "2010-01-02",
            "2010-01-03",
            "2010-01-04",
            "2010-01-05",
            "2010-01-01",
        ]),
    })


def test_query_dataframe_result_structure(
    retail_dataset,
):
    plan = QueryPlan(
        metric="total_revenue",
        filters={"country": "Turkey"},
    )

    result = query_dataframe(
        retail_dataset,
        plan,
        source="sample.csv",
    )

    assert set(result) == {
        "metadata",
        "query_plan",
        "columns",
        "rows",
    }

    assert result["metadata"] == {
        "source": "sample.csv",
        "raw_rows": 6,
        "cleaned_rows": 3,
        "result_rows": 1,
    }

    assert result["query_plan"] == plan.model_dump(
        mode="json"
    )

    assert result["columns"] == ["total_revenue"]

    assert result["rows"] == [
        {"total_revenue": 17.0}
    ]


@pytest.mark.parametrize(
    "metric,expected",
    [
        ("row_count", 3),
        ("total_revenue", 47),
        ("total_orders", 3),
        ("total_units_sold", 6),
    ],
)
def test_query_dataframe_cleaned_metrics(
    retail_dataset,
    metric,
    expected,
):
    result = query_dataframe(
        retail_dataset,
        QueryPlan(metric=metric),
    )

    assert result["rows"][0][metric] == pytest.approx(
        expected
    )


@pytest.mark.parametrize(
    "dimension,expected",
    [
        (
            "country",
            [
                {"country": "France", "total_revenue": 30.0},
                {"country": "Turkey", "total_revenue": 17.0},
            ],
        ),
        (
            "stock_code",
            [
                {"stock_code": "002", "total_revenue": 30.0},
                {"stock_code": "003", "total_revenue": 7.0},
                {"stock_code": "001", "total_revenue": 10.0},
            ],
        ),
    ],
)
def test_query_dataframe_grouping(
    retail_dataset,
    dimension,
    expected,
):
    result = query_dataframe(
        retail_dataset,
        QueryPlan(
            metric="total_revenue",
            group_by=dimension,
        ),
    )

    if dimension == "stock_code":
        expected = sorted(
            expected,
            key=lambda row: row["total_revenue"],
            reverse=True,
        )

    assert result["rows"] == expected


def test_query_dataframe_no_matching_group(
    retail_dataset,
):
    result = query_dataframe(
        retail_dataset,
        QueryPlan(
            metric="row_count",
            group_by="country",
            filters={"country": "Unknown"},
        ),
    )

    assert result["rows"] == []

    assert result["metadata"]["result_rows"] == 0

    assert result["columns"] == [
        "country",
        "row_count",
    ]


def test_query_dataframe_no_matching_scalar(
    retail_dataset,
):
    result = query_dataframe(
        retail_dataset,
        QueryPlan(
            metric="row_count",
            filters={"country": "Unknown"},
        ),
    )

    assert result["rows"] == [
        {"row_count": 0}
    ]


def test_query_dataframe_all_cancelled(
    retail_dataset,
):
    dataframe = retail_dataset.iloc[[3]].copy()

    result = query_dataframe(
        dataframe,
        QueryPlan(metric="row_count"),
    )

    assert result["metadata"]["raw_rows"] == 1

    assert result["metadata"]["cleaned_rows"] == 0

    assert result["rows"] == [
        {"row_count": 0}
    ]


def test_query_dataframe_strict_json(
    retail_dataset,
):
    result = query_dataframe(
        retail_dataset,
        QueryPlan(
            metric="total_revenue",
            group_by="country",
        ),
    )

    serialized = json.dumps(
        result,
        allow_nan=False,
    )

    assert json.loads(serialized) == result


def test_query_dataframe_preserves_input(
    retail_dataset,
):
    original = retail_dataset.copy(deep=True)

    query_dataframe(
        retail_dataset,
        QueryPlan(metric="total_revenue"),
    )

    pd.testing.assert_frame_equal(
        retail_dataset,
        original,
    )


def test_query_dataframe_schema_aliases(
    retail_dataset,
):
    dataframe = retail_dataset.rename(
        columns={
            "Invoice": "Order ID",
            "StockCode": "SKU",
            "Price": "Unit Price",
        }
    )

    result = query_dataframe(
        dataframe,
        QueryPlan(
            metric="total_revenue",
            filters={"stock_code": "001"},
        ),
    )

    assert result["rows"] == [
        {"total_revenue": 10.0}
    ]


def test_query_dataframe_no_side_effects(
    retail_dataset,
    tmp_path,
    monkeypatch,
    capsys,
):
    monkeypatch.chdir(tmp_path)

    query_dataframe(
        retail_dataset,
        QueryPlan(metric="row_count"),
    )

    assert capsys.readouterr().out == ""

    assert list(tmp_path.iterdir()) == []


def test_query_dataframe_pipeline_order(
    retail_dataset,
    monkeypatch,
):
    calls = []

    functions = [
        "validate_retail_dataset",
        "classify_transactions",
        "clean_classified_transactions",
        "execute_query_plan",
    ]

    for name in functions:
        original = getattr(query_module, name)

        def tracked(
            *args,
            _name=name,
            _original=original,
            **kwargs,
        ):
            calls.append(_name)

            return _original(
                *args,
                **kwargs,
            )

        monkeypatch.setattr(
            query_module,
            name,
            tracked,
        )

    query_dataframe(
        retail_dataset,
        QueryPlan(metric="row_count"),
    )

    assert calls == functions


def test_query_dataframe_skips_full_report(
    retail_dataset,
    monkeypatch,
):
    def unexpected_summary(*args, **kwargs):
        pytest.fail(
            "Full sales report must not be calculated."
        )

    monkeypatch.setattr(
        analysis_module,
        "generate_sales_summary",
        unexpected_summary,
    )

    result = query_dataframe(
        retail_dataset,
        QueryPlan(metric="row_count"),
    )

    assert result["rows"] == [
        {"row_count": 3}
    ]


def test_query_dataframe_invalid_plan(
    retail_dataset,
):
    with pytest.raises(
        TypeError,
        match="Input must be a QueryPlan",
    ):
        query_dataframe(
            retail_dataset,
            {"metric": "row_count"},
        )


def test_query_dataframe_revalidates_plan(
    retail_dataset,
):
    invalid_plan = QueryPlan(
        metric="row_count",
    ).model_copy(
        update={"limit": 0},
    )

    with pytest.raises(ValidationError):
        query_dataframe(
            retail_dataset,
            invalid_plan,
        )


@pytest.mark.parametrize(
    "scenario",
    ["empty", "missing_column"],
)
def test_query_dataframe_invalid_dataset(
    retail_dataset,
    scenario,
):
    if scenario == "empty":
        dataframe = retail_dataset.iloc[:0]
    else:
        dataframe = retail_dataset.drop(
            columns=["Quantity"]
        )

    with pytest.raises(ValueError):
        query_dataframe(
            dataframe,
            QueryPlan(metric="row_count"),
        )


def test_query_file_validates_before_loading(
    monkeypatch,
):
    def unexpected_load(*args, **kwargs):
        pytest.fail(
            "Invalid plan must be rejected before loading."
        )

    monkeypatch.setattr(
        query_module,
        "load_dataset",
        unexpected_load,
    )

    with pytest.raises(TypeError):
        query_file(
            "sample.csv",
            {"metric": "row_count"},
        )


@pytest.mark.parametrize(
    "extension",
    [".csv", ".xlsx"],
)
def test_query_file_dataframe_parity(
    retail_dataset,
    tmp_path,
    extension,
):
    path = tmp_path / f"retail{extension}"

    if extension == ".csv":
        retail_dataset.to_csv(
            path,
            index=False,
        )
    else:
        retail_dataset.to_excel(
            path,
            index=False,
        )

    original_file = path.read_bytes()

    plan = QueryPlan(
        metric="total_revenue",
        filters={"stock_code": "001"},
    )

    actual = query_file(
        path,
        plan,
    )

    expected = query_dataframe(
        retail_dataset,
        plan,
        source=path.name,
    )

    assert actual == expected

    assert actual["rows"] == [
        {"total_revenue": 10.0}
    ]

    assert path.read_bytes() == original_file


def test_query_file_row_limit(
    retail_dataset,
    tmp_path,
):
    path = tmp_path / "retail.csv"

    retail_dataset.to_csv(
        path,
        index=False,
    )

    result = query_file(
        path,
        QueryPlan(metric="total_revenue"),
        nrows=2,
    )

    assert result["metadata"]["raw_rows"] == 2

    assert result["rows"] == [
        {"total_revenue": 40.0}
    ]


def test_query_file_encoding_and_delimiter(
    retail_dataset,
    tmp_path,
):
    dataframe = retail_dataset.copy()

    dataframe["Country"] = dataframe[
        "Country"
    ].replace("Turkey", "Türkiye")

    path = tmp_path / "retail.csv"

    dataframe.to_csv(
        path,
        index=False,
        sep=";",
        encoding="cp1254",
    )

    result = query_file(
        path,
        QueryPlan(
            metric="total_revenue",
            filters={"country": "Türkiye"},
        ),
        delimiter=";",
        encoding="cp1254",
    )

    assert result["rows"] == [
        {"total_revenue": 17.0}
    ]


def test_query_file_excel_sheet_selection(
    retail_dataset,
    tmp_path,
):
    path = tmp_path / "retail.xlsx"

    with pd.ExcelWriter(path) as writer:
        retail_dataset.iloc[:1].to_excel(
            writer,
            sheet_name="First",
            index=False,
        )

        retail_dataset.to_excel(
            writer,
            sheet_name="Second",
            index=False,
        )

    result = query_file(
        path,
        QueryPlan(metric="row_count"),
        sheet_name="Second",
    )

    assert result["metadata"]["raw_rows"] == 6

    assert result["rows"] == [
        {"row_count": 3}
    ]
