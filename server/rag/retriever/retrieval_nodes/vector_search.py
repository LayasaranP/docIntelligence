from rag.retriever.retrieval_state import Retrieval_State
from rag.ingestion.embeddings import embeddings
from pinecone import Pinecone
import os
from dotenv import load_dotenv

load_dotenv()

pc = Pinecone(api_key=os.getenv("pinrcone_api_key"))
index = pc.Index(host=os.getenv("pinecone_host"), name="doc-intelligence-index")

def get_chunks(state: Retrieval_State) -> dict:
    """This function retrieves relevant document chunks from the Pinecone vector database based on the decomposed user query."""
    try:
        stats = index.describe_index_stats()

        for query in state.decomposed_query:
            relevant_chunks = index.query(
            namespace="doc_intelligence",
            vector=embeddings(query).tolist(), 
            top_k=state.retrieve_chunks,
            include_metadata=True,
            include_values=False
        )

        results = ""

        for chunk in relevant_chunks["matches"]:
            results += chunk['metadata']['text']

        return {
            "response": results,
            "total_chunks": stats["total_vector_count"],
            "retrieved_chunks": state.retrieve_chunks
        }

    except Exception as e:
        return {
            "message": f"Error occurred during retrieval of user query: {str(e)}"
        }
