from core.schema import AssessmentOutput
from services.rag.prompts import synthesizer_prompt
from core.config import llama_model, groq_client
import json


def final_generator_agent(
    query: str, 
    assessment: AssessmentOutput
) -> str:
    """
    Final Generation Agent running on Llama-3.3-70B to synthesize answers.
    """

    user_message = f"""User Query: {query}
Assessment Status: {assessment.status}
Verified Context Facts:
{json.dumps(assessment.extracted_facts, indent=2)}

Missing Information Identified:
{json.dumps(assessment.missing_information, indent=2)}"""

    response = groq_client.chat.completions.create(
        model=llama_model,
        messages=[
            {"role": "system", "content": synthesizer_prompt},
            {"role": "user", "content": user_message}
        ],
        temperature=0.2
    )

    return response.choices[0].message.content