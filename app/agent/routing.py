from langchain_core.messages import BaseMessage, HumanMessage, ToolMessage
from langgraph.graph import END

from app.agent.prompts import ANALYST_OVERRIDE_PREFIX
from app.agent.state import AgentState

STRIP_CHARS = ".,!?;:\"'()[]{}<>"


def _has_analyst_override(messages: list[BaseMessage]) -> bool:
    return any(
        isinstance(m, HumanMessage) and str(m.content).startswith(ANALYST_OVERRIDE_PREFIX)
        for m in messages
    )


def _contains_whole_word(text: str, word: str) -> bool:
    return any(token.strip(STRIP_CHARS).upper() == word.upper() for token in text.split())


def should_continue(state: AgentState) -> str:
    messages = state["messages"]
    last = messages[-1]

    if getattr(last, "tool_calls", None):
        return "tools"

    if _has_analyst_override(messages):
        return END

    tool_text = " ".join(str(m.content) for m in messages if isinstance(m, ToolMessage))
    if "SUSPICIOUS" in tool_text:
        return "human_review"

    reply = str(getattr(last, "content", ""))
    if _contains_whole_word(reply, "SAFE") or _contains_whole_word(reply, "IGNORE"):
        return "human_review"

    return END
