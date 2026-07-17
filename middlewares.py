from copy import deepcopy

from langchain.agents.middleware import AgentMiddleware
from langchain_core.messages import AIMessage


class StructuredOutputMiddleware(AgentMiddleware):
    """
    Copies the structured_response onto the final AIMessage as an
    additional field named `structured_output`.
    """

    def after_agent(self, state, runtime):
        structured = state.get("structured_response")

        if structured is None:
            return None

        messages = deepcopy(state["messages"])

        if not messages:
            return None

        last_message = messages[-1]

        if isinstance(last_message, AIMessage):
            last_message.additional_kwargs["structured_output"] = (
                structured.model_dump()
                if hasattr(structured, "model_dump")
                else structured
            )

            messages[-1] = last_message

        return {"messages": messages}
