from rag.ingestion.text_splitter import split_text
from rag.ingestion.content_extraction.content_from_pdf import start_text_detection
from rag.ingestion.vetcorDB import upsert_to_pinecone


class RAGIngestionPipeline:
    def __init__(self, file_path: str):
        self.file_path = file_path

    def run(self):

        try:
            documents = start_text_detection(self.file_path)
            chunks = split_text(documents)
            upsert_to_pinecone(chunks)
            return {"message": "RAG Ingestion Pipeline completed successfully"}
        
        except Exception as e:
            return {"message": f"Error in RAG Ingestion Pipeline: {e}"}
        