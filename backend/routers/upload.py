import uuid
import pandas as pd
from fastapi import APIRouter, UploadFile, File
from models.schemas import SchemaInfo
from services.schema_extractor import extract_schema

router = APIRouter()

# In-memory session store
sessions: dict = {}


@router.post("/upload", response_model=SchemaInfo)
async def upload_csv(file: UploadFile = File(...)):
    df = pd.read_csv(file.file)
    session_id = str(uuid.uuid4())

    columns = extract_schema(df)

    sessions[session_id] = {
        "df": df,
        "file_name": file.filename,
        "columns": columns,
        "history": [],
        "feedback": [],
    }

    return SchemaInfo(
        session_id=session_id,
        file_name=file.filename,
        row_count=len(df),
        columns=columns,
        preview=df.head(5).to_dict(orient="records"),
    )
