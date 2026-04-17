from fastapi import APIRouter, HTTPException
from models.schemas import FeedbackRequest
from routers.upload import sessions

router = APIRouter()


@router.post("/feedback")
async def submit_feedback(req: FeedbackRequest):
    session = sessions.get(req.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    session["feedback"].append({
        "question_index": req.question_index,
        "preferred_model": req.preferred_model,
        "thumbs": req.thumbs,
    })

    return {"status": "ok", "message": "Feedback recorded"}
