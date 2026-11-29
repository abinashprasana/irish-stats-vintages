"""Archive of Irish economic statistics."""

from datetime import UTC, datetime


class SchemaError(ValueError):
    """The source answered, but not with the shape this project relies on."""


def utc_naive(moment: datetime) -> datetime:
    """Every stored time is UTC with the zone dropped, so no layer has to convert."""
    return moment.astimezone(UTC).replace(tzinfo=None) if moment.tzinfo else moment
