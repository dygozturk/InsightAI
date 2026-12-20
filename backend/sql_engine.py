import duckdb
import pandas as pd


PREDEFINED_QUERIES = {
    "row_count": """
        SELECT COUNT(*) AS row_count
        FROM sales
    """,
    "country_row_counts": """
        SELECT
            Country,
            COUNT(*) AS row_count
        FROM sales
        GROUP BY Country
        ORDER BY row_count DESC, Country ASC
    """,
    "sales_totals": """
        SELECT
            COALESCE(
                SUM(
                    CAST(Quantity AS DOUBLE)
                    * CAST(Price AS DOUBLE)
                ),
                0.0
            ) AS total_revenue,
            COUNT(DISTINCT Invoice) AS total_orders,
            COALESCE(
                SUM(Quantity),
                0
            ) AS total_units_sold
        FROM sales
    """,
}


REQUIRED_COLUMNS = {
    "row_count": (),
    "country_row_counts": ("Country",),
    "sales_totals": ("Invoice", "Quantity", "Price"),
}


def execute_predefined_query(
    dataframe: pd.DataFrame,
    query_name: str,
) -> pd.DataFrame:
    """Execute an approved SQL query against a DataFrame."""

    if not isinstance(dataframe, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if len(dataframe.columns) == 0:
        raise ValueError("DataFrame must contain columns.")

    if not isinstance(query_name, str):
        raise TypeError("Query name must be a string.")

    if query_name not in PREDEFINED_QUERIES:
        raise ValueError("Unsupported query name.")

    for column in REQUIRED_COLUMNS[query_name]:
        if column not in dataframe.columns:
            raise ValueError(
                f"Required column is missing: {column}."
            )

    with duckdb.connect(":memory:") as connection:
        connection.register("sales", dataframe)

        result = connection.execute(
            PREDEFINED_QUERIES[query_name]
        ).df()

    return result


def calculate_sql_sales_metrics(
    dataframe: pd.DataFrame,
) -> dict[str, int | float]:
    """Calculate sales metrics using DuckDB."""

    result = execute_predefined_query(
        dataframe,
        "sales_totals",
    ).iloc[0]

    total_revenue = float(result["total_revenue"])
    total_orders = int(result["total_orders"])
    total_units_sold = int(result["total_units_sold"])

    if total_orders == 0:
        average_order_value = 0.0
        average_items_per_order = 0.0

    else:
        average_order_value = (
            total_revenue / total_orders
        )
        average_items_per_order = round(
            total_units_sold / total_orders,
            2,
        )

    return {
        "total_revenue": total_revenue,
        "total_orders": total_orders,
        "total_units_sold": total_units_sold,
        "average_order_value": average_order_value,
        "average_items_per_order": average_items_per_order,
    }
