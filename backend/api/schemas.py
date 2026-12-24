from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    FiniteFloat,
    model_validator,
)

from backend.query_plan import (
    Dimension,
    Metric,
    QueryPlan,
)

class HealthResponse(BaseModel):
    """Health endpoint yanit modelini tanimlar."""

    model_config = ConfigDict(extra="forbid")

    status: Literal["healthy"]

    service: str = Field(
        min_length=1,
    )

class ReportMetadata(BaseModel):
    """Analiz raporunun metadata semasi."""

    model_config = ConfigDict(extra="forbid")

    generated_at: str = Field(min_length=1)
    source: str = Field(min_length=1)
    report_type: Literal["data_quality"]
    sample_size: int = Field(ge=1)


class QualityMetrics(BaseModel):
    """Veri kalitesi metriklerinin semasi."""

    model_config = ConfigDict(extra="forbid")

    total_rows: int = Field(ge=1)
    total_columns: int = Field(ge=0)
    missing_values: int = Field(ge=0)
    duplicate_rows: int = Field(ge=0)
    invalid_quantity: int = Field(ge=0)
    invalid_price: int = Field(ge=0)


class CleaningMetrics(BaseModel):
    """Veri temizleme metriklerinin semasi."""

    model_config = ConfigDict(extra="forbid")

    raw_rows: int = Field(ge=1)
    cleaned_rows: int = Field(ge=0)
    removed_rows: int = Field(ge=0)
    retention_rate: float = Field(ge=0, le=100)
    remaining_duplicates: int = Field(ge=0)
    remaining_missing_customers: int = Field(ge=0)

MetricCount = Annotated[
    int,
    Field(ge=0),
]

MetricAmount = Annotated[
    FiniteFloat,
    Field(ge=0),
]

MetricRate = Annotated[
    FiniteFloat,
    Field(ge=0, le=100),
]


class MetricsModel(BaseModel):
    """Metrik semalari icin ortak temel model."""

    model_config = ConfigDict(extra="forbid")

class ProductMetric(MetricsModel):
    stock_code: str = Field(alias="StockCode")
    description: str | None = Field(
        alias="Description"
    )


class ProductQuantity(ProductMetric):
    quantity: MetricCount = Field(alias="Quantity")


class ProductRevenue(ProductMetric):
    revenue: MetricAmount = Field(alias="Revenue")


class CustomerRevenue(MetricsModel):
    customer_id: str = Field(alias="Customer ID")
    revenue: MetricAmount = Field(alias="Revenue")


class DailyRevenue(MetricsModel):
    date: str = Field(alias="Date")
    revenue: MetricAmount = Field(alias="Revenue")


class DailyOrders(MetricsModel):
    date: str = Field(alias="Date")
    orders: MetricCount = Field(alias="Orders")


class MonthlyRevenue(MetricsModel):
    month: str = Field(alias="Month")
    revenue: MetricAmount = Field(alias="Revenue")


class MonthlyOrders(MetricsModel):
    month: str = Field(alias="Month")
    orders: MetricCount = Field(alias="Orders")


class MonthlyAOV(MetricsModel):
    month: str = Field(alias="Month")
    aov: MetricAmount = Field(alias="AOV")


class MonthlyUnits(MetricsModel):
    month: str = Field(alias="Month")
    units: MetricCount = Field(alias="Units")


class MonthlyGrowth(MetricsModel):
    month: str = Field(alias="Month")

    growth_rate: FiniteFloat | None = Field(
        alias="GrowthRate"
    )

    growth_status: Literal[
        "no_previous_month",
        "missing_previous_month",
        "zero_previous_revenue",
        "partial_period",
        "comparable",
    ] = Field(alias="GrowthStatus")

    is_comparable: bool = Field(
        alias="IsComparable"
    )


