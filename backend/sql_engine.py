import duckdb
import pandas as pd

from backend.analytics import (
    filter_product_records,
    get_product_descriptions,
    detect_partial_boundary_months,
)

from backend.query_plan import QueryPlan

from backend.query_builder import build_query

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
        "daily_totals": """
            SELECT
                CAST(InvoiceDate AS DATE) AS "Date",

                COALESCE(
                    SUM(
                        CAST(Quantity AS DOUBLE)
                        * CAST(Price AS DOUBLE)
                    ),
                    0.0
                ) AS Revenue,

                COUNT(DISTINCT Invoice) AS Orders

            FROM sales
            WHERE InvoiceDate IS NOT NULL
            GROUP BY 1
            ORDER BY 1
        """,
        "monthly_totals": """
            WITH monthly AS (
                SELECT
                    CAST(
                        DATE_TRUNC(
                            'month',
                            CAST(InvoiceDate AS TIMESTAMP)
                        ) AS DATE
                    ) AS "Month",

                    COALESCE(
                        SUM(
                            CAST(Quantity AS DOUBLE)
                            * CAST(Price AS DOUBLE)
                        ),
                        0.0
                    ) AS Revenue,

                    COUNT(DISTINCT Invoice) AS Orders,

                    COALESCE(SUM(Quantity), 0) AS Units

                FROM sales
                WHERE InvoiceDate IS NOT NULL
                GROUP BY 1
            ),

            lagged AS (
                SELECT
                    *,
                    LAG("Month") OVER (
                        ORDER BY "Month"
                    ) AS PreviousMonth,

                    LAG(Revenue) OVER (
                        ORDER BY "Month"
                    ) AS PreviousRevenue

                FROM monthly
            )

            SELECT
                "Month",
                Revenue,
                Orders,
                Units,
                PreviousMonth,
                PreviousRevenue,

                CASE
                    WHEN DATE_DIFF(
                        'month',
                        PreviousMonth,
                        "Month"
                    ) = 1
                    AND PreviousRevenue <> 0

                    THEN (
                        (Revenue - PreviousRevenue)
                        / PreviousRevenue * 100
                    )

                    ELSE NULL
                END AS GrowthRate,

                CASE
                    WHEN PreviousMonth IS NULL
                        THEN 'no_previous_month'

                    WHEN DATE_DIFF(
                        'month',
                        PreviousMonth,
                        "Month"
                    ) <> 1
                        THEN 'missing_previous_month'

                    WHEN PreviousRevenue = 0
                        THEN 'zero_previous_revenue'

                    ELSE 'comparable'
                END AS GrowthStatus

            FROM lagged
            ORDER BY "Month"
        """,
        "time_series_coverage": """
            WITH dated_sales AS (
                SELECT
                    CAST(InvoiceDate AS DATE) AS sale_date
                FROM sales
                WHERE InvoiceDate IS NOT NULL
            ),

            bounds AS (
                SELECT
                    MIN(sale_date) AS StartDate,
                    MAX(sale_date) AS EndDate
                FROM dated_sales
            ),

            observed AS (
                SELECT DISTINCT
                    CAST(
                        DATE_TRUNC('month', sale_date)
                        AS DATE
                    ) AS "Month"
                FROM dated_sales
            ),

            calendar AS (
                SELECT
                    CAST(
                        UNNEST(
                            GENERATE_SERIES(
                                DATE_TRUNC('month', StartDate),
                                DATE_TRUNC('month', EndDate),
                                INTERVAL '1 month'
                            )
                        ) AS DATE
                    ) AS "Month"
                FROM bounds
            )

            SELECT
                calendar."Month",

                observed."Month" IS NOT NULL
                    AS IsObserved,

                bounds.StartDate,
                bounds.EndDate,

                (
                    (
                        calendar."Month" = DATE_TRUNC(
                            'month', bounds.StartDate
                        )
                        AND bounds.StartDate <> calendar."Month"
                    )
                    OR
                    (
                        calendar."Month" = DATE_TRUNC(
                            'month', bounds.EndDate
                        )
                        AND bounds.EndDate <> LAST_DAY(
                            bounds.EndDate
                        )
                    )
                ) AS IsPartial

            FROM calendar
            CROSS JOIN bounds

            LEFT JOIN observed
                ON calendar."Month" = observed."Month"

            ORDER BY calendar."Month"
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
    "daily_totals": (
        "InvoiceDate",
        "Invoice",
        "Quantity",
        "Price",
    ),
    "monthly_totals": (
        "InvoiceDate",
        "Invoice",
        "Quantity",
        "Price",
    ),
    "time_series_coverage": ("InvoiceDate",),
}

def _validate_dataframe(
    dataframe: pd.DataFrame,
) -> None:
    """Validate SQL query input."""

    if not isinstance(dataframe, pd.DataFrame):
        raise TypeError(
            "Input must be a pandas DataFrame."
        )

    if len(dataframe.columns) == 0:
        raise ValueError(
            "DataFrame must contain columns."
        )


def _validate_required_columns(
    dataframe: pd.DataFrame,
    required_columns: tuple[str, ...],
) -> None:
    """Validate columns required by a query."""

    for column in required_columns:
        if column not in dataframe.columns:
            raise ValueError(
                f"Required column is missing: {column}."
            )


def _execute_dataframe_query(
    dataframe: pd.DataFrame,
    sql: str,
    parameters: tuple[str | int, ...] = (),
) -> pd.DataFrame:
    """Execute an internally approved query."""

    with duckdb.connect(
        ":memory:",
        config={"enable_external_access": False},
    ) as connection:

        connection.register("sales", dataframe)

        result = connection.execute(
            sql,
            list(parameters),
        ).df()

    return result


def execute_predefined_query(
    dataframe: pd.DataFrame,
    query_name: str,
) -> pd.DataFrame:
    """Execute an approved SQL query against a DataFrame."""

    _validate_dataframe(dataframe)

    if not isinstance(query_name, str):
        raise TypeError(
            "Query name must be a string."
        )

    if query_name not in PREDEFINED_QUERIES:
        raise ValueError(
            "Unsupported query name."
        )

    _validate_required_columns(
        dataframe,
        REQUIRED_COLUMNS[query_name],
    )

    return _execute_dataframe_query(
        dataframe,
        PREDEFINED_QUERIES[query_name],
    )


def execute_query_plan(
    dataframe: pd.DataFrame,
    plan: QueryPlan,
) -> pd.DataFrame:
    """Execute a validated analytical query plan."""

    _validate_dataframe(dataframe)

    compiled = build_query(plan)

    _validate_required_columns(
        dataframe,
        compiled.required_columns,
    )

    return _execute_dataframe_query(
        dataframe,
        compiled.sql,
        compiled.parameters,
    )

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

def _prepare_sql_time_series(
    dataframe: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.Series]:
    """Prepare dates for DuckDB time series queries."""

    if not isinstance(dataframe, pd.DataFrame):
        raise TypeError(
            "Input must be a pandas DataFrame."
        )

    required_columns = REQUIRED_COLUMNS["daily_totals"]

    for column in required_columns:

        if column not in dataframe.columns:
            raise ValueError(
                f"Missing required column: {column}"
            )

    prepared_df = dataframe[
        list(required_columns)
    ].copy()

    dates = pd.to_datetime(
        prepared_df["InvoiceDate"]
    )

    prepared_df["InvoiceDate"] = (
        dates.dt.tz_localize(None)
    )

    return prepared_df, dates

def calculate_sql_daily_metrics(
    dataframe: pd.DataFrame,
) -> dict[str, pd.DataFrame]:
    """Calculate daily sales metrics using DuckDB."""

    prepared_df, dates = _prepare_sql_time_series(
        dataframe
    )

    daily_metrics = execute_predefined_query(
        prepared_df,
        "daily_totals",
    )

    daily_metrics["Date"] = (
        pd.to_datetime(daily_metrics["Date"])
        .dt.tz_localize(dates.dt.tz)
        .astype(dates.dtype)
    )

    daily_metrics["Revenue"] = (
        daily_metrics["Revenue"].round(2)
    )

    return {
        "daily_revenue": daily_metrics[
            ["Date", "Revenue"]
        ].copy(),

        "daily_orders": daily_metrics[
            ["Date", "Orders"]
        ].copy(),
    }

def _calculate_sql_monthly_totals(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """Prepare monthly aggregates using DuckDB."""

    prepared_df, _ = _prepare_sql_time_series(
        dataframe
    )

    monthly_metrics = execute_predefined_query(
        prepared_df,
        "monthly_totals",
    )

    monthly_metrics["Month"] = (
        pd.to_datetime(monthly_metrics["Month"])
        .dt.to_period("M")
    )

    if pd.api.types.is_integer_dtype(
        prepared_df["Quantity"]
    ):
        monthly_metrics["Units"] = (
            monthly_metrics["Units"].astype("int64")
        )

    monthly_metrics["AOV"] = (
        monthly_metrics["Revenue"]
        / monthly_metrics["Orders"].replace(
            0, float("nan")
        )
    ).fillna(0.0).round(2)

    return monthly_metrics


def calculate_sql_monthly_metrics(
    dataframe: pd.DataFrame,
    *,
    partial_months: list[str] | None = None,
) -> dict[str, pd.DataFrame]:
    """Calculate monthly sales metrics using DuckDB."""

    monthly_metrics = _calculate_sql_monthly_totals(
        dataframe
    )

    if partial_months is None:

        partial_months = detect_partial_boundary_months(
            dataframe
        )

    partial_months = set(partial_months)

    current_partial = (
        monthly_metrics["Month"]
        .astype(str)
        .isin(partial_months)
    )

    previous_partial = (
        pd.to_datetime(
            monthly_metrics["PreviousMonth"]
        )
        .dt.to_period("M")
        .astype(str)
        .isin(partial_months)
    )

    partial_mask = (
        monthly_metrics["GrowthStatus"].eq("comparable")
        & (current_partial | previous_partial)
    )

    monthly_metrics["GrowthStatus"] = (
        monthly_metrics["GrowthStatus"]
        .mask(partial_mask, "partial_period")
        .astype(str)
    )

    monthly_metrics["GrowthRate"] = (
        monthly_metrics["GrowthRate"].round(2)
    )

    monthly_metrics["IsComparable"] = (
        monthly_metrics["GrowthStatus"]
        == "comparable"
    )

    monthly_metrics["Revenue"] = (
        monthly_metrics["Revenue"].round(2)
    )

    return {
        "monthly_revenue": monthly_metrics[
            ["Month", "Revenue"]
        ].copy(),

        "monthly_orders": monthly_metrics[
            ["Month", "Orders"]
        ].copy(),

        "monthly_units_sold": monthly_metrics[
            ["Month", "Units"]
        ].copy(),

        "monthly_aov": monthly_metrics[
            ["Month", "AOV"]
        ].copy(),

        "monthly_revenue_growth": monthly_metrics[
            [
                "Month",
                "GrowthRate",
                "GrowthStatus",
                "IsComparable",
            ]
        ].copy(),
    }

def calculate_sql_time_series_coverage(
    dataframe: pd.DataFrame,
) -> dict:
    """Calculate time series coverage using DuckDB."""

    if not isinstance(dataframe, pd.DataFrame):
        raise TypeError(
            "Input must be a pandas DataFrame."
        )

    if "InvoiceDate" not in dataframe.columns:
        raise ValueError(
            "Missing required column: InvoiceDate"
        )

    prepared_df = dataframe[
        ["InvoiceDate"]
    ].copy()

    prepared_df["InvoiceDate"] = (
        pd.to_datetime(prepared_df["InvoiceDate"])
        .dt.tz_localize(None)
    )

    result = execute_predefined_query(
        prepared_df,
        "time_series_coverage",
    )

    if result.empty:

        return {
            "start_date": None,
            "end_date": None,
            "observed_months": 0,
            "expected_months": 0,
            "missing_month_count": 0,
            "missing_months": [],
            "monthly_coverage_rate": 0.0,
            "partial_month_count": 0,
            "partial_months": [],
        }

    month_labels = (
        result["Month"].dt.strftime("%Y-%m")
    )

    missing_months = month_labels[
        ~result["IsObserved"]
    ].tolist()

    partial_months = month_labels[
        result["IsPartial"]
    ].tolist()

    observed_month_count = int(
        result["IsObserved"].sum()
    )

    expected_month_count = len(result)

    coverage_rate = round(
        observed_month_count
        / expected_month_count
        * 100,
        2,
    )

    return {
        "start_date": result.iloc[0][
            "StartDate"
        ].strftime("%Y-%m-%d"),

        "end_date": result.iloc[0][
            "EndDate"
        ].strftime("%Y-%m-%d"),

        "observed_months": observed_month_count,

        "expected_months": expected_month_count,

        "missing_month_count": len(missing_months),

        "missing_months": missing_months,

        "monthly_coverage_rate": coverage_rate,

        "partial_month_count": len(partial_months),

        "partial_months": partial_months,
    }
