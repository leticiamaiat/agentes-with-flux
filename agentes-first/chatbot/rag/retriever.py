"""
Módulo de Recuperação de Contexto (RAG Retriever)

Responsabilidades:
- Conectar ao vectorstore ChromaDB
- Realizar busca semântica
- Retornar contexto ENXUTO e RELEVANTE
- Evitar overflow de contexto em modelos 7B

Modelo de embeddings: all-MiniLM-L6-v2
"""

from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer

# =========================
# Configurações
# =========================
BASE_DIR = Path(__file__).resolve().parents[1]
DB_DIR = BASE_DIR / "vectorstore" / "chroma"

COLLECTION_NAME = "knowledge"

# Limites de contexto - Balanceamento pode ser ajustado e revusado
MAX_CONTEXT_CHARS = 1500   # limite total do contexto (reduzido para velocidade)
MAX_DOC_CHARS = 600        # limite por documento (reduzido para velocidade)
TOP_K = 2                  # número máximo de documentos (reduzido de 3)

# =========================
# Inicialização
# =========================
# client = chromadb.PersistentClient(path=str(DB_DIR))
# collection = client.get_collection(COLLECTION_NAME)  # Removido para multi-agent

model = SentenceTransformer("all-MiniLM-L6-v2")

# =========================
# Função principal
# =========================
def retrieve_context(query: str, k: int = TOP_K) -> str:
    """
    Recupera contexto relevante do vectorstore baseado na query,
    aplicando LIMITES para evitar overflow do modelo.

    Args:
        query (str): Pergunta do usuário
        k (int): Número máximo de documentos retornados

    Returns:
        str: Contexto concatenado e truncado
    """
    embedding = model.encode(query).tolist()

    results = collection.query(
        query_embeddings=[embedding],
        n_results=k
    )

    docs = results.get("documents", [[]])[0]

    if not docs:
        return ""

    context_parts = []
    total_chars = 0

    for doc in docs:
        if not doc:
            continue

        # Limita cada documento individualmente
        doc = doc.strip()[:MAX_DOC_CHARS]

        # Verifica se ainda cabe no contexto total
        if total_chars + len(doc) > MAX_CONTEXT_CHARS:
            break

        context_parts.append(doc)
        total_chars += len(doc)

    return "\n\n".join(context_parts)


# =========================
# Função Multi-Agente
# =========================
def retrieve_context_multi(query: str, vectorstore_path: str, k: int = TOP_K) -> str:
    """
    Recupera contexto do vectorstore específico de um agente.
    
    Args:
        query (str): Pergunta do usuário
        vectorstore_path (str): Caminho relativo para o vectorstore do agente
        k (int): Número máximo de documentos retornados
    
    Returns:
        str: Contexto concatenado e truncado
    """
    try:
        # Construir caminho completo do vectorstore
        full_path = BASE_DIR / vectorstore_path
        
        # Conectar ao ChromaDB específico do agente
        agent_client = chromadb.PersistentClient(path=str(full_path))
        agent_collection = agent_client.get_or_create_collection(name=COLLECTION_NAME)
        
        # Gerar embedding da query
        embedding = model.encode(query).tolist()
        
        # Buscar similaridaeds
        results = agent_collection.query(
            query_embeddings=[embedding],
            n_results=k
        )
        
        docs = results.get("documents", [[]])[0]
        
        if not docs:
            return ""
        
        # Aplicar limites de contexto
        context_parts = []
        total_chars = 0
        
        for doc in docs:
            if not doc:
                continue
            
            # Limita cada documento individualmente
            doc = doc.strip()[:MAX_DOC_CHARS]
            
            # Verifica se ainda cabe no contexto total
            if total_chars + len(doc) > MAX_CONTEXT_CHARS:
                break
            
            context_parts.append(doc)
            total_chars += len(doc)
        
        return "\n\n".join(context_parts)
        
    except Exception as e:
        print(f"Erro ao recuperar contexto de {vectorstore_path}: {e}")
        return ""
