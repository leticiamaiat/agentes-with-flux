"""
Módulo de Recuperação de Contexto (RAG Retriever) - Voicebot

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

COLLECTION_NAME = "knowledge"

# Limites de contexto - BALANCEADO entre qualidade e velocidade
MAX_CONTEXT_CHARS = 2500   # limite total do contexto (otimizado)
MAX_DOC_CHARS = 900        # limite por documento (otimizado)
TOP_K = 3                  # número máximo de documentos (otimizado)

# =========================
# Inicialização
# =========================
model = SentenceTransformer("all-MiniLM-L6-v2")


# =========================
# Função Multi-Agente
# =========================
def retrieve_context_multi(query: str, vectorstore_path: str, k: int = TOP_K) -> str:
    """
    Recupera contexto do vectorstore específico de um agente.
    
    Args:
        query (str): Pergunta do usuário (transcrição do áudio)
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
        
        # Buscar documentos similares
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


def retrieve_context(query: str, vectorstore_path: str = "vectorstore/default", k: int = TOP_K) -> str:
    """
    Alias para retrieve_context_multi por compatibilidade.
    
    Args:
        query (str): Pergunta do usuário
        vectorstore_path (str): Caminho relativo para o vectorstore
        k (int): Número máximo de documentos
    
    Returns:
        str: Contexto recuperado
    """
    return retrieve_context_multi(query, vectorstore_path, k)
