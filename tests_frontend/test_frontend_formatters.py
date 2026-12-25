import pytest

from frontend.formatters import format_number


@pytest.mark.parametrize(
    "value,decimal_places,expected",
    [
        (111088, 0, "111,088"),
        (200614.62, 2, "200,614.62"),
        (26, 2, "26.00"),
        (0, 0, "0"),
        (-12345, 0, "-12,345"),
        (1234.56, 0, "1,235"),
        (-1234.5, 2, "-1,234.50"),
        (0.0, 2, "0.00"),
        (
            9007199254740993,
            0,
            "9,007,199,254,740,993",
        ),
        (None, 0, "—"),
        ("100", 0, "—"),
        (True, 0, "—"),
        (False, 0, "—"),
        (float("nan"), 2, "—"),
        (float("inf"), 2, "—"),
        (float("-inf"), 2, "—"),
    ],
)
def test_format_number(
    value,
    decimal_places,
    expected,
):
    assert format_number(
        value,
        decimal_places,
    ) == expected
