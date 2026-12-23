import pandas as pd
import pytest

import backend.analytics_benchmark as benchmark_module

from backend.analytics_benchmark import benchmark_analytics


@pytest.fixture
def benchmark_df():
    return pd.DataFrame({
        "Invoice": ["001", "001", "002"],
        "StockCode": ["85048", "22041", "85048"],
        "Description": ["Kalem", "Defter", "Kalem"],
        "Quantity": [2, 1, 4],
        "Price": [3.5, 5.0, 3.5],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2009-12-01",
            "2009-12-02",
        ]),
        "Customer ID": ["101", "101", "102"],
        "Country": ["Turkey", "Turkey", "France"],
    })

def test_benchmark_analytics_statistics(
    benchmark_df,
    monkeypatch,
):
    captured_engines = []

    def fake_summary(df, *, engine):

        captured_engines.append(engine)

        return {"total_revenue": 26.0}

    clock = iter([
        0, 4,
        10, 12,
        20, 21,
        30, 33,
        40, 45,
        50, 53,
    ])

    monkeypatch.setattr(
        benchmark_module,
        "generate_sales_summary",
        fake_summary,
    )

    monkeypatch.setattr(
        benchmark_module,
        "perf_counter",
        lambda: next(clock),
    )

    result = benchmark_analytics(
        benchmark_df,
        repeats=3,
    )

    assert captured_engines == [
        "pandas", "duckdb",
        "pandas", "duckdb",
        "duckdb", "pandas",
        "pandas", "duckdb",
    ]

    assert result["rows"] == 3
    assert result["repeats"] == 3

    assert result["pandas"] == {
        "median_seconds": 4,
        "min_seconds": 3,
        "max_seconds": 5,
    }

    assert result["duckdb"] == {
        "median_seconds": 2,
        "min_seconds": 1,
        "max_seconds": 3,
    }

@pytest.mark.parametrize(
    "invalid_df",
    [None, [], {}],
)
def test_benchmark_invalid_dataframe(invalid_df):

    with pytest.raises(
        TypeError,
        match="Input must be a pandas DataFrame",
    ):
        benchmark_analytics(invalid_df)

@pytest.mark.parametrize(
    "repeats",
    [0, -1, True, 1.5, "5"],
)
def test_benchmark_invalid_repeats(
    benchmark_df,
    repeats,
):
    with pytest.raises(
        ValueError,
        match="repeats must be a positive integer",
    ):
        benchmark_analytics(
            benchmark_df,
            repeats=repeats,
        )

def test_benchmark_report_mismatch(
    benchmark_df,
    monkeypatch,
):
    def fake_summary(df, *, engine):

        return {"engine": engine}

    monkeypatch.setattr(
        benchmark_module,
        "generate_sales_summary",
        fake_summary,
    )

    with pytest.raises(
        ValueError,
        match="Pandas and DuckDB reports do not match",
    ):
        benchmark_analytics(
            benchmark_df,
            repeats=1,
        )

def test_benchmark_real_engines(benchmark_df):

    original = benchmark_df.copy(deep=True)

    result = benchmark_analytics(
        benchmark_df,
        repeats=2,
    )

    assert result["rows"] == 3
    assert result["repeats"] == 2

    for engine in ("pandas", "duckdb"):

        metrics = result[engine]

        assert (
            0
            <= metrics["min_seconds"]
            <= metrics["median_seconds"]
            <= metrics["max_seconds"]
        )

    pd.testing.assert_frame_equal(
        benchmark_df,
        original,
    )
