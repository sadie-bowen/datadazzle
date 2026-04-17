import pandas as pd
from models.schemas import ColumnInfo


def extract_schema(df: pd.DataFrame) -> list[ColumnInfo]:
    columns = []
    for col in df.columns:
        series = df[col]
        dtype = _classify_dtype(series)
        samples = series.dropna().unique()[:5]
        sample_strs = [str(v) for v in samples]

        columns.append(ColumnInfo(
            name=col,
            dtype=dtype,
            sample_values=sample_strs,
            unique_count=int(series.nunique()),
            null_count=int(series.isnull().sum()),
        ))
    return columns


def _classify_dtype(series: pd.Series) -> str:
    if pd.api.types.is_datetime64_any_dtype(series):
        return "datetime"
    if pd.api.types.is_numeric_dtype(series):
        if series.nunique() <= 20:
            return "categorical_numeric"
        return "numeric"
    # Try parsing as datetime
    try:
        pd.to_datetime(series.dropna().head(20), format="mixed")
        return "datetime"
    except (ValueError, TypeError):
        pass
    if series.nunique() <= 30:
        return "categorical"
    return "text"


def schema_to_prompt_string(file_name: str, df: pd.DataFrame, columns: list[ColumnInfo]) -> str:
    lines = [f'Dataset: {file_name} ({len(df)} rows, {len(columns)} columns)', 'Columns:']
    for col in columns:
        samples = ", ".join(f'"{v}"' if col.dtype in ("categorical", "text") else str(v)
                           for v in col.sample_values[:3])
        extra = ""
        if col.dtype == "numeric":
            series = df[col.name]
            extra = f", range [{series.min()}, {series.max()}], mean={series.mean():.2f}"
        elif col.dtype in ("categorical", "categorical_numeric"):
            extra = f", {col.unique_count} unique values"
        lines.append(f'- "{col.name}" ({col.dtype}): e.g. {samples}{extra}')
    return "\n".join(lines)