class TimeSeriesCoverage(MetricsModel):
    start_date: str | None
    end_date: str | None

    observed_months: MetricCount
    expected_months: MetricCount
    missing_month_count: MetricCount
    missing_months: list[str]

    monthly_coverage_rate: MetricRate

    partial_month_count: MetricCount
    partial_months: list[str]

class SalesMetrics(MetricsModel):
    """Satis analitigi yanit semasi."""

    total_revenue: MetricAmount
    average_order_value: MetricAmount
    total_orders: MetricCount

    top_selling_products: list[ProductQuantity]
    top_revenue_products: list[ProductRevenue]

    total_units_sold: MetricCount
    average_items_per_order: MetricAmount

    total_customers: MetricCount
    average_orders_per_customer: MetricAmount

    repeat_customers: MetricCount
    repeat_customer_rate: MetricRate

    average_revenue_per_customer: MetricAmount

    top_revenue_customers: list[CustomerRevenue]
    top_customer_revenue_share: MetricRate

    average_units_per_customer: MetricAmount

    single_purchase_customers: MetricCount
    single_purchase_customer_rate: MetricRate

    daily_revenue: list[DailyRevenue]
    monthly_revenue: list[MonthlyRevenue]
    monthly_orders: list[MonthlyOrders]
    daily_orders: list[DailyOrders]
    monthly_aov: list[MonthlyAOV]
    monthly_units_sold: list[MonthlyUnits]
    monthly_revenue_growth: list[MonthlyGrowth]

    customer_data_coverage: MetricRate
    customer_revenue_coverage: MetricRate

    time_series_coverage: TimeSeriesCoverage

class AnalysisResponse(BaseModel):
    """Merkezi analiz API yanit semasi."""

    model_config = ConfigDict(extra="forbid")

    metadata: ReportMetadata
    quality_metrics: QualityMetrics
    cleaning_metrics: CleaningMetrics
    sales_metrics: SalesMetrics

class ErrorResponse(BaseModel):
    """Standart API hata yanit modeli."""

    model_config = ConfigDict(extra="forbid")

    code: str = Field(min_length=1)
    detail: str = Field(min_length=1)

QueryColumn = Metric | Dimension

QueryValue = str | int | float | None


class QueryResponseMetadata(BaseModel):
    """Metadata for an analytical query response."""

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
    )

    source: str = Field(min_length=1)

    raw_rows: MetricCount
    cleaned_rows: MetricCount
    result_rows: MetricCount


class QueryResponse(BaseModel):
    """Structured analytical query response."""

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        allow_inf_nan=False,
    )

    metadata: QueryResponseMetadata

    query_plan: QueryPlan

    columns: list[QueryColumn]

    rows: list[dict[QueryColumn, QueryValue]]

    @model_validator(mode="after")
    def validate_result(self) -> "QueryResponse":

        expected_columns = [
            self.query_plan.metric
        ]

        if self.query_plan.group_by is not None:
            expected_columns.insert(
                0,
                self.query_plan.group_by,
            )

        if self.columns != expected_columns:
            raise ValueError(
                "Result columns do not match query plan."
            )

        if (
            self.metadata.cleaned_rows
            > self.metadata.raw_rows
        ):
            raise ValueError(
                "Cleaned rows exceed raw rows."
            )

        if self.metadata.result_rows != len(self.rows):
            raise ValueError(
                "Result row count mismatch."
            )

        if len(self.rows) > self.query_plan.limit:
            raise ValueError(
                "Result exceeds query limit."
            )

        for row in self.rows:
            if set(row) != set(self.columns):
                raise ValueError(
                    "Result row columns mismatch."
                )

            metric_value = row[
                self.query_plan.metric
            ]

            if type(metric_value) not in (int, float):
                raise ValueError(
                    "Metric value must be numeric."
                )

            if self.query_plan.group_by is not None:
                dimension_value = row[
                    self.query_plan.group_by
                ]

                if type(dimension_value) not in (
                    str,
                    type(None),
                ):
                    raise ValueError(
                        "Dimension value must be text or null."
                    )

        return self
