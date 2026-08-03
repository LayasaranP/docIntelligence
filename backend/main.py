# from services.document.parser_service import extract_text_from_pdf

# text, doc = extract_text_from_pdf("D:\\projects\\doc_intelligence\\backend\\docs\\Layasaran Prabhu.pdf")
# # print(text)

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

from core.config import get_qdrant_client, setup

client = get_qdrant_client()

query_text = "What is the main topic of the document?"

dense_results = client.query_points(
            collection_name="RAG_Search",
            query=embed_text(query_text),
            limit=3,
            with_payload=True,
        )

context_parts = []
chunk_index = 1

for point in dense_results.points:
        payload = point.payload or {}
        # Extract text from metadata payload dictionary
        chunk_text = payload.get("metadata", {}).get("text") or payload.get("text", "")

        if chunk_text:
            context_parts.append(f"{chunk_index}. {chunk_text}")
            chunk_index += 1

if not context_parts:
    print(f"User query - {query_text}\n\nContext - Points retrieved but no text content found in payload.")

context = "\n\n".join(context_parts)
print(f"User query - {query_text}\n\nContext -\n{context}")