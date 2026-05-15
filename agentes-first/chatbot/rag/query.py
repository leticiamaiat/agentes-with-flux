import chromadb
from sentence_transformers import SentenceTransformer
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DB_DIR = BASE_DIR / "vectorstore" / "chroma"
client = chromadb.PersistentClient(
    path=str(DB_DIR)
)
collection = client.get_collection(
    name="knowledge"
)


model = SentenceTransformer("all-MiniLM-L6-v2")

query = input("Pergunta: ")

embedding = model.encode(query).tolist()

results = collection.query(
    query_embeddings=[embedding],
    n_results=3
)

for doc in results["documents"][0]:
    print("\n---\n", doc)

print("Collections existentes:")
print(client.list_collections())