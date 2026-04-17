import asyncio
import re
from fastapi import APIRouter, HTTPException
from models.schemas import QueryRequest, QueryResponse, QueryResult, ModelConfig
from services.prompt_builder import build_query_prompt, build_explanation_prompt
from services.schema_extractor import schema_to_prompt_string
from services.llm_client import generate
from services.code_executor import execute_code, SecurityError
from services.result_serializer import determine_presentation_type, serialize_table
from routers.upload import sessions

router = APIRouter()


def _clean_code(raw: str) -> str:
    """Strip markdown fences and leading/trailing whitespace from LLM output."""
    code = raw.strip()
    # Remove ```python ... ``` or ``` ... ```
    code = re.sub(r"^```(?:python)?\s*\n?", "", code)
    code = re.sub(r"\n?```\s*$", "", code)
    return code.strip()


async def _run_single_model(
    question: str,
    schema_string: str,
    df,
    model: ModelConfig,
) -> QueryResult:
    # Generate pandas code
    prompt = build_query_prompt(question, schema_string)
    try:
        raw_code = await generate(prompt, model.provider, model.model_name)
    except Exception as e:
        return QueryResult(
            model_name=model.model_name,
            provider=model.provider,
            generated_code="",
            explanation="",
            presentation_type="textual",
            error=f"LLM error: {str(e)}",
        )

    code = _clean_code(raw_code)

    # Execute
    exec_result = await execute_code(code, df)

    if exec_result.error:
        return QueryResult(
            model_name=model.model_name,
            provider=model.provider,
            generated_code=code,
            explanation="",
            presentation_type="textual",
            error=exec_result.error,
        )

    # Determine presentation
    ptype = determine_presentation_type(exec_result.data, exec_result.plot_base64 is not None)
    table_data = serialize_table(exec_result.data)

    # Generate NL explanation
    preview = ""
    if exec_result.data is not None:
        preview = exec_result.data.head(5).to_string()
    explanation_prompt = build_explanation_prompt(question, code, preview)
    try:
        explanation = await generate(explanation_prompt, model.provider, model.model_name)
    except Exception:
        explanation = "Analysis complete."

    return QueryResult(
        model_name=model.model_name,
        provider=model.provider,
        generated_code=code,
        explanation=explanation,
        presentation_type=ptype,
        table_data=table_data,
        chart_image=exec_result.plot_base64,
    )


@router.post("/query", response_model=QueryResponse)
async def run_query(req: QueryRequest):
    session = sessions.get(req.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found. Please upload a CSV first.")

    df = session["df"]
    schema_string = schema_to_prompt_string(
        session["file_name"], df, session["columns"]
    )

    if req.compare_mode and req.model_b:
        # Run both models in parallel
        results = await asyncio.gather(
            _run_single_model(req.question, schema_string, df, req.model_a),
            _run_single_model(req.question, schema_string, df, req.model_b),
        )
        results = list(results)
    else:
        result = await _run_single_model(req.question, schema_string, df, req.model_a)
        results = [result]

    # Store in history
    session["history"].append({
        "question": req.question,
        "results": [r.model_dump() for r in results],
    })

    return QueryResponse(
        session_id=req.session_id,
        question=req.question,
        results=results,
    )


@router.get("/history/{session_id}")
async def get_history(session_id: str):
    session = sessions.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"history": session["history"]}
