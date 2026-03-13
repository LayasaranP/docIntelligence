from langchain_text_splitters import RecursiveCharacterTextSplitter
from rag.ingestion.embeddings import embeddings
from typing import List
import uuid

def split_text(documents: List) -> List[dict]:
    try:
        docs =[]

        text_splitter = RecursiveCharacterTextSplitter(
            separators=["\n\n", "\n", ". ", "? ", "! ", " ", ""],
            chunk_size=1500, 
            chunk_overlap=250
        )

        for doc in documents:
            chunks = text_splitter.split_text(doc.page_content)

            for chunk in chunks:
                embed_page_content = (embeddings(chunk)).tolist()
                docs.append({
                    "id": str(uuid.uuid4()),
                    "values": embed_page_content,
                    "metadata": {
                        "text": chunk,
                        "page": doc.metadata.get("page", "unknown")
                    }
                })

        return docs

    except Exception as e:
        print(f"Error in split_text: {e}")
        return[]