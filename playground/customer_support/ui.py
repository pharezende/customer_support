import uuid

import gradio as gr
from langchain_core.messages import HumanMessage
from langgraph.types import Command

from .graph import build_graph


graph = build_graph()


def extract_final_response(result: dict) -> str:
    for message in reversed(result.get("messages", [])):
        content = getattr(message, "content", None)

        if content:
            return str(content)

    return "No response was generated."


def chat(
    message: str,
    history: list,
    session: dict | None,
):
    if session is None:
        session = {
            "thread_id": str(uuid.uuid4()),
            "interrupted": False,
        }

    config = {
        "configurable": {
            "thread_id": session["thread_id"]
        }
    }

    if session["interrupted"]:
        result = graph.invoke(
            Command(resume=message),
            config=config,
        )
    else:
        result = graph.invoke(
            {
                "messages": [
                    HumanMessage(content=message)
                ]
            },
            config=config,
        )

    if "__interrupt__" in result:
        interrupt_value = result["__interrupt__"][0].value

        if isinstance(interrupt_value, dict):
            response = interrupt_value.get(
                "question",
                "Please provide the requested information.",
            )
        else:
            response = str(interrupt_value)

        session["interrupted"] = True
        return response, session

    session["interrupted"] = False

    return extract_final_response(result), session


with gr.Blocks(title="Customer Support Agent") as demo:
    session = gr.State(None)

    chatbot = gr.Chatbot(
        value=[
            {
                "role": "assistant",
                "content": (
                    "Welcome! I can help you check your order status. "
                    "Please describe your request."
                ),
            }
        ],
        label="Customer Support",
    )
    
    textbox = gr.Textbox(
        placeholder="Ask about your order...",
        label="Message",
    )

    gr.ChatInterface(
        fn=chat,
        chatbot=chatbot,
        textbox=textbox,
        additional_inputs=[session],
        additional_outputs=[session],
    )



if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
    )