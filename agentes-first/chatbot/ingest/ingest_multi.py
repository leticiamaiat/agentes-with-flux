#!/usr/bin/env python3
"""
Script para processar documentos de múltiplos agentes.

Uso:
    python ingest/ingest_multi.py              # Processa todos os agentes
    python ingest/ingest_multi.py tulio        # Processa apenas agente 'tulio'
    python ingest/ingest_multi.py vendas       # Processa apenas agente 'vendas'
"""

import sys
import json
import re
from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer

EMBEDDING_MODEL = "paraphrase-multilingual-MiniLM-L12-v2"
CHUNK_SIZE = 800
CHUNK_OVERLAP = 150
ADD_BATCH_SIZE = 4000

try:
    import pypdf
except ImportError:
    print("⚠️  pypdf não instalado. Instale com: pip install pypdf")
    pypdf = None

try:
    from docx import Document as DocxDocument
except ImportError:
    print("⚠️  python-docx não instalado. Instale com: pip install python-docx")
    DocxDocument = None

# =========================
# Configurações
# =========================
BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_FILE = BASE_DIR / "agents_config.json"

# Carregar configuração dos agentes
with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
    AGENTS_CONFIG = json.load(f)

# Modelo de embeddings
print(f"🔄 Carregando modelo de embeddings ({EMBEDDING_MODEL})...")
embedding_model = SentenceTransformer(EMBEDDING_MODEL)
print("✅ Modelo carregado!")

