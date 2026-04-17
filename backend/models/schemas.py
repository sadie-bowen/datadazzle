from pydantic import BaseModel
from typing import Optional


class ColumnInfo(BaseModel):
    name: str
    dtype: str
    sample_values: list[str]
    unique_count: int
    null_count: int


class SchemaInfo(BaseModel):
    session_id: str
    file_name: str
    row_count: int
    columns: list[ColumnInfo]
    preview: list[dict]


class ModelConfig(BaseModel):
    provider: str  # "anthropic" or "google"
    model_name: str


class QueryRequest(BaseModel):
    session_id: str
    question: str
    compare_mode: bool = False
    model_a: ModelConfig = ModelConfig(provider="anthropic", model_name="claude-haiku-4-5-20241022")
    model_b: Optional[ModelConfig] = ModelConfig(provider="google", model_name="gemini-2.0-flash")


class QueryResult(BaseModel):
    model_name: str
    provider: str
    generated_code: str
    explanation: str
    presentation_type: str  # "textual" | "table" | "chart"
    table_data: Optional[list[dict]] = None
    chart_image: Optional[str] = None  # base64 PNG
    error: Optional[str] = None


class QueryResponse(BaseModel):
    session_id: str
    question: str
    results: list[QueryResult]


class FeedbackRequest(BaseModel):
    session_id: str
    question_index: int
    preferred_model: Optional[str] = None  # model name or None for "neither"
    thumbs: Optional[str] = None  # "up" or "down" for single mode
