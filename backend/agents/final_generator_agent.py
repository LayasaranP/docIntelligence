from __future__ import annotations

import json
import os

from dotenv import load_dotenv

from core.schema import AssessmentOutput
from llm_gateway.providers.groq import GroqProvider
from services.rag.prompts import synthesizer_prompt

load_dotenv()


async def final_generator_agent(
    query: str,
    assessments: list[AssessmentOutput],
) -> str:

    if not query.strip():
        raise ValueError("query must not be empty")

    if not assessments:
        return (
            "Based on the provided context, I do not have enough "
            "information to answer this question."
        )

    assessment_data = [
        {
            "status": assessment.status.value,
            "reasoning": assessment.reasoning,
            "verified_facts": assessment.extracted_facts,
            "missing_information": assessment.missing_information,
        }
        for assessment in assessments
    ]

    user_message = f"""
ORIGINAL USER QUERY:
{query}

VERIFIED ASSESSMENTS:
{json.dumps(
    assessment_data,
    ensure_ascii=False,
    indent=2,
)}
"""

    async with GroqProvider(
        api_key=os.environ["groq_api_key"],
        model="qwen/qwen3.6-27b",
    ) as provider:

        response = await provider.complete(
            model=None,
            user_prompt=user_message,
            system_prompt=synthesizer_prompt,
            max_tokens=700,
            temperature=0.2,
        )

    return response.strip()