from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode

from customer_support.config import create_llm
from customer_support.nodes import (
    create_classify_operation_node,
    create_handle_order_node,
    request_order_id,
)
from customer_support.routes import route_by_operation, route_order
from customer_support.state import State
from customer_support.tools import tools


def build_graph():
    llm = create_llm()
    llm_with_tools = llm.bind_tools(tools)

    classify_operation = create_classify_operation_node(llm)
    handle_order = create_handle_order_node(llm_with_tools)

    builder = StateGraph(State)

    builder.add_node("classify", classify_operation)
    builder.add_node("order", handle_order)
    builder.add_node("request_order_id", request_order_id)
    builder.add_node("tools", ToolNode(tools))

    builder.add_edge(START, "classify")

    builder.add_conditional_edges(
        "classify",
        route_by_operation,
        {
            "order": "order",
            "__end__": END,
        },
    )

    builder.add_conditional_edges(
        "order",
        route_order,
        {
            "tools": "tools",
            "request_order_id": "request_order_id",
            "__end__": END,
        },
    )

    builder.add_edge("tools", "order")
    builder.add_edge("request_order_id", "order")

    return builder.compile(
        checkpointer=InMemorySaver()
    )