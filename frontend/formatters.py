"""Formatting helpers for the InsightAI dashboard."""

import math


def format_number(
    value: object,
    decimal_places: int = 0,
) -> str:
    """Format a numeric value for dashboard display."""

    if isinstance(value, bool):
        return "—"

    if not isinstance(value, (int, float)):
        return "—"

    if isinstance(value, float) and not math.isfinite(value):
        return "—"

    if isinstance(value, int) and decimal_places == 0:
        return f"{value:,}"

    return f"{value:,.{decimal_places}f}"
