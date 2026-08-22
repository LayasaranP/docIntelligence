# from core.schema import OrchestratorOutput
# from services.rag.prompts import orchestration_prompt
# from llm_gateway.providers.groq import GroqProvider
# import json
# import os
# from dotenv import load_dotenv

# load_dotenv()  # Load environment variables from .env file

# async def orchestrator_agent(user_query: str) -> OrchestratorOutput:
#     async with GroqProvider(
#         api_key=os.environ["groq_api_key"],
#     ) as provider:

#         response = await provider.complete(
#             model="qwen/qwen3.6-27b",
#             user_prompt=(
#                 "Analyze and process the following user query.\n\n"
#                 f"USER QUERY:\n{user_query}"
#             ),
#             system_prompt=orchestration_prompt,
#             max_tokens=500,
#             temperature=0.6,
#         )

#     try:
#         result_json = json.loads(response)
#         return OrchestratorOutput(**result_json)
#     except json.JSONDecodeError as exc:
#         raise RuntimeError(
#             f"Groq returned invalid JSON: {response!r}"
#         ) from exc


import json
import os

from dotenv import load_dotenv

from core.schema import OrchestratorOutput
from llm_gateway.providers.groq import GroqProvider
from services.rag.prompts import orchestration_prompt

load_dotenv()


async def orchestrator_agent(
    user_query: str,
) -> OrchestratorOutput:

    async with GroqProvider(
        api_key=os.environ["groq_api_key"],
        model="qwen/qwen3.6-27b",
    ) as provider:

        response = await provider.complete(
            model=None,
            user_prompt=(
                "Analyze and process the following user query.\n\n"
                f"USER QUERY:\n{user_query}"
            ),
            system_prompt=orchestration_prompt,
            max_tokens=500,
            temperature=0.6,
            response_format={
                "type": "json_object"
        },
    )

    try:
        result_json = json.loads(response)
        return OrchestratorOutput(**result_json)

    except json.JSONDecodeError as exc:
        raise RuntimeError(
            f"Orchestrator returned invalid JSON: {response!r}"
        ) from exc