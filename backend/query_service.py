import json
from pathlib import Path

import pandas as pd

from backend.data_loader import (
    RETAIL_DTYPES,
    load_dataset,
)

from backend.data_validation import (
    validate_retail_dataset,
)

from backend.data_quality import (
    classify_transactions,
)

from backend.data_pipeline import (
    clean_classified_transactions,
)

from backend.query_plan import QueryPlan

from backend.sql_engine import execute_query_plan


def _validate_plan(
    plan: QueryPlan,
) -> QueryPlan:
    """Validate a query plan at the service boundary."""

    if not isinstance(plan, QueryPlan):
        raise TypeError(
            "Input must be a QueryPlan."
        )

    return QueryPlan.model_validate(plan)


def query_dataframe(
    df: pd.DataFrame,
    plan: QueryPlan,
    *,
    source: str = "dataframe",
) -> dict:
    """Execute an analytical query on cleaned retail data."""

    plan = _validate_plan(plan)

    validated_df = validate_retail_dataset(df)

    classified_df = classify_transactions(
        validated_df
    )

    cleaned_df = clean_classified_transactions(
        classified_df
    )

    result = execute_query_plan(
        cleaned_df,
        plan,
    )

    rows = json.loads(
        result.to_json(
            orient="records",
            double_precision=15,
            force_ascii=False,
        )
    )

    return {
        "metadata": {
            "source": source,
            "raw_rows": len(validated_df),
            "cleaned_rows": len(cleaned_df),
            "result_rows": len(result),
        },
        "query_plan": plan.model_dump(
            mode="json"
        ),
        "columns": result.columns.tolist(),
        "rows": rows,
    }


def query_file(
    file_path: str | Path,
    plan: QueryPlan,
    *,
    sheet_name: str | int = 0,
    nrows: int | None = None,
    encoding: str = "utf-8-sig",
    delimiter: str = ",",
) -> dict:
    """Load a retail dataset and execute a validated query."""

    plan = _validate_plan(plan)

    df = load_dataset(
        file_path=file_path,
        sheet_name=sheet_name,
        nrows=nrows,
        dtype=RETAIL_DTYPES,
        encoding=encoding,
        delimiter=delimiter,
    )

    return query_dataframe(
        df,
        plan,
        source=Path(file_path).name,
    )
