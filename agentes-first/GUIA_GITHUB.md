# Guia: Como Subir para o GitHub

## Passo a Passo Completo

### 1. Inicializar Git (já feito)

```powershell
cd "C:\Users\Letic\OneDrive\Documents\IVIS\IVIBE Agentes"
git init
```

### 2. Configurar Repositório Remoto

```powershell
# Adicionar o repositório remoto
git remote add origin https://github.com/IVI-DS/AI-Agents.git

# Verificar se foi adicionado corretamente
git remote -v
```

### 3. Configurar Git (se ainda não configurou)

```powershell
# Seu nome
git config user.name "Seu Nome"

# Seu email do GitHub
git config user.email "seu-email@exemplo.com"
```

### 4. Adicionar Arquivos

```powershell
# Adicionar todos os arquivos (exceto os ignorados pelo .gitignore)
git add .

# Verificar o que será commitado
git status
```

### 5. Fazer o Primeiro Commit

```powershell
git commit -m "Initial commit: IVIBE AI Agents - Chatbot e Voicebot com RAG"
```

### 6. Criar Branch Main (se necessário)

```powershell
# Renomear branch para main (se estiver em master)
git branch -M main
```

### 7. Fazer Push para o GitHub

```powershell
# Push inicial (primeira vez)
git push -u origin main
```

**Se pedir autenticação:**
- Use seu token de acesso pessoal do GitHub (não a senha)
- Ou configure SSH keys

---

## Comandos Completos em Sequência

Execute estes comandos no PowerShell:

```powershell
# 1. Navegar para a pasta
cd "C:\Users\Letic\OneDrive\Documents\IVIS\IVIBE Agentes"

# 2. Adicionar repositório remoto
git remote add origin https://github.com/IVI-DS/AI-Agents.git

# 3. Adicionar todos os arquivos
git add .

# 4. Verificar arquivos que serão enviados
git status

# 5. Fazer commit
git commit -m "Initial commit: IVIBE AI Agents - Chatbot e Voicebot com RAG"

# 6. Garantir que está na branch main
git branch -M main

# 7. Enviar para GitHub
git push -u origin main
```

---

## Autenticação no GitHub

### Opção 1: Token de Acesso Pessoal (Recomendado)

1. Vá em: https://github.com/settings/tokens
2. Clique em "Generate new token" (classic)
3. Selecione permissões: `repo` (acesso completo a repositórios)
4. Copie o token gerado
5. Quando o Git pedir senha, cole o TOKEN (não sua senha do GitHub)

### Opção 2: GitHub CLI

```powershell
# Instalar GitHub CLI
winget install GitHub.cli

# Fazer login
gh auth login
```

### Opção 3: SSH Key

```powershell
# Gerar chave SSH
ssh-keygen -t ed25519 -C "seu-email@exemplo.com"

# Adicionar ao ssh-agent
ssh-add ~/.ssh/id_ed25519

# Copiar chave pública
cat ~/.ssh/id_ed25519.pub | clip

# Adicionar em: https://github.com/settings/keys
```

Se usar SSH, altere o remote:
```powershell
git remote set-url origin git@github.com:IVI-DS/AI-Agents.git
```

---

## Verificar Antes de Enviar

### Arquivos que SERÃO enviados:

```powershell
# Ver arquivos rastreados
git ls-files
```

**Esperado:**
- .gitignore
- README.md
- CONTRIBUTING.md
- chatbot/README.md
- chatbot/requirements.txt
- chatbot/setup.sh
- chatbot/api/main.py
- (etc... ~25 arquivos essenciais)

### Arquivos que NÃO SERÃO enviados (protegidos):

```powershell
# Ver arquivos ignorados
git status --ignored
```

**Esperado (ignorados):**
- chatbot/ssh-chatbot.pem (chave SSH)
- chatbot/data/raw/* (documentos)
- chatbot/vectorstore/* (gerado localmente)
- chatbot/__pycache__/ (cache)
- chatbot/venv/ (ambiente virtual)

---

## Após o Push

### Verificar no GitHub:

1. Vá em: https://github.com/IVI-DS/AI-Agents
2. Deve aparecer seus arquivos
3. Verifique se o README.md está sendo exibido
4. Confirme que arquivos sensíveis NÃO estão lá

### Clonar em Outra Máquina (Teste):

```bash
git clone https://github.com/IVI-DS/AI-Agents.git
cd AI-Agents
ls -la
```

---

## Atualizações Futuras

Quando modificar arquivos:

```powershell
# Ver o que mudou
git status

# Adicionar mudanças
git add .

# Commit
git commit -m "Descrição das alterações"

# Push
git push origin main
```

---

## Troubleshooting

### Erro: "remote origin already exists"

```powershell
# Remover remote existente
git remote remove origin

# Adicionar novamente
git remote add origin https://github.com/IVI-DS/AI-Agents.git
```

### Erro: "Authentication failed"

Use token pessoal em vez da senha:
1. Gere em: https://github.com/settings/tokens
2. Use o token como senha

### Erro: "Permission denied"

Verifique se você tem permissões no repositório IVI-DS/AI-Agents.
Se não tiver, você precisa:
- Ser adicionado como colaborador
- Ou fazer um fork primeiro

### Arquivo muito grande

```powershell
# Ver tamanho dos arquivos
git ls-files -s | awk '{print $4, $2}' | sort -n

# Remover arquivo grande do commit
git rm --cached arquivo-grande.pdf
```

---

## Próximos Passos

Após subir para o GitHub:

1. Configure GitHub Pages (se quiser)
2. Adicione descrição e tags no repositório
3. Crie releases quando fizer versões estáveis
4. Configure GitHub Actions para CI/CD (opcional)

---

**Última atualização:** 25 de fevereiro de 2026
