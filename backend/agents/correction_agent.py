from core.schema import AssessmentOutput
from services.rag.prompts import correctness_prompt
from typing import List
from core.config import QWEN_MODEL, groq_client
import json

def correction_agent(query: str, context_chunks: List[str]) -> AssessmentOutput:
    """
    Correction & Assessment Agent running on Qwen to evaluate context relevance.
    """

    formatted_context = "\n---\n".join([f"Chunk {i+1}: {chunk}" for i, chunk in enumerate(context_chunks)])

    user_message = f"""User Query: {query}

Provided Context Chunks:
{formatted_context}"""

    response = groq_client.chat.completions.create(
        model=QWEN_MODEL,
        messages=[
            {"role": "system", "content": correctness_prompt},
            {"role": "user", "content": user_message}
        ],
        response_format={"type": "json_object"},
        temperature=0.0
    )

    result_json = json.loads(response.choices[0].message.content)
    return AssessmentOutput(**result_json)