# IVIBE Chatbot - Sistema RAG com Ollama

Sistema de chatbot inteligente que utiliza RAG (Retrieval-Augmented Generation) para fornecer respostas contextualizadas baseadas em documentos internos.

---

##  Início Rápido

**Quer testar localmente?** → [QUICKSTART.md](QUICKSTART.md)  
**Fazer deploy em servidor?** → [DEPLOY_PASSO_A_PASSO.md](DEPLOY_PASSO_A_PASSO.md)  
**Configurar servidor do zero?** → [GUIA_INSTALACAO_NO.md](GUIA_INSTALACAO_NO.md)  
**Comandos úteis** → [COMANDOS_RAPIDOS.md](COMANDOS_RAPIDOS.md)

---

## Índice

- [Visão Geral](#visão-geral)
- [Arquitetura](#arquitetura)
- [Instalação Local](#instalação-local)
- [Configuração](#configuração)
- [Como Usar](#como-usar)
- [API Endpoints](#api-endpoints)
- [Adicionar Novos Documentos](#adicionar-novos-documentos)
- [Deploy em Produção](#deploy-em-produção)
  - [Deploy Manual](#deploy-manual)
  - [Deploy com Systemd](#deploy-com-systemd)
  - [Deploy com Docker](#deploy-com-docker)
  - [HTTPS com Nginx](#https-com-nginx)
- [Monitoramento](#monitoramento)
- [Troubleshooting](#troubleshooting)

---

##  Visão Geral

Este projeto implementa um chatbot conversacional que:
-  Responde perguntas baseadas em documentos específicos
-  Utiliza busca semântica para encontrar contexto relevante
-  Gera respostas naturais usando Ollama (llama3:8b)
-  Processa PDFs, DOCX e TXT automaticamente

**Persona**: Assistente virtual que responde de forma natural e direta.

---

## Arquitetura

```
            
   Cliente     FastAPI       RAG         
   (HTTP)            /chat               Retriever   
            
                                                  
                                                  
                                          
                                            ChromaDB    
                                            Vectorstore 
                                          
                            
                     
                        Ollama     
                        Mistral 7B 
                     
```

### Componentes

| Componente | Descrição |
|------------|-----------|
| **FastAPI** | API REST para comunicação com o chatbot |
| **ChromaDB** | Banco de dados vetorial para busca semântica |
| **Sentence-Transformers** | Geração de embeddings (all-MiniLM-L6-v2) |
| **Ollama** | Motor de LLM local (Mistral 7B Instruct) |
| **PyPDF/python-docx** | Processamento de documentos |

---

##  Instalação Local

### Pré-requisitos

1. **Python 3.9+**
2. **Ollama instalado** ([ollama.ai](https://ollama.ai))

### Passo a Passo

```powershell
# 1. Clone o repositório (se aplicável)
cd "C:\Users\Letic\OneDrive\Documents\IVIS\IVIBE Agentes\chatbot"

# 2. Crie um ambiente virtual
python -m venv venv
.\venv\Scripts\Activate.ps1

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Baixe o modelo Mistral no Ollama
ollama pull mistral:7b-instruct

# 5. Verifique se o Ollama está rodando
ollama serve
```

---

##  Configuração

### 1. Estrutura de Pastas

```
chatbot/
 api/
    main.py              # API FastAPI
 data/
    raw/                 # ← Coloque seus documentos aqui
    processed/
 ingest/
    ingest.py            # Script de ingestão
 prompts/
    persona.txt          # Personalidade do bot
 rag/
    query.py             # Script de teste
    retriever.py         # Recuperação de contexto
 vectorstore/
    chroma/              # Banco de dados vetorial
 requirements.txt
```

### 2. Personalizar a Persona

Edite `prompts/persona.txt` para alterar o comportamento do bot:

```text
Você é Túlio, uma pessoa real.

Características:
- Fala de forma natural, humana e informal
- Não se apresenta como IA
- Responde de forma direta, sem textos longos
```

### 3. Configurar Parâmetros (Opcional)

Em `api/main.py`, você pode ajustar:

```python
OLLAMA_URL = "http://localhost:11434/api/chat"  # URL do Ollama
MODEL = "mistral:7b-instruct"                   # Modelo LLM

"options": {
    "num_predict": 2048,   # Máx. tokens na resposta
    "temperature": 0.7,     # Criatividade (0.0-1.0)
    "top_p": 0.9           # Nucleus sampling
}
```

---

##  Como Usar

### 1. Ingerir Documentos

**Adicione seus arquivos em `data/raw/`** (PDFs, DOCX, TXT)

```powershell
# Execute o script de ingestão
python -m ingest.ingest
```

**Saída esperada:**
```
 Ingestão concluída
Total de chunks ingeridos: 156
```

### 2. Iniciar a API

```powershell
# Inicie o servidor FastAPI
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

**A API estará disponível em:** `http://localhost:8000`

### 3. Testar a API

#### Via cURL:
```bash
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d "{\"message\": \"O que é IOF?\"}"
```

#### Via Python:
```python
import requests

response = requests.post(
    "http://localhost:8000/chat",
    json={"message": "O que é IOF sobre câmbio?"}
)

print(response.json()["reply"])
```

#### Via Postman:
- **Method**: POST
- **URL**: `http://localhost:8000/chat`
- **Body** (raw JSON):
```json
{
  "message": "Explique IOF sobre operações de câmbio"
}
```

---

##  API Endpoints

### **POST /chat**

Envia uma mensagem para o chatbot e recebe resposta contextualizada.

#### Request

```http
POST /chat HTTP/1.1
Host: localhost:8000
Content-Type: application/json

{
  "message": "string"
}
```

#### Response (200 OK)

```json
{
  "reply": "string"
}
```

#### Exemplo Completo

**Request:**
```json
{
  "message": "Qual a alíquota do IOF em operações de câmbio?"
}
```

**Response:**
```json
{
  "reply": "O IOF sobre operações de câmbio possui alíquota de 1,1% para pessoa física e 0,38% para pessoa jurídica em operações de exportação e importação..."
}
```

#### Códigos de Status

| Código | Descrição |
|--------|-----------|
| `200` | Sucesso |
| `422` | Dados inválidos (JSON malformado) |
| `500` | Erro no servidor (Ollama indisponível, etc.) |

### **GET /docs**

Documentação interativa da API (Swagger UI)

```
http://localhost:8000/docs
```

### **GET /redoc**

Documentação alternativa (ReDoc)

```
http://localhost:8000/redoc
```

---

##  Adicionar Novos Documentos

###  SIM! Basta colocar na pasta `data/raw/`

**Processo:**

1. **Adicione seus arquivos** em `chatbot/data/raw/`:
   -  Arquivos `.txt`
   -  Arquivos `.pdf`
   -  Arquivos `.docx`

2. **Execute a ingestão novamente:**
   ```powershell
   python -m ingest.ingest
   ```

3. **Pronto!** O sistema já pode responder sobre os novos documentos.

###  Observações

- **Não precisa reiniciar a API** após ingestão
- O sistema divide automaticamente em chunks de 500 caracteres
- Documentos muito grandes são processados em partes
- **Encoding UTF-8** é usado para todos os arquivos

---
## Multi-Agente: Criar e Treinar Novos Agentes

### Como Criar um Novo Agente

1. **Edite o arquivo `agents_config.json`:**

```json
{
  "novo_agente": {
    "name": "Nome do Agente",
    "description": "Descrição do que o agente faz",
    "vectorstore_path": "./vectorstore/novo_agente",
    "data_path": "./data/novo_agente/raw",
    "persona_path": "./prompts/novo_agente.txt"
  }
}
```

2. **Crie a estrutura de pastas:**

```bash
mkdir -p data/novo_agente/raw
mkdir -p prompts
```

3. **Crie o arquivo de persona (`prompts/novo_agente.txt`):**

```txt
Você é um assistente especializado em [área de conhecimento].
Suas responsabilidades incluem:
- [Responsabilidade 1]
- [Responsabilidade 2]

Sempre responda de forma [tom desejado: profissional/amigável/técnica].
```

4. **Adicione documentos específicos do agente:**

```bash
# Copie os documentos para a pasta do agente
cp seus-documentos/*.pdf data/novo_agente/raw/
```

5. **Processe os documentos do agente:**

```bash
# Processar apenas este agente
python ingest/ingest_multi.py --agent novo_agente

# Ou processar todos os agentes
python ingest/ingest_multi.py
```

### Treinar/Atualizar um Agente Existente

**Processo:**

1. **Adicione novos documentos na pasta do agente:**

```bash
# Na sua máquina local
cp novos-documentos/*.pdf chatbot/data/wilson_borges/raw/

# Ou na VM via SCP
scp documento.pdf usuario@SEU_IP:~/chatbot/data/wilson_borges/raw/
```

2. **Conecte na VM (se estiver em produção):**

```bash
ssh -i sua-chave.pem usuario@SEU_IP
cd ~/chatbot
source venv/bin/activate
```

3. **Reprocesse os documentos:**

```bash
# Processar apenas um agente específico
python ingest/ingest_multi.py --agent wilson_borges

# Ou reprocessar todos
python ingest/ingest_multi.py
```

4. **Reinicie a API (se necessário):**

```bash
# Se usar systemd
sudo systemctl restart chatbot

# Se rodar manualmente
# Ctrl+C no terminal e depois:
uvicorn api.main:app --host 0.0.0.0 --port 8000
```

### Verificar Agentes Configurados

```bash
# Ver lista de agentes
cat agents_config.json

# Ver documentos de um agente
ls -la data/wilson_borges/raw/

# Ver vectorstore de um agente
ls -la vectorstore/wilson_borges/
```

### Importante sobre Documentos na VM

**Os documentos NÃO sobem para o GitHub!**

- Protegidos no `.gitignore`: `data/raw/*`, `data/*/raw/*`
- Você deve adicionar manualmente na VM
- Cada agente tem sua própria pasta de dados
- Vectorstore é gerado localmente após processar

---
##  Deploy em VM (Acesso Externo)

### Opção 1: Deploy Simples (Ubuntu/Debian VM)

#### 1. Preparar a VM

```bash
# Atualizar sistema
sudo apt update && sudo apt upgrade -y

# Instalar Python 3.9+
sudo apt install python3 python3-pip python3-venv -y

# Instalar Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# Baixar modelo
ollama pull mistral:7b-instruct
```

#### 2. Transferir Projeto

```powershell
# No seu PC (Windows)
scp -r "C:\Users\Letic\OneDrive\Documents\IVIS\IVIBE Agentes\chatbot" usuario@IP_DA_VM:/home/usuario/
```

#### 3. Configurar Ambiente

```bash
# Na VM
cd /home/usuario/chatbot

# Criar ambiente virtual
python3 -m venv venv
source venv/bin/activate

# Instalar dependências
pip install -r requirements.txt

# Ingerir documentos
python -m ingest.ingest
```

#### 4. Iniciar Serviços

```bash
# Terminal 1: Ollama
ollama serve

# Terminal 2: API (acesso externo)
uvicorn api.main:app --host 0.0.0.0 --port 8000
```

#### 5. Configurar Firewall

```bash
# Abrir porta 8000
sudo ufw allow 8000/tcp
sudo ufw enable
```

**Acesso:** `http://IP_DA_VM:8000/chat`

---

### Opção 2: Deploy com Systemd (Produção)

#### 1. Criar serviço para Ollama

```bash
sudo nano /etc/systemd/system/ollama.service
```

```ini
[Unit]
Description=Ollama Service
After=network.target

[Service]
Type=simple
User=usuario
ExecStart=/usr/local/bin/ollama serve
Restart=always

[Install]
WantedBy=multi-user.target
```

#### 2. Criar serviço para FastAPI

```bash
sudo nano /etc/systemd/system/chatbot.service
```

```ini
[Unit]
Description=IVIBE Chatbot API
After=network.target ollama.service
Requires=ollama.service

[Service]
Type=simple
User=usuario
WorkingDirectory=/home/usuario/chatbot
Environment="PATH=/home/usuario/chatbot/venv/bin"
ExecStart=/home/usuario/chatbot/venv/bin/uvicorn api.main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

#### 3. Habilitar serviços

```bash
sudo systemctl daemon-reload
sudo systemctl enable ollama chatbot
sudo systemctl start ollama chatbot

# Verificar status
sudo systemctl status chatbot
```

---

### Opção 3: Deploy com Docker (Recomendado)

#### 1. Criar Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Instalar dependências
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar projeto
COPY . .

# Expor porta
EXPOSE 8000

# Comando de inicialização
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

#### 2. Criar docker-compose.yml

```yaml
version: '3.8'

services:
  ollama:
    image: ollama/ollama:latest
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama

  chatbot:
    build: .
    ports:
      - "8000:8000"
    depends_on:
      - ollama
    environment:
      - OLLAMA_URL=http://ollama:11434/api/chat
    volumes:
      - ./vectorstore:/app/vectorstore

volumes:
  ollama_data:
```

#### 3. Deploy

```bash
# Build e iniciar
docker-compose up -d

# Baixar modelo (apenas primeira vez)
docker exec -it <container_ollama> ollama pull mistral:7b-instruct

# Ver logs
docker-compose logs -f
```

---

### Opção 4: Acesso via Ngrok (Temporário)

Para testes rápidos sem configurar VM:

```powershell
# 1. Baixar ngrok: https://ngrok.com/download

# 2. Iniciar API localmente
uvicorn api.main:app --reload

# 3. Criar túnel
ngrok http 8000
```

**Você receberá uma URL pública:** `https://xxxxx.ngrok.io`

---

##  Segurança para Produção

### Recomendações

1. **Usar HTTPS** (Nginx + Let's Encrypt)
2. **Autenticação** (OAuth2, JWT)
3. **Rate Limiting** (para evitar abuso)
4. **Validação de entrada** (já implementada via Pydantic)

### Exemplo: Nginx como Reverse Proxy

```nginx
server {
    listen 80;
    server_name seu-dominio.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

##  Troubleshooting

### Problema: Respostas cortadas

**Solução:** Já corrigido! O parâmetro `num_predict` foi aumentado para 2048 tokens.

### Problema: Ollama não conecta

```powershell
# Verificar se está rodando
ollama list

# Reiniciar serviço
ollama serve
```

### Problema: Erro "Collection not found"

```powershell
# Reingerir documentos
python -m ingest.ingest
```

### Problema: Encoding UTF-8

Verifique que `persona.txt` está em UTF-8:
```python
# No código, já usa: encoding="utf-8"
```

### Problema: API não aceita conexões externas

```powershell
# Use --host 0.0.0.0 (não 127.0.0.1)
uvicorn api.main:app --host 0.0.0.0 --port 8000
```

---

##  Deploy em Produção

Para deploy em servidor/VM, consulte os guias detalhados:

- **[DEPLOY_PASSO_A_PASSO.md](DEPLOY_PASSO_A_PASSO.md)** - Guia completo passo a passo
- **[GUIA_INSTALACAO_NO.md](GUIA_INSTALACAO_NO.md)** - Setup de servidor do zero
- **[COMANDOS_RAPIDOS.md](COMANDOS_RAPIDOS.md)** - Referência rápida de comandos

### Deploy Manual

```bash
# 1. Clone o repositório no servidor
git clone https://github.com/SEU_USUARIO/ivibe-agentes.git
cd ivibe-agentes/chatbot

# 2. Execute o script de setup
chmod +x setup.sh
./setup.sh

# 3. Adicione documentos e processe
cp seus-documentos/*.pdf data/raw/
python ingest/ingest.py

# 4. Inicie o servidor
python -m uvicorn api.main:app --host 0.0.0.0 --port 8000
```

### Deploy com Systemd (Recomendado)

Configure o chatbot como serviço para rodar 24/7:

```bash
# Criar serviço
sudo nano /etc/systemd/system/chatbot.service
```

```ini
[Unit]
Description=IVIBE Chatbot API
After=network.target ollama.service

[Service]
Type=simple
User=usuario
WorkingDirectory=/home/usuario/chatbot
Environment="PATH=/home/usuario/chatbot/venv/bin"
ExecStart=/home/usuario/chatbot/venv/bin/uvicorn api.main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
# Ativar e iniciar
sudo systemctl enable chatbot
sudo systemctl start chatbot
sudo systemctl status chatbot
```

### Deploy com Docker

```yaml
# docker-compose.yml
version: '3.8'
services:
  ollama:
    image: ollama/ollama:latest
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama

  chatbot:
    build: .
    ports:
      - "8000:8000"
    depends_on:
      - ollama
    volumes:
      - ./vectorstore:/app/vectorstore
      - ./data:/app/data

volumes:
  ollama_data:
```

```bash
# Build e deploy
docker-compose up -d

# Baixar modelo
docker exec ollama ollama pull mistral:7b-instruct
```

### HTTPS com Nginx

```nginx
# /etc/nginx/sites-available/chatbot
server {
    listen 80;
    server_name seu-dominio.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_read_timeout 180s;
    }
}
```

```bash
# Ativar site
sudo ln -s /etc/nginx/sites-available/chatbot /etc/nginx/sites-enabled/
sudo systemctl reload nginx

# SSL com Let's Encrypt
sudo certbot --nginx -d seu-dominio.com
```

---

##  Monitoramento

### Logs do Sistema

```bash
# Logs da API (se usar systemd)
sudo journalctl -u chatbot -f

# Logs do Nginx
sudo tail -f /var/log/nginx/access.log
```

### Script de Monitoramento

```bash
#!/bin/bash
echo "=== Status ==="
systemctl status chatbot | grep "Active:"

echo "=== Teste da API ==="
curl -s http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"teste"}' | grep -q "reply" && echo " OK" || echo " ERRO"
```

### Recursos do Servidor

```bash
# CPU e RAM
htop

# Disco
df -h

# Processos
ps aux | grep -E "ollama|uvicorn"
```

---

##  Licença

Projeto interno - IVIBE Agentes

---

##  Contribuindo

Para adicionar melhorias:

1. Crie uma branch: `git checkout -b feature/nova-funcionalidade`
2. Commit: `git commit -m 'Adiciona nova funcionalidade'`
3. Push: `git push origin feature/nova-funcionalidade`
4. Abra um Pull Request

---

##  Suporte

Para dúvidas ou problemas, consulte a documentação interativa:
```
http://localhost:8000/docs
```

---

**Desenvolvido com  pela equipe IVIBE**
