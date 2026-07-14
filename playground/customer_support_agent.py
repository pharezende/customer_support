# Customer support for an online store

import os
from typing import TypedDict, Literal
from IPython.display import Image, display
from dotenv import load_dotenv
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_openrouter import ChatOpenRouter
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_core.tools import tool
from typing import TypedDict, Literal, Annotated
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from pydantic import BaseModel, Field
from langgraph.types import interrupt
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

load_dotenv(override=True)

# ----- Define Tools -----
@tool
def get_order(order_id: str) -> str:
    """Retrieve the current status and details of an order by its ID."""
    fake_data = {
        "1": {
            "product": "Toyota car",
            "status": "Shipped",
            "estimated_delivery": "July 18, 2026",
        },
        "2": {
            "product": "LG television",
            "status": "Processing",
            "estimated_delivery": "July 22, 2026",
        },
    }

    order = fake_data.get(order_id)

    if order is None:
        return f"No data available for order {order_id}"

    return (
        f"Product: {order['product']}; "
        f"status: {order['status']}; "
        f"estimated delivery: {order['estimated_delivery']}."
    )

tools = [get_order]

# ---- Define the state ----
class State(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    content: str


llm = ChatOpenRouter(model="tencent/hy3:free")
llm_with_tools = llm.bind_tools(tools)

# Nodes
def classify_operation(state: State) -> State:
    last_message = [state["messages"][-1].content]
    system_instruction = SystemMessage(
        content=("Determine whether the request is about an order status, a refund, a product question, or an unsupported topic."
        "The output should be: order, refund, product or unsupported.")
    )
    result = llm.invoke([system_instruction] + last_message)
    return {"content": result.content.strip().lower()}

def route_by_operation(state: State) -> Literal["order"]:
    if state["content"] == "order":
        return "order"
    elif state["content"] == "refund":
        print("Refund")
    elif state["content"] == "product":
        print("Product")
    else:
        print("Unsupported")

def handle_order(state: State) -> State:
    system_instruction = SystemMessage(
        content=("Extract the order ID from the user's message."
        "If an order ID is present, call the get_order tool using that ID and return the order information directly." 
        "If ID is not present, return exactly not found in the message content and nothing else. Do not invent an order ID.")
    )
    result = llm_with_tools.invoke([system_instruction] + state["messages"])
    print(result.content)
    return {"messages": [result]}

def request_order_id(state: State):
    order_id = interrupt({
        "type": "missing_information",
        "question": "Please provide your order ID:"
    })

    return {
        "messages": [
            HumanMessage(content=f"My order ID is {order_id}")
        ]
    }

def route_order(
    state: State,
) -> Literal["tools", "request_order_id", "__end__"]:
    last_message = state["messages"][-1]

    # The model requested a tool
    if getattr(last_message, "tool_calls", None):
        return "tools"

    # Your extraction/classification logic should populate this field
    if  "not found" in last_message.content.strip().lower():
        return "request_order_id"

    return "__end__"



# ---- 5. Build the graph ----
builder = StateGraph(State)
builder.add_node("classify", classify_operation)
builder.add_node("order", handle_order)
builder.add_node("request_order_id", request_order_id)
builder.add_node("tools", ToolNode(tools))

builder.add_edge(START, "classify")
builder.add_conditional_edges(
    "classify",
    route_by_operation,
    {"order": "order"},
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

#builder.add_conditional_edges("order", tools_condition)
builder.add_edge("request_order_id", "order")
builder.add_edge("tools", "order")
#builder.add_edge("order", END)

graph = builder.compile(checkpointer=InMemorySaver())


if __name__ == "__main__": 
    config = {
        "configurable": {
            "thread_id": "order-session-1"
        }
    }
    #display(Image(graph.get_graph().draw_mermaid_png()))
    human_instruction = HumanMessage(content=("What is the order status of my product? I do not know the ID."))
    result = graph.invoke({"messages":[human_instruction]}, config=config)

    while "__interrupt__" in result:
        interrupt_value = result["__interrupt__"][0].value

        if isinstance(interrupt_value, dict):
            question = interrupt_value["question"]
        else:
            question = interrupt_value

        user_answer = input(f"{question} ")

        result = graph.invoke(
            Command(resume=user_answer),
            config=config,
        )

    print("\nFinal response:")

    for message in result["messages"]:
        print(f"{type(message).__name__}: {message.content}")