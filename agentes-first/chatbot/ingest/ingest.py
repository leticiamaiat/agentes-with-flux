"""
Módulo de Ingestão de Documentos

Processa e indexa documentos da pasta data/raw no vectorstore ChromaDB.

Formatos suportados:
- .txt (texto simples)
- .pdf (documentos PDF)
- .docx (documentos Word)

Processo:
1. Lê arquivos da pasta data/raw
2. Divide em chunks de 500 caracteres com overlap de 100
3. Gera embeddings usando all-MiniLM-L6-v2
4. Armazena no ChromaDB

Uso:
    python -m ingest.ingest
"""

from pathlib import Path
from sentence_transformers import SentenceTransformer
import chromadb
from pypdf import PdfReader
from docx import Document
from tqdm import tqdm

BASE_DIR = Path(__file__).resolve().parents[1]
DB_DIR = BASE_DIR / "vectorstore" / "chroma"

model = SentenceTransformer("all-MiniLM-L6-v2")
client = chromadb.PersistentClient(
    path=str(DB_DIR)
)

RAW_DIR = BASE_DIR / "data" / "raw"
collection = client.get_or_create_collection(
    name="knowledge"
)

def read_file(path):
    """
    Lê conteúdo de um arquivo baseado em sua extensão.
    
    Args:
        path (Path): Caminho para o arquivo
        
    Returns:
        str: Conteúdo do arquivo em texto
    """
    if path.suffix == ".txt":
        return path.read_text(encoding="utf-8")

    if path.suffix == ".pdf":
        reader = PdfReader(path)
        return "\n".join(p.extract_text() for p in reader.pages)

    if path.suffix == ".docx":
        doc = Document(path)
        return "\n".join(p.text for p in doc.paragraphs)

    return ""

def chunk_text(text, size=500, overlap=100):
    """
    Divide texto em chunks com overlap para preservar contexto.
    
    Args:
        text (str): Texto a ser dividido
        size (int): Tamanho de cada chunk (padrão: 500)
        overlap (int): Sobreposição entre chunks (padrão: 100)
        
    Returns:
        list[str]: Lista de chunks de texto
    """
    chunks = []
    start = 0
    while start < len(text):
        end = start + size
        chunks.append(text[start:end])
        start = end - overlap
    return chunks

docs = []
ids = []

for file in RAW_DIR.iterdir():
    text = read_file(file)
    chunks = chunk_text(text)
    for i, chunk in enumerate(chunks):
        docs.append(chunk)
        ids.append(f"{file.name}_{i}")

embeddings = model.encode(docs).tolist()

collection.add(
    documents=docs,
    embeddings=embeddings,
    ids=ids
)

print("✅ Ingestão concluída")
print(f"Total de chunks ingeridos: {len(docs)}")
