from langchain_core.messages import HumanMessage
from langgraph.types import Command

from customer_support.graph import build_graph


def print_messages(result: dict) -> None:
    for message in result["messages"]:
        content = message.content

        if content:
            print(f"{type(message).__name__}: {content}")


def run() -> None:
    graph = build_graph()

    config = {
        "configurable": {
            "thread_id": "order-session-1"
        }
    }

    result = graph.invoke(
        {
            "messages": [
                HumanMessage(
                    content=(
                        "What is the order status of my product? "
                        "I do not know the ID."
                    )
                )
            ]
        },
        config=config,
    )

    while "__interrupt__" in result:
        interrupt_value = result["__interrupt__"][0].value

        if isinstance(interrupt_value, dict):
            question = interrupt_value.get(
                "question",
                "Please provide the requested information:",
            )
        else:
            question = str(interrupt_value)

        user_answer = input(f"{question} ")

        result = graph.invoke(
            Command(resume=user_answer),
            config=config,
        )

    print("\nFinal conversation:")
    print_messages(result)


if __name__ == "__main__":
    run()