from datetime import date

import pytest

from app.services.age import InvalidBirthDate, calculate_age


@pytest.mark.parametrize(
    ("birth_date", "on_date", "age"),
    [
        (date(2008, 12, 14), date(2026, 12, 13), 17),
        (date(2008, 12, 14), date(2026, 12, 14), 18),
        (date(2008, 12, 14), date(2026, 12, 15), 18),
        (date(2008, 12, 31), date(2026, 1, 1), 17),
        (date(2008, 2, 29), date(2026, 2, 28), 17),
        (date(2008, 2, 29), date(2026, 3, 1), 18),
        (date(2008, 2, 29), date(2028, 2, 29), 20),
        (date(2026, 12, 14), date(2026, 12, 14), 0),
    ],
)
def test_calculate_age_counts_completed_years(birth_date, on_date, age):
    assert calculate_age(birth_date, on_date) == age


def test_calculate_age_rejects_future_birth_dates():
    with pytest.raises(InvalidBirthDate, match="La fecha de nacimiento no puede ser futura"):
        calculate_age(date(2026, 12, 15), date(2026, 12, 14))
