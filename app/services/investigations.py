from uuid import uuid4

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.types import Command

from app.schemas import AnalysisResponse, HistoryResponse, MessageItem


class ThreadNotFoundError(Exception):
    pass


class ThreadNotPausedError(Exception):
    pass


def _extract_text(content: object) -> str:
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts: list[str] = []
        for item in content:
            if isinstance(item, str):
                cleaned = item.strip()
                if cleaned:
                    parts.append(cleaned)
            elif isinstance(item, dict) and item.get("type") == "text":
                cleaned = str(item.get("text", "")).strip()
                if cleaned:
                    parts.append(cleaned)
        return "\n".join(parts)
    return str(content or "").strip()


def _message_role(msg) -> str:
    if isinstance(msg, HumanMessage):
        return "user"
    if isinstance(msg, AIMessage):
        return "assistant"
    if isinstance(msg, ToolMessage):
        return "tool"
    return getattr(msg, "type", "message")


def _latest_ai_text(messages: list) -> str | None:
    for msg in reversed(messages):
        if isinstance(msg, AIMessage):
            text = _extract_text(msg.content)
            if text:
                return text
    return None


def _interrupt_prompt(snapshot) -> str | None:
    for task in getattr(snapshot, "tasks", ()) or ():
        for intr in getattr(task, "interrupts", ()) or ():
            value = getattr(intr, "value", intr)
            if value:
                return str(value)
    return None


class InvestigationService:
    def __init__(self, graph):
        self._graph = graph

    @staticmethod
    def _config(thread_id: str) -> dict:
        return {"configurable": {"thread_id": thread_id}}

    def _response(self, thread_id: str) -> AnalysisResponse:
        snapshot = self._graph.get_state(self._config(thread_id))
        messages = snapshot.values.get("messages", []) if snapshot.values else []
        prompt = _interrupt_prompt(snapshot)

        if snapshot.next or prompt is not None:
            return AnalysisResponse(
                thread_id=thread_id,
                status="paused_for_review",
                interrupt_prompt=prompt or "Analyst review required.",
                response=_latest_ai_text(messages),
            )

        return AnalysisResponse(
            thread_id=thread_id,
            status="completed",
            response=_latest_ai_text(messages),
        )

    def analyze(self, log_entry: str, thread_id: str | None = None) -> AnalysisResponse:
        thread_id = thread_id or str(uuid4())
        self._graph.invoke(
            {"messages": [HumanMessage(content=log_entry)]},
            config=self._config(thread_id),
        )
        return self._response(thread_id)

    def resume(self, thread_id: str, guidance: str) -> AnalysisResponse:
        config = self._config(thread_id)
        snapshot = self._graph.get_state(config)
        if not snapshot.values:
            raise ThreadNotFoundError(thread_id)
        if not snapshot.next:
            raise ThreadNotPausedError(thread_id)

        self._graph.invoke(Command(resume=guidance), config=config)
        return self._response(thread_id)

    def history(self, thread_id: str) -> HistoryResponse:
        snapshot = self._graph.get_state(self._config(thread_id))
        if not snapshot.values:
            raise ThreadNotFoundError(thread_id)

        messages = [
            MessageItem(role=_message_role(m), content=_extract_text(m.content))
            for m in snapshot.values.get("messages", [])
        ]
        return HistoryResponse(thread_id=thread_id, messages=messages)