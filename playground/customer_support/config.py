from dotenv import load_dotenv
from langchain_openrouter import ChatOpenRouter


load_dotenv(override=True)


def create_llm() -> ChatOpenRouter:
    return ChatOpenRouter(
        model="tencent/hy3:free",
    )
