from langchain.tools import tool, ToolRuntime
from app.repositories import thread_repository
from app.agents.support.context import AgentContext

@tool
async def request_human(
        runtime: ToolRuntime[AgentContext]
) -> dict:
    """Request a human agent to take over the conversation.

Call this tool when:
- The customer explicitly asks to speak with a human, live agent, or support representative.
- The customer is angry, frustrated, or repeatedly dissatisfied with the bot's responses.
- The customer's issue is too complex or falls outside the bot's available capabilities.
- The bot cannot resolve the issue using its available tools and information.

Do NOT call this tool when:
- The customer is simply greeting the bot or making small talk.
- The customer asks a question that the bot can answer using its available tools, such as get_order or product search.
- The issue can be resolved by providing information already available to the bot.
- The customer has not expressed a need for human assistance and the bot can handle the request.

After calling:
- If the handoff is successfully requested, inform the customer that their conversation has been forwarded to a human support agent.
- Explain that a human agent will follow up when available and that the response may not be immediate.
- Never promise a specific response time.
- If a handoff was already requested, inform the customer that their conversation is already waiting for human assistance. Do not claim that another handoff was created.
"""

    async with runtime.context.session_factory() as session:
        result = await thread_repository.request_handoff(
            session,
            runtime.context.thread_id
        )

        return {
            "status": "handoff_requested" if result else "already_waiting_for_human"
        }

    