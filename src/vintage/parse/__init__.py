"""Turn a raw response into one frame: period, value, published_at."""

import pandas as pd


def frame(periods: list[str], values: list[float], stamps: list) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "period": pd.Series(periods, dtype="str"),
            "value": pd.Series(values, dtype="float64"),
            "published_at": pd.Series(stamps, dtype="datetime64[us]"),
        }
    )
