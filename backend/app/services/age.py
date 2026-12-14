from datetime import date


class InvalidBirthDate(ValueError):
    pass


def calculate_age(birth_date: date, on_date: date) -> int:
    """Return completed years. In non-leap years, a Feb 29 birthday is reached on Mar 1."""
    if birth_date > on_date:
        raise InvalidBirthDate("La fecha de nacimiento no puede ser futura")

    birthday_pending = (on_date.month, on_date.day) < (birth_date.month, birth_date.day)
    return on_date.year - birth_date.year - birthday_pending


def validate_adult(birth_date: date, on_date: date) -> None:
    if calculate_age(birth_date, on_date) < 18:
        raise InvalidBirthDate("Debes tener al menos 18 años")
