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
        "customer_totals": """
            SELECT
                "Customer ID",
                COUNT(DISTINCT Invoice) AS Orders,
                COALESCE(
                    SUM(
                        CAST(Quantity AS DOUBLE)
                        * CAST(Price AS DOUBLE)
                    ),
                    0.0
                ) AS Revenue,
                COALESCE(SUM(Quantity), 0) AS Units
            FROM sales
            WHERE "Customer ID" IS NOT NULL
            GROUP BY "Customer ID"
            ORDER BY "Customer ID" ASC
        """,
        "customer_summary": """
            SELECT
                COUNT(*) AS total_rows,

                COUNT(*) FILTER (
                    WHERE "Customer ID" IS NOT NULL
                ) AS known_customer_rows,

                COUNT(DISTINCT Invoice) FILTER (
                    WHERE "Customer ID" IS NOT NULL
                ) AS known_customer_orders,

                COALESCE(
                    SUM(
                        CAST(Quantity AS DOUBLE)
                        * CAST(Price AS DOUBLE)
                    ) FILTER (
                        WHERE "Customer ID" IS NOT NULL
                    ),
                    0.0
                ) AS known_customer_revenue,

                COALESCE(
                    SUM(Quantity) FILTER (
                        WHERE "Customer ID" IS NOT NULL
                    ),
                    0
                ) AS known_customer_units,

                COALESCE(
                    SUM(
                        CAST(Quantity AS DOUBLE)
                        * CAST(Price AS DOUBLE)
                    ),
                    0.0
                ) AS total_revenue

            FROM sales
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
     "customer_totals": (
        "Customer ID",
        "Invoice",
        "Quantity",
        "Price",
    ),
    "customer_summary": (
        "Customer ID",
        "Invoice",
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

def calculate_sql_customer_metrics(
    dataframe: pd.DataFrame,
    top_n: int = 10,
    *,
    total_revenue: float | None = None,
) -> dict:
    """Calculate customer metrics using DuckDB."""

    if not isinstance(dataframe, pd.DataFrame):
        raise TypeError(
            "Input must be a pandas DataFrame."
        )

    for column in REQUIRED_COLUMNS["customer_totals"]:
        if column not in dataframe.columns:
            raise ValueError(
                f"Missing required column: {column}"
            )

    if (
        not isinstance(top_n, int)
        or isinstance(top_n, bool)
        or top_n <= 0
    ):
        raise ValueError(
            "top_n must be greater than 0"
        )

    customer_metrics = execute_predefined_query(
        dataframe,
        "customer_totals",
    )

    summary = execute_predefined_query(
        dataframe,
        "customer_summary",
    ).iloc[0]

    customer_metrics["Customer ID"] = (
        customer_metrics["Customer ID"]
        .astype(dataframe["Customer ID"].dtype)
    )

    customer_metrics = (
        customer_metrics
        .sort_values("Customer ID")
        .reset_index(drop=True)
    )

    total_customers = len(customer_metrics)

    repeat_customers = int(
        (customer_metrics["Orders"] > 1).sum()
    )

    single_purchase_customers = (
        total_customers - repeat_customers
    )

    known_customer_orders = int(
        summary["known_customer_orders"]
    )

    known_customer_revenue = float(
        summary["known_customer_revenue"]
    )

    known_customer_units = int(
        summary["known_customer_units"]
    )

    known_customer_rows = int(
        summary["known_customer_rows"]
    )

    total_rows = int(
        summary["total_rows"]
    )

    if total_revenue is None:
        total_revenue = float(
            summary["total_revenue"]
        )

    top_revenue_customers = (
        customer_metrics[
            ["Customer ID", "Revenue"]
        ]
        .sort_values("Revenue", ascending=False)
        .head(top_n)
        .reset_index(drop=True)
    )

    top_customer_revenue = float(
        top_revenue_customers["Revenue"].sum()
    )

    top_revenue_customers["Revenue"] = (
        top_revenue_customers["Revenue"].round(2)
    )

    def safe_ratio(
        numerator,
        denominator,
        multiplier=1,
    ) -> float:

        if denominator == 0:
            return 0.0

        return round(
            float(
                numerator / denominator * multiplier
            ),
            2,
        )

    return {
        "total_customers": total_customers,

        "average_orders_per_customer": safe_ratio(
            known_customer_orders,
            total_customers,
        ),

        "repeat_customers": repeat_customers,

        "repeat_customer_rate": safe_ratio(
            repeat_customers,
            total_customers,
            100,
        ),

        "average_revenue_per_customer": safe_ratio(
            known_customer_revenue,
            total_customers,
        ),

        "top_revenue_customers": top_revenue_customers,

        "top_customer_revenue_share": safe_ratio(
            top_customer_revenue,
            total_revenue,
            100,
        ),

        "average_units_per_customer": safe_ratio(
            known_customer_units,
            total_customers,
        ),

        "single_purchase_customers": (
            single_purchase_customers
        ),

        "single_purchase_customer_rate": safe_ratio(
            single_purchase_customers,
            total_customers,
            100,
        ),

        "customer_data_coverage": safe_ratio(
            known_customer_rows,
            total_rows,
            100,
        ),

        "customer_revenue_coverage": safe_ratio(
            known_customer_revenue,
            total_revenue,
            100,
        ),
    }
