from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request

from app.schemas import AnalysisResponse, AnalyzeRequest, HistoryResponse, ResumeRequest
from app.services.investigations import (
    InvestigationService,
    ThreadNotFoundError,
    ThreadNotPausedError,
)

router = APIRouter(prefix="/api/investigations", tags=["investigations"])


def get_service(request: Request) -> InvestigationService:
    return request.app.state.investigations


Service = Annotated[InvestigationService, Depends(get_service)]


@router.post("/analyze", response_model=AnalysisResponse)
def analyze_log(payload: AnalyzeRequest, service: Service) -> AnalysisResponse:
    return service.analyze(payload.log_entry, payload.thread_id)


@router.post("/{thread_id}/resume", response_model=AnalysisResponse)
def resume_investigation(thread_id: str, payload: ResumeRequest, service: Service) -> AnalysisResponse:
    try:
        return service.resume(thread_id, payload.guidance)
    except ThreadNotFoundError:
        raise HTTPException(status_code=404, detail=f"Thread '{thread_id}' not found.")
    except ThreadNotPausedError:
        raise HTTPException(status_code=409, detail=f"Thread '{thread_id}' is not paused for review.")


@router.get("/{thread_id}", response_model=HistoryResponse)
def get_investigation_history(thread_id: str, service: Service) -> HistoryResponse:
    try:
        return service.history(thread_id)
    except ThreadNotFoundError:
        raise HTTPException(status_code=404, detail=f"Thread '{thread_id}' not found.")
