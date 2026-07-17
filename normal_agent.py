from langchain.agents import create_agent
from langchain_openrouter import ChatOpenRouter
from tools import (
    list_tables,
    execute_sql,
    get_sample_data,
    get_table_schema,
)
from prompts import SYSTEM_PROMPT
from langchain.agents.middleware import (
    PIIMiddleware,
    ToolRetryMiddleware,
    SummarizationMiddleware,
)
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from middlewares import StructuredOutputMiddleware

load_dotenv()

llm = ChatOpenRouter(model="google/gemini-3.5-flash")


class AgentResponseFormat(BaseModel):
    query: str = Field(
        description="The final SQL query that was successfully executed."
    )
    answer: str = Field(description="The final answer to present to the user.")
    assumptions: list[str] = Field(
        default_factory=list,
        description="Any assumptions made while answering. Leave empty if none.",
    )
    confidence: float = Field(
        ge=0.0,
        le=1.0,
        description="Confidence that the answer is correct based on the available schema and query results.",
    )


agent = create_agent(
    model=llm,
    tools=[
        list_tables,
        get_table_schema,
        get_sample_data,
        execute_sql,
    ],
    system_prompt=SYSTEM_PROMPT,
    middleware=[
        ToolRetryMiddleware(max_retries=3),
        PIIMiddleware(pii_type="email"),
        SummarizationMiddleware(model=llm),
        StructuredOutputMiddleware(),
    ],
    response_format=AgentResponseFormat,
)
