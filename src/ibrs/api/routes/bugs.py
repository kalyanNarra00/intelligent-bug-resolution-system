from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()
_bugs: dict[str, dict] = {}


class BugSubmitRequest(BaseModel):
    title: str
    error_message: str = ""
    stack_trace: str = ""
    log_snippet: str = ""
    repo_path: str = ""


class BugSubmitResponse(BaseModel):
    bug_id: str
    status: str


@router.post("/bugs", response_model=BugSubmitResponse)
def submit_bug(request: BugSubmitRequest):
    from ibrs.models import BugReport

    bug = BugReport(
        title=request.title,
        error_message=request.error_message,
        stack_trace=request.stack_trace,
        log_snippet=request.log_snippet,
        repo_path=request.repo_path,
    )
    _bugs[bug.id] = {"bug": bug.model_dump(), "resolution": None}
    return BugSubmitResponse(bug_id=bug.id, status="received")


@router.get("/bugs/{bug_id}")
def get_bug(bug_id: str):
    entry = _bugs.get(bug_id)
    if not entry:
        return {"error": "Bug not found"}
    return entry
