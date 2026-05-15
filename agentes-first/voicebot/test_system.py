"""
Script de Teste Rápido - IVIBE Voicebot

Verifica se todos os componentes estão funcionando corretamente.
"""

import sys
import os
from pathlib import Path

# Cores para output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

def print_status(message, status):
    """Imprime status colorido."""
    if status:
        print(f"{Colors.GREEN}✓{Colors.END} {message}")
        return True
    else:
        print(f"{Colors.RED}✗{Colors.END} {message}")
        return False

def check_python_version():
    """Verifica versão do Python."""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        return print_status(f"Python {version.major}.{version.minor}.{version.micro}", True)
    else:
        return print_status(f"Python {version.major}.{version.minor} (requer 3.8+)", False)

def check_dependencies():
    """Verifica se dependências estão instaladas."""
    deps = [
        ('fastapi', 'FastAPI'),
        ('uvicorn', 'Uvicorn'),
        ('chromadb', 'ChromaDB'),
        ('sentence_transformers', 'SentenceTransformers'),
        ('openai', 'OpenAI SDK'),
        ('requests', 'Requests')
    ]
    
    all_ok = True
    for module, name in deps:
        try:
            __import__(module)
            print_status(f"{name} instalado", True)
        except ImportError:
            print_status(f"{name} não encontrado", False)
            all_ok = False
    
    return all_ok

def check_openai_key():
    """Verifica se API key do OpenAI está configurada."""
    key = os.getenv('OPENAI_API_KEY')
    if key and key.startswith('sk-'):
        return print_status("OPENAI_API_KEY configurada", True)
    else:
        return print_status("OPENAI_API_KEY não configurada", False)

def check_ollama():
    """Verifica se Ollama está rodando."""
    try:
        import requests
        response = requests.get('http://localhost:11434', timeout=2)
        if response.status_code == 200:
            return print_status("Ollama rodando", True)
        else:
            return print_status("Ollama não responde", False)
    except:
        return print_status("Ollama não acessível", False)

def check_file_structure():
    """Verifica estrutura de arquivos."""
    base_dir = Path(__file__).resolve().parent
    
    required_files = [
        'api/main.py',
        'rag/retriever.py',
        'prompts/persona.txt',
        'agents_config.json',
        'requirements.txt',
        'static/voice-chat.html'
    ]
    
    all_ok = True
    for file in required_files:
        path = base_dir / file
        if path.exists():
            print_status(f"{file}", True)
        else:
            print_status(f"{file} não encontrado", False)
            all_ok = False
    
    return all_ok

def check_vectorstore():
    """Verifica se há vectorstores criados."""
    base_dir = Path(__file__).resolve().parent
    vectorstore_dir = base_dir / 'vectorstore'
    
    if not vectorstore_dir.exists():
        return print_status("Nenhum vectorstore encontrado", False)
    
    # Listar vectorstores
    vectorstores = [d.name for d in vectorstore_dir.iterdir() if d.is_dir() and not d.name.startswith('.')]
    
    if vectorstores:
        print_status(f"Vectorstores encontrados: {', '.join(vectorstores)}", True)
        return True
    else:
        print_status("Nenhum vectorstore criado ainda", False)
        return False

def main():
    """Executa todos os checks."""
    print("\n" + "="*60)
    print(f"{Colors.BLUE}IVIBE Voicebot - Verificação de Sistema{Colors.END}")
    print("="*60 + "\n")
    
    results = {}
    
    print(f"{Colors.YELLOW}1. Python e Dependências{Colors.END}")
    results['python'] = check_python_version()
    print()
    
    print(f"{Colors.YELLOW}2. Pacotes Python{Colors.END}")
    results['deps'] = check_dependencies()
    print()
    
    print(f"{Colors.YELLOW}3. Configurações{Colors.END}")
    results['openai'] = check_openai_key()
    print()
    
    print(f"{Colors.YELLOW}4. Serviços Externos{Colors.END}")
    results['ollama'] = check_ollama()
    print()
    
    print(f"{Colors.YELLOW}5. Estrutura de Arquivos{Colors.END}")
    results['files'] = check_file_structure()
    print()
    
    print(f"{Colors.YELLOW}6. Dados{Colors.END}")
    results['vectorstore'] = check_vectorstore()
    print()
    
    # Resumo
    print("="*60)
    total = len(results)
    passed = sum(1 for v in results.values() if v)
    
    if passed == total:
        print(f"{Colors.GREEN}✓ Todos os checks passaram ({passed}/{total}){Colors.END}")
        print(f"\n{Colors.GREEN}Sistema pronto para uso!{Colors.END}")
        print(f"\nPróximos passos:")
        print(f"  1. Adicionar documentos em data/raw/")
        print(f"  2. Processar: python ingest/ingest.py")
        print(f"  3. Iniciar: uvicorn api.main:app --port 8001 --reload")
        print(f"  4. Acessar: http://localhost:8001/static/voice-chat.html")
        return 0
    else:
        print(f"{Colors.YELLOW}⚠ Alguns checks falharam ({passed}/{total}){Colors.END}")
        print(f"\n{Colors.YELLOW}Ações necessárias:{Colors.END}")
        
        if not results['deps']:
            print(f"  • Instalar dependências: pip install -r requirements.txt")
        
        if not results['openai']:
            print(f"  • Configurar API Key: $env:OPENAI_API_KEY='sk-...'")
        
        if not results['ollama']:
            print(f"  • Iniciar Ollama: ollama serve")
            print(f"  • Baixar modelo: ollama pull llama3:8b")
        
        if not results['vectorstore']:
            print(f"  • Processar documentos: python ingest/ingest.py")
        
        return 1

if __name__ == "__main__":
    exit(main())
