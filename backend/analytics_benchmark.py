from statistics import median
from time import perf_counter

import pandas as pd

from backend.analytics import generate_sales_summary


BENCHMARK_ENGINES = ("pandas", "duckdb")


def benchmark_analytics(
    cleaned_df: pd.DataFrame,
    *,
    repeats: int = 5,
) -> dict:
    """
    Compare analytics engine execution times
    using the same cleaned DataFrame.
    """

    if not isinstance(cleaned_df, pd.DataFrame):
        raise TypeError(
            "Input must be a pandas DataFrame."
        )

    if (
        not isinstance(repeats, int)
        or isinstance(repeats, bool)
        or repeats <= 0
    ):
        raise ValueError(
            "repeats must be a positive integer."
        )

    # Warm-up and correctness check
    pandas_report = generate_sales_summary(
        cleaned_df,
        engine="pandas",
    )

    duckdb_report = generate_sales_summary(
        cleaned_df,
        engine="duckdb",
    )

    if pandas_report != duckdb_report:
        raise ValueError(
            "Pandas and DuckDB reports do not match."
        )

    durations = {
        engine: []
        for engine in BENCHMARK_ENGINES
    }

    # Benchmark execution
    for iteration in range(repeats):

        engine_order = (
            BENCHMARK_ENGINES
            if iteration % 2 == 0
            else BENCHMARK_ENGINES[::-1]
        )

        for engine in engine_order:

            start = perf_counter()

            generate_sales_summary(
                cleaned_df,
                engine=engine,
            )

            duration = perf_counter() - start

            durations[engine].append(duration)

    return {
        "rows": len(cleaned_df),
        "repeats": repeats,
        "pandas": {
            "median_seconds": median(
                durations["pandas"]
            ),
            "min_seconds": min(
                durations["pandas"]
            ),
            "max_seconds": max(
                durations["pandas"]
            ),
        },
        "duckdb": {
            "median_seconds": median(
                durations["duckdb"]
            ),
            "min_seconds": min(
                durations["duckdb"]
            ),
            "max_seconds": max(
                durations["duckdb"]
            ),
        },
    }
