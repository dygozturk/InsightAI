from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
)


Metric = Literal[
    "row_count",
    "total_revenue",
    "total_orders",
    "total_units_sold",
]

Dimension = Literal[
    "country",
    "stock_code",
]

SortDirection = Literal[
    "asc",
    "desc",
]

FilterValue = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        max_length=200,
    ),
]

MAX_QUERY_LIMIT = 1000

DEFAULT_QUERY_LIMIT = 100


class QueryFilters(BaseModel):
    """Supported analytical query filters."""

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        frozen=True,
        revalidate_instances="always",
    )

    country: FilterValue | None = None

    stock_code: FilterValue | None = None


class QueryPlan(BaseModel):
    """Validated analytical query specification."""

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        frozen=True,
        revalidate_instances="always",
    )

    metric: Metric

    group_by: Dimension | None = None

    filters: QueryFilters = Field(
        default_factory=QueryFilters,
    )

    sort_direction: SortDirection = "desc"

    limit: int = Field(
        default=DEFAULT_QUERY_LIMIT,
        ge=1,
        le=MAX_QUERY_LIMIT,
    )
