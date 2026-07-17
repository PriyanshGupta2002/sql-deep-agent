from database_connection import db
from deep_sql_agent import create_sql_agent, skills_files
from normal_agent import agent
from langchain_core.messages import AIMessage, ToolMessage

import uuid

thread_id = str(uuid.uuid4())

print(thread_id)


def run_agent():
    agent, checkpointer_cm = create_sql_agent()
    try:
        connection_string = (
            "postgresql+psycopg2://priyansh:Priyansh%4025@localhost:5432/dvdrental"
        )
        config = {"configurable": {"thread_id": thread_id}}

        db.connect(connection_string)

        for event in agent.stream(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": """
Who are top 10 customers?
""",
                    }
                ],
                "files": skills_files,
            },
            stream_mode="updates",
            config=config,
        ):
            for node, value in event.items():
                print(f"\n===== {node.upper()} =====")

                if value is None:
                    continue

                if "messages" in value:
                    for message in value["messages"]:
                        print(message.pretty_repr())
    finally:
        checkpointer_cm.__exit__(None, None, None)


def run_normal_agent():

    connection_string = (
        "postgresql+psycopg2://priyansh:Priyansh%4025@localhost:5432/dvdrental"
    )
    config = {"configurable": {"thread_id": thread_id}}

    db.connect(connection_string)

    for event in agent.stream(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "Which customers rented movies that were never returned?",
                }
            ],
            "files": skills_files,
        },
        stream_mode="updates",
        config=config,
    ):
        for node, value in event.items():
            print(f"\n===== {node.upper()} =====")

            if value is None:
                continue

            if "messages" in value:
                for message in value["messages"]:
                    print(message.pretty_repr())


if __name__ == "__main__":
    run_agent()
