from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langgraph.checkpoint.postgres import PostgresSaver
from langchain_openrouter import ChatOpenRouter
from deepagents import create_deep_agent
from prompts import SYSTEM_PROMPT
from deepagents.backends.utils import create_file_data
from pathlib import Path
from langchain.agents.middleware import ToolRetryMiddleware, SummarizationMiddleware

from tools import (
    list_tables,
    get_table_schema,
    get_sample_data,
    execute_sql,
)

load_dotenv()

llm = ChatOpenRouter(model="google/gemini-3.5-flash")


class AgentResponseFormat(BaseModel):
    query: str = Field(
        description="The final SQL query that was successfully executed."
    )

    answer: str = Field(description="The final answer to present to the user.")

    assumptions: list[str] = Field(
        default_factory=list, description="Any assumptions made while answering."
    )

    confidence: float = Field(ge=0, le=1, description="Confidence in the answer.")


POSTGRES_URL = "postgresql://priyansh:Priyansh%4025@localhost:5432/chat_db"

BASE_DIR = Path(__file__).resolve().parent

skill_dirs = [
    "analytics",
    "error-recovery",
    "postgres",
    "result-analysis",
    "sql-optimization",
    "sql-planning",
]
skills_files = {
    f"/skills/{name}/SKILL.md": create_file_data(
        (BASE_DIR / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
    )
    for name in skill_dirs
}
agents_md = (BASE_DIR / "Agents.md").read_text(encoding="utf-8")
skills_files["/Agents.md"] = create_file_data(agents_md)
tool_middleware = ToolRetryMiddleware(max_retries=3)
summarization_middleware = SummarizationMiddleware(model=llm)


def create_sql_agent():
    checkpointer_cm = PostgresSaver.from_conn_string(POSTGRES_URL)
    checkpointer = checkpointer_cm.__enter__()

    checkpointer.setup()

    agent = create_deep_agent(
        model=llm,
        tools=[
            list_tables,
            get_table_schema,
            get_sample_data,
            execute_sql,
        ],
        system_prompt=SYSTEM_PROMPT,
        memory=["/Agents.md"],  # add leading slash
        skills=["/skills/"],
        response_format=AgentResponseFormat,
        checkpointer=checkpointer,
        middleware=[tool_middleware],
    )

    return agent, checkpointer_cm
