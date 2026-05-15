"""
Script de Ingestão de Documentos para o Voicebot

Processa documentos (PDF, TXT, DOCX) e cria vectorstore ChromaDB
para permitir busca semântica e RAG.
"""

import os
from pathlib import Path
from typing import List
import chromadb
from sentence_transformers import SentenceTransformer
from tqdm import tqdm

# Processadores de documentos
try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None

try:
    from docx import Document
except ImportError:
    Document = None


# =========================
# Configurações
# =========================
BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"
VECTORSTORE_DIR = BASE_DIR / "vectorstore" / "default"
COLLECTION_NAME = "knowledge"

# Modelo de embeddings
MODEL_NAME = "all-MiniLM-L6-v2"

# Chunking
CHUNK_SIZE = 1000  # caracteres por chunk
CHUNK_OVERLAP = 200  # overlap entre chunks


# =========================
# Funções de Processamento
# =========================

def read_txt(file_path: str) -> str:
    """Lê arquivo TXT."""
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        return f.read()


def read_pdf(file_path: str) -> str:
    """Lê arquivo PDF."""
    if not PdfReader:
        raise ImportError("pypdf não instalado. Execute: pip install pypdf")
    
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text()
    return text


def read_docx(file_path: str) -> str:
    """Lê arquivo DOCX."""
    if not Document:
        raise ImportError("python-docx não instalado. Execute: pip install python-docx")
    
    doc = Document(file_path)
    text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
    return text


def read_document(file_path: str) -> str:
    """
    Lê documento baseado na extensão.
    
    Args:
        file_path: Caminho do arquivo
        
    Returns:
        str: Conteúdo do documento
    """
    ext = Path(file_path).suffix.lower()
    
    if ext == '.txt':
        return read_txt(file_path)
    elif ext == '.pdf':
        return read_pdf(file_path)
    elif ext == '.docx':
        return read_docx(file_path)
    else:
        raise ValueError(f"Formato não suportado: {ext}")


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> List[str]:
    """
    Divide texto em chunks com overlap.
    
    Args:
        text: Texto a ser dividido
        chunk_size: Tamanho de cada chunk
        overlap: Overlap entre chunks
        
    Returns:
        List[str]: Lista de chunks
    """
    chunks = []
    start = 0
    
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        
        # Tentar quebrar em ponto final ou parágrafo
        if end < len(text):
            last_period = chunk.rfind('.')
            last_newline = chunk.rfind('\n')
            
            break_point = max(last_period, last_newline)
            if break_point > chunk_size // 2:  # Apenas se não for muito pequeno
                chunk = chunk[:break_point + 1]
                end = start + break_point + 1
        
        chunks.append(chunk.strip())
        start = end - overlap
    
    return [c for c in chunks if c]  # Remover vazios


def process_documents() -> tuple:
    """
    Processa todos os documentos da pasta raw.
    
    Returns:
        tuple: (chunks, metadatas)
    """
    if not RAW_DIR.exists():
        raise FileNotFoundError(f"Pasta não encontrada: {RAW_DIR}")
    
    # Buscar todos os documentos
    files = []
    for ext in ['*.txt', '*.pdf', '*.docx']:
        files.extend(RAW_DIR.glob(ext))
    
    if not files:
        raise ValueError(f"Nenhum documento encontrado em {RAW_DIR}")
    
    print(f"\n📚 Encontrados {len(files)} documentos")
    
    all_chunks = []
    all_metadatas = []
    
    for file_path in tqdm(files, desc="Processando documentos"):
        try:
            # Ler documento
            text = read_document(str(file_path))
            
            # Dividir em chunks
            chunks = chunk_text(text)
            
            # Adicionar metadados
            for i, chunk in enumerate(chunks):
                all_chunks.append(chunk)
                all_metadatas.append({
                    "source": file_path.name,
                    "chunk_id": i,
                    "total_chunks": len(chunks)
                })
            
            print(f"  ✅ {file_path.name}: {len(chunks)} chunks")
            
        except Exception as e:
            print(f"  ❌ Erro ao processar {file_path.name}: {e}")
    
    return all_chunks, all_metadatas


def create_vectorstore(chunks: List[str], metadatas: List[dict]):
    """
    Cria vectorstore ChromaDB com os chunks.
    
    Args:
        chunks: Lista de textos
        metadatas: Lista de metadados
    """
    print(f"\n🔧 Criando vectorstore em {VECTORSTORE_DIR}")
    
    # Criar diretório
    VECTORSTORE_DIR.mkdir(parents=True, exist_ok=True)
    
    # Conectar ao ChromaDB
    client = chromadb.PersistentClient(path=str(VECTORSTORE_DIR))
    
    # Deletar coleção existente se houver
    try:
        client.delete_collection(name=COLLECTION_NAME)
        print("  🗑️  Coleção existente removida")
    except:
        pass
    
    # Criar nova coleção
    collection = client.create_collection(name=COLLECTION_NAME)
    print(f"  ✅ Coleção '{COLLECTION_NAME}' criada")
    
    # Carregar modelo de embeddings
    print(f"\n📥 Carregando modelo de embeddings: {MODEL_NAME}")
    model = SentenceTransformer(MODEL_NAME)
    
    # Gerar embeddings e adicionar ao vectorstore
    print(f"\n🔢 Gerando embeddings para {len(chunks)} chunks...")
    
    batch_size = 100
    for i in tqdm(range(0, len(chunks), batch_size), desc="Adicionando ao vectorstore"):
        batch_chunks = chunks[i:i+batch_size]
        batch_metadatas = metadatas[i:i+batch_size]
        
        # Gerar embeddings
        embeddings = model.encode(batch_chunks).tolist()
        
        # Gerar IDs únicos
        ids = [f"doc_{i+j}" for j in range(len(batch_chunks))]
        
        # Adicionar ao vectorstore
        collection.add(
            embeddings=embeddings,
            documents=batch_chunks,
            metadatas=batch_metadatas,
            ids=ids
        )
    
    print(f"\n✅ Vectorstore criado com sucesso!")
    print(f"   Total de documentos: {collection.count()}")


# =========================
# Main
# =========================

def main():
    """Função principal."""
    print("="*60)
    print("  IVIBE Voicebot - Ingestão de Documentos")
    print("="*60)
    
    try:
        # Processar documentos
        chunks, metadatas = process_documents()
        
        print(f"\n📊 Total de chunks criados: {len(chunks)}")
        
        # Criar vectorstore
        create_vectorstore(chunks, metadatas)
        
        print("\n" + "="*60)
        print("  ✅ Ingestão concluída com sucesso!")
        print("="*60)
        print(f"\nVectorstore salvo em: {VECTORSTORE_DIR}")
        print(f"Pronto para uso com a API do voicebot.")
        
    except Exception as e:
        print(f"\n❌ Erro: {e}")
        import traceback
        traceback.print_exc()
        exit(1)


if __name__ == "__main__":
    main()
