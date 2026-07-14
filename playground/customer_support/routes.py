from typing import Literal
from .state import State


def route_by_operation(state: State) -> Literal["order"]:
    if state["operation"] == "order":
        return "order"
    elif state["operation"] == "refund":
        print("Refund")
    elif state["operation"] == "product":
        print("Product")
    else:
        print("Unsupported")


def route_order(
    state: State,
) -> Literal["tools", "request_order_id", "__end__"]:
    last_message = state["messages"][-1]

    # The model requested a tool
    if getattr(last_message, "tool_calls", None):
        return "tools"

    # Your extraction/classification logic should populate this field
    if "not found" in last_message.content.strip().lower():
        return "request_order_id"

    return "__end__"
