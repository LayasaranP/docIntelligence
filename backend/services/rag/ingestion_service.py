def ingestion_pipeline(file_path: str):
  chunks, image_chunks = chunking(file_path)
  client, collection_name = setup("RAG_Search")
  return store_chunks(client, collection_name, chunks)