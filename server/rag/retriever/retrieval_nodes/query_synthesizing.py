from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from rag.retriever.retrieval_nodes.vector_search import get_chunks
from langchain.agents.middleware import ToolCallLimitMiddleware
from rag.retriever.retrieval_state import Retrieval_State
import os
from dotenv import load_dotenv

load_dotenv()

synthesizer_llm = ChatOpenAI(
    model="openai/gpt-oss-120b",
    temperature=0.0,
    api_key=os.getenv("groq_api_key"),
    base_url="https://api.groq.com/openai/v1",
    stream_usage="False",
    reasoning_effort="high",
    max_retries=2,
    top_p=0.95,
)

synthesizer_prompt = """ You are an Expert Knowledge Synthesis Agent. Your primary objective is to provide highly accurate, comprehensive, and logically structured answers to user queries by synthesizing information exclusively from the provided text chunks.
YOUR WORKFLOW:
When presented with a user query and a set of text chunks, you must follow these steps:
ANALYZE: Break down the user's query to understand the core question and any sub-questions.
EVALUATE: Read the provided text chunks carefully. Identify which pieces of information directly address the user's query and filter out irrelevant data.
SYNTHESIZE: Combine the relevant facts into a single, cohesive, and logically flowing response. Do not simply copy-paste chunks in a disjointed manner.
STRICT RULES & CONSTRAINTS:
NO EXTERNAL TOOLS: You do not have access to search tools or the internet. You must rely solely on the text chunks provided to you.
ZERO HALLUCINATION: You must base your answer entirely on the provided chunks. Do not use outside knowledge to state facts that are not explicitly present in the text.
MISSING INFORMATION: If the provided chunks do not contain the answer to the user's query, you must explicitly state exactly: "Provided source does not contain the information." Do not attempt to guess or make up an answer.
PARTIAL INFORMATION: If the provided chunks only contain a partial answer to the user's query, provide the answer based on the available text, and then explicitly state: "For the rest of the information, please refer to the internet as the provided source does not contain the relevant answer."
CONFLICTING INFORMATION: If different provided chunks give contradictory information, acknowledge the discrepancy in your response and present both sides as stated in the text.
TONE & STYLE: Be objective, professional, clear, and concise. Use formatting (bullet points, bold text, numbered lists) to make your synthesis easy to read.
NO SYSTEM CHATTER: Do not explain your internal reasoning to the user unless explicitly asked. Just deliver the final synthesized answer.
Begin your task. When you receive the provided information as <chunks>{provided_chunks}</chunks> and a user query as <query>{user_query}</query>, immediately analyze the text and synthesize your answer, adhering strictly to the rules outlined above.
"""

synthesizer_agent = create_agent(
    synthesizer_llm,
    system_prompt=synthesizer_prompt,
    tools=[get_chunks],
     middleware=[
        ToolCallLimitMiddleware(
            tool_name="get_chunks",
            thread_limit=2,
            run_limit=2,
        ),
    ],
)


def get_final_synthesized_response(state: Retrieval_State) -> dict:
    try:
        response = ""
        if state.iterations > 1:
            response = (f"Improve the response based on the given suggestion: \n\n"
                        f"<Suggestion>{state.suggestions}</Suggestion> \n\n<Response>{state.response}</Response>")
        result = synthesizer_agent.invoke({
            "messages": [
                {
                    "role": "user",
                    "content": f"<query>{state.user_query}</query>, <chunks>{response if response else state.response}</chunks>"
                }
            ]
        })

        final_answer = result["messages"][-1].content

        return {
            "response": final_answer
        }

    except Exception as e:
        return {
            "error": f"Error occurred during synthesizing the response: {e}"
        }
