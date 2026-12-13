from concurrent.futures import ThreadPoolExecutor

from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langgraph.types import interrupt

from app.agent.prompts import ANALYST_OVERRIDE_TEMPLATE, REVIEW_PROMPT, SYSTEM_PROMPT
from app.agent.state import AgentState
from app.tools import TOOL_REGISTRY


def make_agent_node(llm_with_tools):
    def agent_node(state: AgentState) -> dict:
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + state["messages"]
        return {"messages": [llm_with_tools.invoke(messages)]}

    return agent_node


def _run_tool_call(call: dict) -> ToolMessage:
    selected_tool = TOOL_REGISTRY.get(call["name"])
    if selected_tool is None:
        content = f"Error: unknown tool '{call['name']}'."
    else:
        content = str(selected_tool.invoke(call["args"]))
    return ToolMessage(content=content, tool_call_id=call["id"])


def tool_node(state: AgentState) -> dict:
    calls = getattr(state["messages"][-1], "tool_calls", None) or []
    if not calls:
        return {"messages": []}
    with ThreadPoolExecutor(max_workers=len(calls)) as pool:
        results = list(pool.map(_run_tool_call, calls))
    return {"messages": results}


def human_review_node(state: AgentState) -> dict:
    guidance = interrupt(REVIEW_PROMPT)
    return {"messages": [HumanMessage(content=ANALYST_OVERRIDE_TEMPLATE.format(guidance=guidance))]}
