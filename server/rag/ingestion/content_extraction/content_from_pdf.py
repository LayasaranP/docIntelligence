from langchain_community.document_loaders import AmazonTextractPDFLoader
import boto3
from typing import List
import os
from dotenv import load_dotenv

load_dotenv()

textract_client = boto3.client(
        'textract',
        aws_access_key_id=os.getenv('AWS_ACCESS_KEY'),
        aws_secret_access_key=os.getenv('AWS_SECRET_KEY'),
        region_name=os.getenv('AWS_REGION')
    )

def start_text_detection(file_path: str) -> List[dict]:
    try:
        loader = AmazonTextractPDFLoader(file_path, client=textract_client)
        documents = loader.load()
        return documents
    except Exception as e:
        raise Exception(f"Error in text detection: {str(e)}")