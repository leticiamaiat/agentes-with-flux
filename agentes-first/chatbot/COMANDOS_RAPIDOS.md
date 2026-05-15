# Comandos Rápidos - IVIBE 

## Conectar na VM

```bash
# Pré-requisito: ter clonado o repositório
# git clone https://github.com/SEU_USUARIO/ivibe-agentes.git
# cd ivibe-agentes/chatbot

ssh -i sua-chave.pem ubuntu@IP
```

**Variáveis precisa ajustar:**
- `sua-chave.pem`: caminho para sua chave SSH privada
- `IP`: endereço IP do servidor 

---

##  Deploy Completo (Primeira Vez)

### 1. Transferir arquivos

```bash
# Da pasta do projeto (após git clone)
cd ivibe-agentes/chatbot
scp -i sua-chave.pem -r * ubuntu@IP:~/chatbot/
```

### 2. Executar deploy (na VM via SSH)

```bash
cd ~/chatbot
chmod +x deploy.sh
./deploy.sh
```

** Tempo estimado:** 15-20 minutos (download do modelo Ollama é o mais demorado)

---

## Atualizar código (depois do primeiro deploy)

### Atualizar apenas a API:

```bash
# Da pasta do projeto
cd ivibe-agentes/chatbot
scp -i sua-chave.pem -r api/ ubuntu@IP:~/chatbot/
```

```bash
# Na VM
sudo supervisorctl restart chatbot-api
```

### Atualizar arquivos estáticos (iframe/widget):

```bash
# Da pasta do projeto
cd ivibe-agentes/chatbot
scp -i sua-chave.pem -r static/ ubuntu@IP:~/chatbot/
```

```bash
# Na VM
sudo supervisorctl restart chatbot-api
```

### Atualizar tudo:

```bash
# Da pasta do projeto
cd ivibe-agentes/chatbot
scp -i sua-chave.pem -r * ubuntu@IP:~/chatbot/
```

```bash
# Na VM
sudo supervisorctl restart all
sudo systemctl restart nginx
```

---

## Monitoramento

### Ver logs em tempo real:

```bash
# API
tail -f /var/log/chatbot-api.out.log

# Erros da API
tail -f /var/log/chatbot-api.err.log

# Ollama
tail -f /var/log/ollama.out.log

# Nginx
tail -f /var/log/nginx/chatbot-access.log
tail -f /var/log/nginx/chatbot-error.log
```

### Ver status dos serviços:

```bash
# Supervisor
sudo supervisorctl status

# Nginx
sudo systemctl status nginx

# Portas em uso
sudo netstat -tulpn | grep -E '8000|80'
```

---

## Controlar serviços

### Reiniciar:

```bash
# Reiniciar API
sudo supervisorctl restart chatbot-api

# Reiniciar Ollama
sudo supervisorctl restart ollama-serve

# Reiniciar tudo
sudo supervisorctl restart all

# Reiniciar Nginx
sudo systemctl restart nginx
```

### Parar:

```bash
sudo supervisorctl stop chatbot-api
sudo supervisorctl stop ollama-serve
```

### Iniciar:

```bash
sudo supervisorctl start chatbot-api
sudo supervisorctl start ollama-serve
```

---

## Testar endpoints

### Na VM:

```bash
# Testar API diretamente
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"Olá!"}'

# Testar API via Nginx
curl -X POST http://localhost/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"Olá!"}'

# Testar arquivos estáticos
curl -I http://localhost/static/chat-iframe.html
curl -I http://localhost/static/chat-widget.js
```

### Do seu computador:

```bash
# Testar API (substitua IP)
curl -X POST http://IP/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"Olá!"}'

# Abrir no navegador
# Windows: start http://IP/static/chat-iframe.html
# Linux/Mac: xdg-open http://IP/static/chat-iframe.html
```

---

## Adicionar documentos ao RAG

### 1. Transferir documentos:

```bash
# Substitua /caminho/local/documento.pdf pelo caminho real do seu arquivo
scp -i sua-chave.pem /caminho/local/documento.pdf ubuntu@IP:~/chatbot/data/raw/
```

### 2. Processar documentos (na VM):

```bash
cd ~/chatbot
source venv/bin/activate
python ingest/ingest.py
```

### 3. Reiniciar API:

```bash
sudo supervisorctl restart chatbot-api
```

---

## Problemas comuns

###  API não responde

```bash
# Ver erros
tail -50 /var/log/chatbot-api.err.log

# Testar manualmente
cd ~/chatbot
source venv/bin/activate
python -m uvicorn api.main:app --host 0.0.0.0 --port 8000
```

###  Ollama não funciona

```bash
# Verificar processo
ps aux | grep ollama

# Reiniciar
sudo supervisorctl restart ollama-serve

# Testar diretamente
ollama run llama3:8b "teste"
```

###  Erro 502 Bad Gateway

```bash
# Verificar se API está rodando
sudo netstat -tulpn | grep 8000

# Ver logs do nginx
sudo tail -50 /var/log/nginx/chatbot-error.log

# Reiniciar tudo
sudo supervisorctl restart all
sudo systemctl restart nginx
```

###  Porta 8000 já em uso

```bash
# Ver quem está usando
sudo lsof -i :8000

# Matar processo
sudo kill -9 <PID>

# Reiniciar serviço
sudo supervisorctl restart chatbot-api
```

---

##  Manutenção

### Liberar espaço em disco:

```bash
# Ver uso de disco
df -h

# Limpar logs antigos
sudo truncate -s 0 /var/log/chatbot-api.out.log
sudo truncate -s 0 /var/log/ollama.out.log

# Limpar cache do apt
sudo apt clean
```

### Atualizar sistema:

```bash
sudo apt update && sudo apt upgrade -y
```

### Backup do vectorstore:

```bash
# Fazer backup
tar -czf ~/vectorstore-backup-$(date +%Y%m%d).tar.gz ~/chatbot/vectorstore/

# Transferir para seu computador
scp -i sua-chave.pem ubuntu@IP:~/vectorstore-backup-*.tar.gz .
```

---

## URLs finais

Substitua `IP` pelo IP ou domínio do servidor:

-  **API:** http://IP/chat
-  **Chat Iframe:** http://IP/static/chat-iframe.html
-  **Chat Widget:** http://IP/static/chat-widget.js
-  **Exemplos:** http://IP/static/examples.html

---

## Checklist rápido

```bash
# Verificar tudo está funcionando
sudo supervisorctl status          #  Ambos devem estar RUNNING
sudo systemctl status nginx        # Deve estar active (running)
curl http://localhost/chat         #  Deve responder (mesmo que erro de método)
sudo ufw status                    #  Portas 80, 443, 22 devem estar permitidas
df -h                              #  Verificar espaço em disco
```

---

## Dicas

1. **Sempre ative o venv antes de rodar Python:**
   ```bash
   source ~/chatbot/venv/bin/activate
   ```

2. **Use `supervisorctl` para gerenciar serviços, não mate processos diretamente**

3. **Primeira requisição sempre demora ~8-12s (carregamento do modelo)**

4. `tail -f` para ver logs em tempo real

5. **Antes de atualizar código, faça backup do vectorstore**
