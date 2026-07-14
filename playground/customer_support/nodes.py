from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.types import interrupt
from .state import State

def create_classify_operation_node(llm: BaseChatModel):
    def classify_operation(state: State):
        system_instruction = SystemMessage(
            content=(
                "Classify the latest user request into exactly one category: "
                "order, refund, product, or unsupported. "
                "Return only the category name."
            )
        )

        result = llm.invoke(
            [system_instruction] + [state["messages"][-1]],
        )

        return {
            "operation": result.content.strip().lower()
        }

    return classify_operation

def create_handle_order_node(llm_with_tools: BaseChatModel):
    def handle_order(state: State):
        system_instruction = SystemMessage(
            content=(
                "You handle order-status requests. "
                "If the user has provided an order ID and the order has not "
                "yet been retrieved, call the get_order tool using that ID. "
                "If no order ID is present, return exactly: not found "
                "Do not invent an order ID. "
                "When a tool result is available, answer directly and concisely."
            )
        )

        result = llm_with_tools.invoke(
            [system_instruction] + state["messages"]
        )

        return {
            "messages": [result]
        }

    return handle_order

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
