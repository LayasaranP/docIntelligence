from services.document.parser_service import extract_text_from_pdf

text, doc = extract_text_from_pdf("uploads\\1706.03762v7.pdf")
# print(text)

# from services.rag.chunking_service import chunking

# chunks, image_chunks = chunking(text, doc, filename_base="Layasaran Prabhu")

# # print("Length of Chunks: ", len(chunks))
# # print("Chunks: ", chunks)
# # print("Image Chunks: ", image_chunks)

from services.rag.embedding_service import embed_text, embed_image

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

from services.rag.chunking_service import chunking

chunks, image_chunks = chunking(text, doc, filename_base="Layasaran Prabhu", image_folder_path="uploads/images")
print("Length of Chunks: ", len(chunks))
print("chunks: ", chunks)

# print("Image Chunks: ", image_chunks)