"""The shape every parsed response must have before it reaches the store."""

import numpy as np
import pandera.pandas as pa

PARSED = pa.DataFrameSchema(
    {
        "period": pa.Column(
            str, pa.Check.str_matches(r"^\d{4}-(0[1-9]|1[0-2]|Q[1-4])$"), unique=True
        ),
        "value": pa.Column(
            float, pa.Check(lambda values: np.isfinite(values), ignore_na=True), nullable=True
        ),
        "published_at": pa.Column("datetime64[us]"),
    },
    # An empty response would otherwise read as every period being withdrawn.
    checks=pa.Check(lambda df: len(df) > 0, error="no rows"),
    strict=True,
)

# A source's own history: many versions per period, each one a real value.
HISTORY = pa.DataFrameSchema(
    {
        "period": pa.Column(str, pa.Check.str_matches(r"^\d{4}-(0[1-9]|1[0-2]|Q[1-4])$")),
        "value": pa.Column(float, pa.Check(lambda values: np.isfinite(values))),
        "published_at": pa.Column("datetime64[us]"),
    },
    unique=["period", "published_at"],
    checks=pa.Check(lambda df: len(df) > 0, error="no rows"),
    strict=True,
)
