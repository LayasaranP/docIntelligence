# from services.document.parser_service import extract_text_from_pdf

# text, doc = extract_text_from_pdf("uploads\\1706.03762v7.pdf")
# print(text)

# from services.rag.chunking_service import chunking

# chunks, image_chunks = chunking(text, doc, filename_base="Layasaran Prabhu")

# # print("Length of Chunks: ", len(chunks))
# # print("Chunks: ", chunks)
# # print("Image Chunks: ", image_chunks)

# from services.rag.embedding_service import embed_text, embed_image

# embedded_chunks = embed_text(chunks[0]["content"])
# print("Length of Embedded Chunks: ", len(embedded_chunks))
# print("Embedded Chunks: ", embedded_chunks)

# from services.rag.retrieval_service import retrieval_tool
# import asyncio

# results = asyncio.run(retrieval_tool(["What is the main topic of the document?", "Who is the author of the document?"]))
# print(results)

# from core.config import setup

# client, collection_name = setup("RAG_Search")

# query_text = "What is the main topic of the document?"

# dense_results = client.query_points(
#             collection_name=collection_name,
#             query=embed_text(query_text),
#             limit=3,
#             with_payload=True,
#         )

# context_parts = []
# chunk_index = 1

# for point in dense_results.points:
#         payload = point.payload or {}
#         # Extract text from metadata payload dictionary
#         chunk_text = payload.get("metadata", {}).get("text") or payload.get("text", "")

#         if chunk_text:
#             context_parts.append(f"{chunk_index}. {chunk_text}")
#             chunk_index += 1

# if not context_parts:
#     print(f"User query - {query_text}\n\nContext - Points retrieved but no text content found in payload.")

# context = "\n\n".join(context_parts)
# print(f"User query - {query_text}\n\nContext -\n{context}")


# if __name__ == "__main__":
#     raw_query = "Who wrote Attention Is All You Need and what is the main architecture introduced?"
    
#     # Mock Context Chunks (simulating RAG retrieval)
#     sample_context = [
#         "Attention Is All You Need. Authors: Ashish Vaswani, Noam Shazeer, Niki Parmar, Jakob Uszkoreit, Llion Jones, Aidan N. Gomez, Łukasz Kaiser, Illia Polosukhin.",
#         "Abstract: We propose a new simple network architecture, the Transformer, based solely on attention mechanisms, dispensing with recurrence and convolutions entirely."
#     ]

#     print("--- 1. RUNNING ORCHESTRATOR AGENT (Qwen) ---")
#     orchestrator_res = orchestrator_agent(raw_query)
#     print(f"Improved Query: {orchestrator_res.improved_query}")
#     print(f"Execution Mode: {orchestrator_res.execution_mode}")
#     print(f"Sub-Queries: {json.dumps([sq.dict() for sq in orchestrator_res.sub_queries], indent=2)}\n")

#     print("--- 2. RUNNING CORRECTION AGENT (Qwen) ---")
#     assessment_res = correction_agent(orchestrator_res.improved_query, sample_context)
#     print(f"Relevance Verdict: {assessment_res.status}")
#     print(f"Extracted Facts: {assessment_res.extracted_facts}\n")

#     print("--- 3. RUNNING GENERATOR AGENT (Llama 70B) ---")
#     final_answer = final_generator_agent(orchestrator_res.improved_query, assessment_res)
#     print("Final Answer:")
#     print(final_answer)

# from services.rag.chunking_service import chunking

# chunks, image_chunks = chunking(text, doc, filename_base="Layasaran Prabhu", image_folder_path="uploads/images")
# print("Length of Chunks: ", len(chunks))
# print("chunks: ", chunks)

# print("Image Chunks: ", image_chunks)


import asyncio
import os
from dotenv import load_dotenv

load_dotenv()  # Load environment variables from .env file

from llm_gateway.providers.groq import GroqProvider


async def main():
    provider = GroqProvider(
        api_key=os.environ["groq_api_key"],
    )

    response = await provider.complete(
        user_prompt="Explain dependency injection in Python in simple terms.",
        system_prompt="You are a helpful senior Python developer.",
        max_tokens=300,
        temperature=0.6,
    )

    print(response)

    await provider.close()

# async def main():
#     provider = GroqProvider(
#         api_key=os.environ["groq_api_key"],
#     )

#     async for chunk in provider.stream(
#         user_prompt="Explain how Python async/await works.",
#         system_prompt="You are a helpful Python expert.",
#         max_tokens=500,
#         temperature=0.6,
#     ):
#         print(chunk, end="", flush=True)

#     print()

#     await provider.close()


# if __name__ == "__main__":
#     asyncio.run(main())

# import asyncio
# import os
# from llm_gateway.providers.google import GoogleGenAIProvider

# async def main() -> None:
#     async with GoogleGenAIProvider(
#         api_key=os.environ["gemini_embedding_api_key"],
#         model="gemini-2.5-flash",
#         timeout=60.0,
#         max_retries=3,
#     ) as provider:

# #         response = await provider.complete(
# #             system_prompt="You are a helpful assistant.",
# #             user_prompt="hi",
# #             max_tokens=2000,
# #         )

# #         print(response)

#         print("\n--- STREAM ---")

#         async for chunk in provider.stream(
#             system_prompt="You are a helpful assistant.",
#             user_prompt="Explain async generators in Python.",
#             max_tokens=2000,
#         ):
#             print(chunk, end="", flush=True)


# asyncio.run(main())