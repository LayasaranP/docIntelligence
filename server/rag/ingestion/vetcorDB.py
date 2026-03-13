from pinecone import Pinecone
from pinecone import ServerlessSpec
from typing import List
import os 
from dotenv import load_dotenv

load_dotenv()

pc = Pinecone(api_key=os.getenv("pinecone_api_key"))

index_name = "doc-intelligence-index"

index = pc.Index(host=os.getenv("pinecone_host"), index_name=index_name)

if not pc.has_index(index_name):
    pc.create_index(
        name=index_name,
        vector_type="dense",
        dimension=768,
        metric="cosine",
        spec=ServerlessSpec(
            cloud="aws",
            region="us-east-1"
        ),
        deletion_protection="disabled",
        tags={
            "environment": "development"
        }
    )


def upsert_to_pinecone(vectors: List[dict]):
    try:
        index.upsert(
            namespace="doc_intelligence",
            vectors=vectors
        )
        return {"message": "Vectors upserted successfully"}
    except Exception as e:
        return {"message": f"Error upserting vectors: {e}"}
    