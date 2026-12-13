from typing import Literal

from pydantic import BaseModel, Field


class AnalyzeRequest(BaseModel):
    log_entry: str = Field(..., min_length=1, description="Log entry to analyze")
    thread_id: str | None = Field(default=None, min_length=1)


class ResumeRequest(BaseModel):
    guidance: str = Field(..., min_length=1, description="Analyst override guidance")


class AnalysisResponse(BaseModel):
    thread_id: str
    status: Literal["completed", "paused_for_review"]
    interrupt_prompt: str | None = None
    response: str | None = None


class MessageItem(BaseModel):
    role: str
    content: str


class HistoryResponse(BaseModel):
    thread_id: str
    messages: list[MessageItem]