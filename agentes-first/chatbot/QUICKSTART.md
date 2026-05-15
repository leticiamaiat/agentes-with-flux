# Guia Rápido - IVIBE Chatbot

##  Início Rápido (5 minutos)

### 1. Preparar Ambiente
```powershell
cd "C:\Users\Letic\OneDrive\Documents\IVIS\IVIBE Agentes\chatbot"
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Adicionar Documentos
- Coloque arquivos PDF/DOCX/TXT em `data/raw/`

### 3. Processar Documentos
```powershell
python -m ingest.ingest
```

### 4. Iniciar Sistema
```powershell
# Terminal 1 (se Ollama não estiver rodando)
$env:OLLAMA_HOST="127.0.0.1:11500"
ollama serve

# Terminal 2
uvicorn api.main:app --reload
```

### 5. Testar
```powershell
curl -X POST "http://localhost:8000/chat" a`
  -H "Content-Type: application/json" `
  -d '{\"message\": \"Olá!\"}'
```

---

##  Checklist de Uso

- [ ] Ollama instalado e rodando
- [ ] Modelo mistral:7b-instruct baixado (`ollama pull mistral:7b-instruct`)
- [ ] Dependências Python instaladas
- [ ] Documentos adicionados em `data/raw/`
- [ ] Ingestão executada (`python -m ingest.ingest`)
- [ ] API rodando (`uvicorn api.main:app --reload`)

---

##  Comandos Úteis

### Gerenciar Ollama
```powershell
ollama list                        # Listar modelos instalados
ollama pull mistral:7b-instruct   # Baixar modelo
ollama rm mistral:7b-instruct     # Remover modelo
ollama serve                       # Iniciar servidor
```

### Gerenciar API
```powershell
# Desenvolvimento (auto-reload)
uvicorn api.main:app --reload

# Produção (acesso externo)
uvicorn api.main:app --host 0.0.0.0 --port 8000

# Ver logs detalhados
uvicorn api.main:app --reload --log-level debug
```

### Testar Busca Vetorial
```powershell
python rag/query.py
```

### Reingerir Documentos
```powershell
python -m ingest.ingest
```

---

##  Acessar Documentação

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

---

##  FAQ

**Q: Como adiciono novos documentos?**  
A: Coloque-os em `data/raw/` e execute `python -m ingest.ingest`

**Q: Preciso reiniciar a API após adicionar documentos?**  
A: Não, apenas execute a ingestão novamente.

**Q: Como acesso de outros computadores?**  
A: Use `--host 0.0.0.0` e acesse via `http://SEU_IP:8000`

**Q: Como mudo a personalidade do bot?**  
A: Edite `prompts/persona.txt` e reinicie a API.

**Q: As respostas estão cortadas!**  
A: Já corrigido! Verifique que `num_predict: 2048` em `api/main.py`

---

##  Problemas Comuns

### Erro: "Connection refused" ao chamar /chat
```powershell
# Certifique-se que Ollama está rodando
ollama serve
```

### Erro: "Collection 'knowledge' not found"
```powershell
# Execute a ingestão
python -m ingest.ingest
```

### Erro: "ModuleNotFoundError"
```powershell
# Ative o ambiente virtual
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

---

**Mais detalhes:** Veja [README.md](README.md)