# =========================
# Funções auxiliares
# =========================
def read_file(file_path: Path) -> str:
    """Lê arquivo PDF, DOCX ou TXT."""
    ext = file_path.suffix.lower()
    
    if ext == '.pdf':
        if pypdf is None:
            print(f"   ❌ Pulando {file_path.name} - pypdf não instalado")
            return ""
        try:
            text = ""
            with open(file_path, 'rb') as f:
                pdf = pypdf.PdfReader(f)
                for page in pdf.pages:
                    extracted = page.extract_text()
                    if extracted:
                        text += extracted + "\n"
            return text
        except Exception as e:
            print(f"   ❌ Erro ao ler PDF {file_path.name}: {e}")
            return ""
    
    elif ext == '.docx':
        if DocxDocument is None:
            print(f"   ❌ Pulando {file_path.name} - python-docx não instalado")
            return ""
        try:
            doc = DocxDocument(file_path)
            return "\n".join([paragraph.text for paragraph in doc.paragraphs])
        except Exception as e:
            print(f"   ❌ Erro ao ler DOCX {file_path.name}: {e}")
            return ""
    
    elif ext == '.txt':
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            print(f"   ❌ Erro ao ler TXT {file_path.name}: {e}")
            return ""
    
    else:
        print(f"   ⚠️  Formato não suportado: {ext}")
        return ""


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list:
    """Divide texto em chunks respeitando parágrafos e frases.

    Estratégia:
    1. Quebra por parágrafo (\\n\\n).
    2. Parágrafos maiores que chunk_size são quebrados por frase.
    3. Mescla unidades pequenas até aproximar de chunk_size.
    4. Mantém overlap (cauda do chunk anterior) entre chunks consecutivos.
    """
    if not text or not text.strip():
        return []

    text = re.sub(r"\r\n?", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    units = []
    for para in text.split("\n\n"):
        para = para.strip()
        if not para:
            continue
        if len(para) <= chunk_size:
            units.append(para)
            continue
        sentences = re.split(r"(?<=[.!?])\s+", para)
        buf = ""
        for sentence in sentences:
            if not buf:
                buf = sentence
            elif len(buf) + 1 + len(sentence) <= chunk_size:
                buf += " " + sentence
            else:
                units.append(buf)
                buf = sentence
        if buf:
            units.append(buf)

    chunks = []
    current = ""
    for unit in units:
        if not current:
            current = unit
        elif len(current) + 2 + len(unit) <= chunk_size:
            current += "\n\n" + unit
        else:
            chunks.append(current)
            if overlap > 0 and len(current) > overlap:
                tail = current[-overlap:]
                space = tail.find(" ")
                if 0 <= space < len(tail) - 1:
                    tail = tail[space + 1:]
                current = tail + "\n\n" + unit
            else:
                current = unit

    if current:
        chunks.append(current)

    return [c.strip() for c in chunks if c.strip()]


def ingest_agent(agent_id: str) -> bool:
    """Processa documentos de um agente específico."""
    
    if agent_id not in AGENTS_CONFIG["agents"]:
        print(f"❌ Agente '{agent_id}' não encontrado no agents_config.json")
        print(f"   Agentes disponíveis: {list(AGENTS_CONFIG['agents'].keys())}")
        return False
    
    agent = AGENTS_CONFIG["agents"][agent_id]
    print(f"\n{'='*70}")
    print(f"🤖 Processando agente: {agent['name']} (ID: {agent_id})")
    print(f"{'='*70}")
    
    # Caminhos
    data_path = BASE_DIR / agent["data_path"]
    vectorstore_path = BASE_DIR / agent["vectorstore_path"]
    
    # Criar diretórios se não existirem
    data_path.mkdir(parents=True, exist_ok=True)
    vectorstore_path.mkdir(parents=True, exist_ok=True)
    
    print(f"📁 Pasta de dados: {data_path}")
    print(f"💾 Pasta vectorstore: {vectorstore_path}")
    
    # Listar arquivos
    files = []
    for ext in ['*.pdf', '*.docx', '*.txt']:
        files.extend(data_path.glob(ext))
    
    if not files:
        print(f"\n⚠️  Nenhum arquivo encontrado em {data_path}")
        print(f"   Adicione arquivos PDF, DOCX ou TXT nesta pasta e execute novamente.")
        return False
    
    print(f"\n📄 Encontrados {len(files)} arquivos:")
    for f in files:
        print(f"   • {f.name}")
    
    # Conectar ao ChromaDB
    print(f"\n🔗 Conectando ao ChromaDB...")
    client = chromadb.PersistentClient(path=str(vectorstore_path))
    
    # Deletar coleção existente para reprocessar
    try:
        client.delete_collection(name="knowledge")
        print("   ✓ Coleção anterior removida")
    except:
        pass
    
    collection = client.get_or_create_collection(name="knowledge")
    print("   ✓ Coleção criada/conectada")
    
    # Processar cada arquivo
    total_chunks = 0
    successful_files = 0
    
    for file_path in files:
        print(f"\n📖 Processando: {file_path.name}")
        
        # Ler arquivo
        text = read_file(file_path)
        if not text or not text.strip():
            print(f"   ⚠️  Arquivo vazio ou não pôde ser lido")
            continue
        
        print(f"   ✓ Lido: {len(text)} caracteres")
        
        # Dividir em chunks
        chunks = chunk_text(text)
        if not chunks:
            print(f"   ⚠️  Nenhum chunk gerado")
            continue
        
        print(f"   ✓ Dividido em {len(chunks)} chunks")
        
        # Gerar embeddings
        print(f"   🔄 Gerando embeddings...")
        embeddings = embedding_model.encode(chunks, show_progress_bar=False).tolist()
        
        # IDs únicos
        ids = [f"{file_path.stem}_chunk_{i}" for i in range(len(chunks))]
        
        # Metadados
        metadatas = [
            {
                "source": file_path.name,
                "chunk": i,
                "agent_id": agent_id
            }
            for i in range(len(chunks))
        ]
        
        # Adicionar ao vectorstore (em batches para respeitar limite do Chroma)
        try:
            for start in range(0, len(chunks), ADD_BATCH_SIZE):
                end = start + ADD_BATCH_SIZE
                collection.add(
                    embeddings=embeddings[start:end],
                    documents=chunks[start:end],
                    ids=ids[start:end],
                    metadatas=metadatas[start:end],
                )
            print(f"   ✓ {len(chunks)} chunks adicionados ao vectorstore")
            total_chunks += len(chunks)
            successful_files += 1
        except Exception as e:
            print(f"   ❌ Erro ao adicionar chunks: {e}")
    
    # Resumo
    print(f"\n{'='*70}")
    print(f"✅ Agente '{agent_id}' processado!")
    print(f"{'='*70}")
    print(f"📊 Arquivos processados: {successful_files}/{len(files)}")
    print(f"📊 Total de chunks: {total_chunks}")
    print(f"💾 Vectorstore: {vectorstore_path}")
    
    return successful_files > 0


def main():
    """Função principal."""
    
    print("╔════════════════════════════════════════════════════════════════════╗")
    print("║         IVIBE - Ingestão Multi-Agente de Documentos               ║")
    print("╚════════════════════════════════════════════════════════════════════╝")
    
    # Verificar se especificou agente
    if len(sys.argv) > 1:
        agent_id = sys.argv[1]
        print(f"\n🎯 Modo: Agente único ({agent_id})")
        success = ingest_agent(agent_id)
        sys.exit(0 if success else 1)
    
    # Processar todos os agentes
    print(f"\n🎯 Modo: Todos os agentes")
    print(f"📋 Total de agentes: {len(AGENTS_CONFIG['agents'])}")
    
    results = {}
    for agent_id in AGENTS_CONFIG["agents"].keys():
        results[agent_id] = ingest_agent(agent_id)
    
    # Resumo final
    success_count = sum(1 for success in results.values() if success)
    total_count = len(results)
    
    print(f"\n{'='*70}")
    print(f"🎉 PROCESSAMENTO CONCLUÍDO!")
    print(f"{'='*70}")
    print(f"✅ Agentes processados com sucesso: {success_count}/{total_count}")
    
    if success_count < total_count:
        print(f"\n⚠️  Agentes com problemas:")
        for agent_id, success in results.items():
            if not success:
                print(f"   • {agent_id}: Verifique se há arquivos na pasta de dados")
    
    print("\n💡 Próximo passo: Reinicie a API")
    print("   sudo supervisorctl restart chatbot-api")
    
    sys.exit(0 if success_count > 0 else 1)


if __name__ == "__main__":
    main()
