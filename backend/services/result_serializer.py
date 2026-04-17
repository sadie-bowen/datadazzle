import pandas as pd
from typing import Optional


def determine_presentation_type(
    data: Optional[pd.DataFrame],
    has_plot: bool,
) -> str:
    if has_plot:
        return "chart"
    if data is None:
        return "textual"
    if len(data) == 1 and len(data.columns) <= 2:
        return "textual"
    return "table"


def serialize_table(df: Optional[pd.DataFrame]) -> Optional[list[dict]]:
    if df is None:
        return None
    return df.head(100).to_dict(orient="records")
