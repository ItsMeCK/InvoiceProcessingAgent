from qdrant_client import QdrantClient
import os
from dotenv import load_dotenv

load_dotenv()

QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")

client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)

print(f"Client type: {type(client)}")
print(f"Attributes: {dir(client)}")

try:
    print(f"Has search: {hasattr(client, 'search')}")
except Exception as e:
    print(e)
