from langgraph.graph import END, START, StateGraph

from app.agent.llm import create_llm
from app.agent.nodes import human_review_node, make_agent_node, tool_node
from app.agent.routing import should_continue
from app.agent.state import AgentState
from app.tools import ALL_TOOLS


def build_graph(checkpointer, llm=None):
    llm = llm or create_llm()

    builder = StateGraph(AgentState)
    builder.add_node("agent", make_agent_node(llm.bind_tools(ALL_TOOLS)))
    builder.add_node("tools", tool_node)
    builder.add_node("human_review", human_review_node)

    builder.add_edge(START, "agent")
    builder.add_edge("tools", "agent")
    builder.add_edge("human_review", "agent")
    builder.add_conditional_edges(
        "agent",
        should_continue,
        {"tools": "tools", "human_review": "human_review", END: END},
    )

    return builder.compile(checkpointer=checkpointer)
