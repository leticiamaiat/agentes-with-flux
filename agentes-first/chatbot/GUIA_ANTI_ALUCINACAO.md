# GUIA ANTI-ALUCINAÇÃO - REDUZIR RESPOSTAS INVENTADAS

## PROBLEMA: O agente está inventando informações

Se o Wilson Borges ou Túlio estiverem "alucinando" (inventando informações que não estão nos documentos), siga estes passos:

---

## 1. AJUSTAR TEMPERATURA (Mais Efetivo)

### Na VM:
```bash
nano ~/chatbot/agents_config.json
```

### Alterar de:
```json
"temperature": 0.1
```

### Para (mais restritivo):
```json
"temperature": 0.01
```

**Escala de temperatura:**
- `0.01-0.05`: Extremamente determinístico (recomendado para fatos)
- `0.1-0.3`: Pouca criatividade (bom para assistentes)
- `0.7-0.9`: Muito criativo (ruim para fatos, pode alucinar)

### Aplicar mudanças:
```bash
sudo systemctl restart ivibe-chatbot
```

---

## 2. MELHORAR PERSONA

### Editar:
```bash
nano ~/chatbot/prompts/wilson_borges.txt
```

### Adicionar regras mais rígidas:
```
### CRITICAL RULES - NEVER BREAK:
1. ONLY answer questions using EXACT information from Context
2. If Context is empty or doesn't contain the answer, say: "Não tenho essa informação"
3. NEVER guess, assume, or invent information
4. Quote the Context directly when possible
5. If uncertain, say you don't know

### WHEN YOU DON'T KNOW - USE THESE EXACT PHRASES:
- Portuguese: "Desculpe, não tenho essa informação nos meus registros."
- English: "Sorry, I don't have that information in my records."
```

---

## 3. MELHORAR DADOS DE TREINAMENTO

### Adicionar mais documentos FACTUAIS:
```bash
# Na pasta de dados
cd ~/chatbot/data/wilson_borges/raw/

# Adicionar arquivos .txt com informações PRECISAS
# Exemplo: biografia.txt, carreira.txt, metodologia.txt
```

### Formatar documentos corretamente:
```
FORMATO IDEAL:

Pergunta: Quem é Wilson Borges?
Resposta: Wilson Borges é ex-jogador de futebol profissional e CEO...

Pergunta: O que é IVIBE?
Resposta: IVIBE é uma metodologia criada por Wilson Borges para...
```

### Reprocessar após adicionar:
```bash
cd ~/chatbot
/usr/bin/python3 ingest/ingest_multi.py wilson_borges
```

---

## 4. AJUSTAR PARÂMETROS DA API

### Editar:
```bash
nano ~/chatbot/api/main.py
```

### Localizar seção de options e ajustar:
```python
"options": {
    "num_ctx": 4096,
    "num_predict": 256,        # REDUZIR (era 512) - respostas mais curtas
    "temperature": 0.01,       # REDUZIR (era 0.05) - mais determinístico
    "top_p": 0.7,              # REDUZIR (era 0.8) - menos variação
    "top_k": 5,                # REDUZIR (era 10) - vocabulário limitado
    "repeat_penalty": 1.5,     # AUMENTAR - evita repetição
    "stop": ["User:", "###", "---", "Question:", "Answer:"]
}
```

### Reiniciar:
```bash
sudo systemctl restart ivibe-chatbot
```

---

## 5. TESTAR MUDANÇAS

### Teste 1: Pergunta com resposta nos docs
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Quem é Wilson Borges?", "agent_id": "wilson_borges"}'
```

**Esperado**: Resposta factual baseada nos documentos

### Teste 2: Pergunta SEM resposta nos docs
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Qual é o seu filme favorito?", "agent_id": "wilson_borges"}'
```

**Esperado**: "Não tenho essa informação" ou similar

### Teste 3: Pergunta complexa
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Explique a metodologia IVIBE", "agent_id": "wilson_borges"}'
```

**Esperado**: Resposta detalhada baseada nos documentos

---

## 6. MONITORAR QUALIDADE

### Ver últimas respostas:
```bash
# Ver analytics
curl http://localhost:8000/analytics | jq '.recent_conversations'

# Ou acessar dashboard
http://201.49.23.97/static/dashboard.html
```

---

## 7. DEBUG: VERIFICAR CONTEXTO RAG

### Testar retrieval:
```bash
cd ~/chatbot
python3 << 'EOF'
from rag.retriever import retrieve_context_multi

query = "Quem é Wilson Borges?"
context = retrieve_context_multi(query, "vectorstore/wilson_borges")
print("CONTEXTO RECUPERADO:")
print(context)
EOF
```

**Se o contexto estiver vazio ou irrelevante:**
- Seus documentos não têm a informação
- O embedding não está encontrando similaridade
- Precisa reformular os documentos ou adicionar mais dados

---

## 8. EXEMPLO DE BOM DOCUMENTO

### Arquivo: `conhecimento_wilson.txt`
```
=== BIOGRAFIA ===
Wilson Borges nasceu em 26 de outubro de 1953 em São Paulo.
Foi jogador profissional de futebol do Palmeiras entre 1970 e 1982.
Encerrou a carreira devido a problemas no joelho após múltiplas cirurgias.

=== CARREIRA EMPRESARIAL ===
Após o futebol, atuou no setor farmacêutico:
- Diretor de Marketing da Wyeth
- Presidente da Zambon Farmacêutica
- Presidente da Medley Farmacêutica
- CEO do Grupo Natulab (período: [especificar])
- CEO da MDHealth (período: [especificar])

Atualmente: NÃO é mais CEO de nenhuma empresa.

=== METODOLOGIA IVIBE ===
Wilson Borges criou a metodologia IVIBE para [completar com descrição exata].
IVIBE significa: [completar].
Foco: Liderança, excelência empresarial, desenvolvimento de equipes.

=== FAMÍLIA ===
Casado com Luciana Borges.
Três filhos: Fernando, Gabriela e Mariana.
```

---

## 9. CHECKLIST ANTI-ALUCINAÇÃO

- [ ] Temperature ≤ 0.05
- [ ] num_predict ≤ 512
- [ ] top_p ≤ 0.8
- [ ] top_k ≤ 10
- [ ] Persona com regras ESTRITAS
- [ ] Documentos bem estruturados e factuais
- [ ] Frases de fallback definidas ("Não tenho essa informação")
- [ ] Testado com perguntas fora do escopo
- [ ] Contexto RAG retornando informação relevante
- [ ] Stop tokens configurados

---

## 10. SE NADA FUNCIONAR

### Opção 1: Usar modelo mais preciso
```bash
# Trocar llama3:8b por mistral:7b-instruct
nano ~/chatbot/agents_config.json
# Alterar "model": "mistral:7b-instruct"
sudo systemctl restart ivibe-chatbot
```

### Opção 2: Formato Q&A estrito
Reformatar TODOS os documentos neste formato:
```
Q: [Pergunta exata]
A: [Resposta exata]

Q: Quem é Wilson Borges?
A: Wilson Borges é um ex-jogador de futebol profissional do Palmeiras...

Q: O que é IVIBE?
A: IVIBE é uma metodologia...
```

### Opção 3: Adicionar validação na API
Implementar sistema de verificação que compara resposta com contexto e rejeita se divergência for alta.

---

## 📞 SUPORTE

Se mesmo após todos os ajustes o agente continuar alucinando:
1. Revisar TODOS os documentos de treinamento
2. Verificar se há informações conflitantes
3. Adicionar mais exemplos do que NÃO falar
4. Considerar fine-tuning do modelo (avançado)
