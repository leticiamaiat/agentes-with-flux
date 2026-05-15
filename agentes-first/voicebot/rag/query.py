"""
Script de teste de consulta ao vectorstore - Voicebot

Permite testar a recuperação de contexto do vectorstore.
"""

import chromadb
from sentence_transformers import SentenceTransformer
from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parents[1]

def test_query(agent_vectorstore_path: str = "vectorstore/default"):
    """
    Testa consulta ao vectorstore de um agente.
    
    Args:
        agent_vectorstore_path: Caminho relativo do vectorstore
    """
    try:
        full_path = BASE_DIR / agent_vectorstore_path
        
        print(f"\nConectando ao vectorstore: {full_path}")
        
        client = chromadb.PersistentClient(path=str(full_path))
        collection = client.get_or_create_collection(name="knowledge")
        
        print(f"Coleção encontrada: {collection.name}")
        print(f"Número de documentos: {collection.count()}")
        
        model = SentenceTransformer("all-MiniLM-L6-v2")
        
        print("\n" + "="*60)
        print("TESTE DE CONSULTA AO VECTORSTORE")
        print("="*60)
        
        while True:
            query = input("\n💬 Pergunta (ou 'sair'): ").strip()
            
            if not query or query.lower() in ['sair', 'exit', 'quit']:
                print("\n👋 Encerrando...")
                break
            
            print("\n🔍 Buscando documentos relevantes...")
            
            embedding = model.encode(query).tolist()
            
            results = collection.query(
                query_embeddings=[embedding],
                n_results=3
            )
            
            docs = results.get("documents", [[]])[0]
            
            if not docs:
                print("❌ Nenhum documento encontrado.")
                continue
            
            print(f"\n✅ {len(docs)} documentos encontrados:\n")
            
            for i, doc in enumerate(docs, 1):
                print(f"--- Documento {i} ---")
                print(doc[:500] + "..." if len(doc) > 500 else doc)
                print()
        
    except Exception as e:
        print(f"❌ Erro: {e}")
        sys.exit(1)


if __name__ == "__main__":
    # Verificar se foi passado caminho do vectorstore
    if len(sys.argv) > 1:
        vectorstore_path = sys.argv[1]
    else:
        vectorstore_path = "vectorstore/default"
        print(f"ℹ️  Usando vectorstore padrão. Para usar outro, execute:")
        print(f"   python query.py vectorstore/<agent_name>")
    
    test_query(vectorstore_path)
