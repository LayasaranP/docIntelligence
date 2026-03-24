from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.upload_document import document_router
from api.get_document import get_document_router
from api.verify_user import verify_user_router
from api.register_user import  register_user_router
from api.generate_apikey import generate_api_key_router
from api.delete_user_api_key import delete_api_key_router
from api.get_user_keys import get_keys_router
from api.retrieved_response import retriever_router

app = FastAPI(
    title="Document Intelligence API",
    description="API for document intelligence services",
    version="1.0.0",
)

origins = [
    "*"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"], 
    allow_headers=["*"],  
)

app.include_router(document_router)
app.include_router(get_document_router)
app.include_router(verify_user_router)
app.include_router(register_user_router)
app.include_router(generate_api_key_router)
app.include_router(delete_api_key_router)
app.include_router(get_keys_router)
app.include_router(retriever_router)
 