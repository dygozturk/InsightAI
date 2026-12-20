import duckdb
import pandas as pd

from backend.analytics import (
    filter_product_records,
    get_product_descriptions,
)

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
    "product_totals": """
        SELECT
            StockCode,
            COALESCE(SUM(Quantity), 0) AS Quantity,
            COALESCE(
                SUM(
                    CAST(Quantity AS DOUBLE)
                    * CAST(Price AS DOUBLE)
                ),
                0.0
            ) AS Revenue
        FROM sales
        GROUP BY StockCode
        ORDER BY StockCode ASC
    """,
}


REQUIRED_COLUMNS = {
    "row_count": (),
    "country_row_counts": ("Country",),
    "sales_totals": ("Invoice", "Quantity", "Price"),
    "product_totals": (
        "StockCode",
        "Description",
        "Quantity",
        "Price",
    ),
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

def calculate_sql_product_rankings(
    dataframe: pd.DataFrame,
    top_n: int = 10,
) -> dict[str, pd.DataFrame]:
    """Calculate product rankings using DuckDB."""

    if not isinstance(dataframe, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    for column in REQUIRED_COLUMNS["product_totals"]:
        if column not in dataframe.columns:
            raise ValueError(
                f"Missing required column: {column}"
            )

    if (
        not isinstance(top_n, int)
        or isinstance(top_n, bool)
        or top_n <= 0
    ):
        raise ValueError("top_n must be greater than 0")

    product_df = filter_product_records(dataframe)

    product_descriptions = get_product_descriptions(
        product_df
    )

    product_metrics = execute_predefined_query(
        product_df,
        "product_totals",
    )

    if pd.api.types.is_integer_dtype(
        product_df["Quantity"]
    ):
        product_metrics["Quantity"] = (
            product_metrics["Quantity"].astype("int64")
        )

    top_selling = (
        product_metrics[["StockCode", "Quantity"]]
        .sort_values("Quantity", ascending=False)
        .head(top_n)
        .reset_index(drop=True)
    )

    top_revenue = (
        product_metrics[["StockCode", "Revenue"]]
        .sort_values("Revenue", ascending=False)
        .head(top_n)
        .reset_index(drop=True)
    )

    top_revenue["Revenue"] = (
        top_revenue["Revenue"].round(2)
    )

    top_selling = top_selling.merge(
        product_descriptions,
        on="StockCode",
        how="left",
    )

    top_revenue = top_revenue.merge(
        product_descriptions,
        on="StockCode",
        how="left",
    )

    return {
        "top_selling_products": top_selling[
            ["StockCode", "Description", "Quantity"]
        ],
        "top_revenue_products": top_revenue[
            ["StockCode", "Description", "Revenue"]
        ],
    }
