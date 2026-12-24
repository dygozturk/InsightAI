from dataclasses import dataclass

from backend.query_plan import QueryPlan


METRIC_SQL = {
    "row_count": (
        "COUNT(*)",
        (),
    ),
    "total_revenue": (
        'COALESCE(SUM(CAST("Quantity" AS DOUBLE) '
        '* CAST("Price" AS DOUBLE)), 0.0)',
        ("Quantity", "Price"),
    ),
    "total_orders": (
        'COUNT(DISTINCT "Invoice")',
        ("Invoice",),
    ),
    "total_units_sold": (
        'COALESCE(SUM("Quantity"), 0)',
        ("Quantity",),
    ),
}


FIELD_COLUMNS = {
    "country": "Country",
    "stock_code": "StockCode",
}


SORT_SQL = {
    "asc": "ASC",
    "desc": "DESC",
}


@dataclass(frozen=True)
class CompiledQuery:
    """Parameterized SQL and execution metadata."""

    sql: str

    parameters: tuple[str | int, ...]

    required_columns: tuple[str, ...]


def build_query(
    plan: QueryPlan,
) -> CompiledQuery:
    """Convert a validated query plan into SQL."""

    if not isinstance(plan, QueryPlan):
        raise TypeError(
            "Input must be a QueryPlan."
        )

    plan = QueryPlan.model_validate(plan)

    metric_sql, metric_columns = METRIC_SQL[
        plan.metric
    ]

    required_columns = list(metric_columns)

    select_fields = [
        f'{metric_sql} AS "{plan.metric}"'
    ]

    parameters = []

    conditions = []

    if plan.group_by is not None:
        group_column = FIELD_COLUMNS[
            plan.group_by
        ]

        required_columns.append(group_column)

        select_fields.insert(
            0,
            f'"{group_column}" AS "{plan.group_by}"',
        )

    for field, value in (
        ("country", plan.filters.country),
        ("stock_code", plan.filters.stock_code),
    ):
        if value is not None:
            column = FIELD_COLUMNS[field]

            required_columns.append(column)

            conditions.append(
                f'"{column}" = ?'
            )

            parameters.append(value)

    sql = (
        f"SELECT {', '.join(select_fields)} "
        "FROM sales"
    )

    if conditions:
        sql += (
            " WHERE "
            + " AND ".join(conditions)
        )

    if plan.group_by is not None:
        direction = SORT_SQL[
            plan.sort_direction
        ]

        sql += f' GROUP BY "{group_column}"'

        sql += (
            f' ORDER BY "{plan.metric}" '
            f'{direction} NULLS LAST, '
            f'"{plan.group_by}" ASC NULLS LAST'
        )

    sql += " LIMIT ?"

    parameters.append(plan.limit)

    return CompiledQuery(
        sql=sql,
        parameters=tuple(parameters),
        required_columns=tuple(
            dict.fromkeys(required_columns)
        ),
    )
