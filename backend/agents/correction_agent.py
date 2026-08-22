# import json
# import os

# from dotenv import load_dotenv

# from core.schema import CorrectnessOutput
# from llm_gateway.providers.groq import GroqProvider
# from services.rag.prompts import correctness_prompt

# load_dotenv()


# async def correctness_agent(
#     user_query: str,
#     context: str,
# ) -> CorrectnessOutput:
#     """
#     Evaluate whether retrieved context is relevant and sufficient
#     for a single sub-query.
#     """

#     if not user_query or not user_query.strip():
#         raise ValueError("user_query must not be empty")

#     if not context or not context.strip():
#         raise ValueError("context must not be empty")

#     user_prompt = f"""
# Evaluate the retrieved context for the following sub-query.

# USER SUB-QUERY:
# {user_query}

# RETRIEVED CONTEXT:
# {context}
# """

#     async with GroqProvider(
#         api_key=os.environ["groq_api_key"],
#         model="qwen/qwen3.6-27b",
#     ) as provider:

#         response = await provider.complete(
#             model=None,
#             user_prompt=user_prompt,
#             system_prompt=correctness_prompt,
#             max_tokens=500,
#             temperature=0.0,
#         )

#     try:
#         result_json = json.loads(response)
#     except json.JSONDecodeError as exc:
#         raise RuntimeError(
#             f"Correctness agent returned invalid JSON: {response!r}"
#         ) from exc

#     try:
#         return CorrectnessOutput(**result_json)
#     except Exception as exc:
#         raise RuntimeError(
#             f"Correctness agent returned invalid structure: {result_json!r}"
#         ) from exc


import json
import os

from dotenv import load_dotenv

from core.schema import AssessmentOutput
from llm_gateway.providers.groq import GroqProvider
from services.rag.prompts import correctness_prompt

load_dotenv()


async def correctness_agent(
    user_query: str,
    context: str,
) -> AssessmentOutput:

    if not user_query.strip():
        raise ValueError("user_query must not be empty")

    if not context.strip():
        raise ValueError("context must not be empty")

    user_prompt = f"""
USER SUB-QUERY:
{user_query}

RETRIEVED CONTEXT:
{context}
"""

    async with GroqProvider(
        api_key=os.environ["groq_api_key"],
        model="qwen/qwen3.6-27b",
    ) as provider:

        response = await provider.complete(
            model=None,
            user_prompt=user_prompt,
            system_prompt=correctness_prompt,
            max_tokens=500,
            temperature=0.0,
            response_format={
                "type": "json_object"
            },
        )

    try:
        result_json = json.loads(response)

        return AssessmentOutput(**result_json)

    except json.JSONDecodeError as exc:
        raise RuntimeError(
            f"Correctness agent returned invalid JSON: {response!r}"
        ) from exc