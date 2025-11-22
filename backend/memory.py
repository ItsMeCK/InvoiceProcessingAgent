from qdrant_client import QdrantClient
from qdrant_client.http import models
import os
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings

load_dotenv()

# Use local Qdrant for now, or cloud if URL provided
QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333") # Default to localhost
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")

print(f"Connecting to Qdrant at: {QDRANT_URL}")

client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)
embeddings_model = OpenAIEmbeddings(model="text-embedding-3-small")

COLLECTION_NAME = "invoice_layouts"
VECTOR_SIZE = 1536 # text-embedding-3-small size

def init_vector_db():
    try:
        client.get_collection(COLLECTION_NAME)
    except Exception:
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=models.VectorParams(size=VECTOR_SIZE, distance=models.Distance.COSINE),
        )

def get_embedding(text: str) -> list:
    return embeddings_model.embed_query(text)

import uuid

# ...

def store_layout_embedding(vendor_name: str, embedding: list, layout_data: dict):
    client.upsert(
        collection_name=COLLECTION_NAME,
        points=[
            models.PointStruct(
                id=uuid.uuid4().hex,
                vector=embedding,
                payload={
                    "vendor": vendor_name,
                    "layout": layout_data
                }
            )
        ]
    )

def search_similar_layouts(embedding: list, limit: int = 1):
    result = client.query_points(
        collection_name=COLLECTION_NAME,
        query=embedding,
        limit=limit
    )
    return result.points
