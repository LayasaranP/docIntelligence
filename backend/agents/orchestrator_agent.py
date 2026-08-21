from core.schema import OrchestratorOutput
from services.rag.prompts import orchestration_prompt
from core.config import QWEN_MODEL, groq_client
import json

def orchestrator_agent(user_query: str) -> OrchestratorOutput:
    """
    Orchestrator Agent running on Qwen to refine and decompose queries.
    """

    response = groq_client.chat.completions.create(
        model=QWEN_MODEL,
        messages=[
            {"role": "system", "content": orchestration_prompt},
            {"role": "user", "content": f"Analyze and process this user query: '{user_query}'"}
        ],
        response_format={"type": "json_object"},
        temperature=0.2
    )

    result_json = json.loads(response.choices[0].message.content)
    return OrchestratorOutput(**result_json)