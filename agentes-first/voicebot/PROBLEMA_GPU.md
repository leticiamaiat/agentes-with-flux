#  Voicebot - Problema de Performance e GPU

##  Situação Atual

**Status**: Voicebot NÃO está funcionando adequadamente

### Causa Raiz

**Sim, você está correto!** O voicebot não está funcionando principalmente devido à **ausência de GPU** e consequente **processamento muito lento**.

---

##  Análise do Problema

### 1. Processamento de Áudio é Intensivo

O voicebot executa 3 operações pesadas:

```
          
   Whisper     Ollama LLM    Bark TTS  
  (STT) ~3s          ~10-15s           ~15-20s   
          
```

**Tempo total**: 28-38 segundos por interação (SEM GPU)

### 2. Modelos Grandes

| Componente | Modelo | Tamanho | GPU? | CPU (tempo) |
|------------|--------|---------|------|-------------|
| **STT** | Faster-Whisper | ~150 MB | Opcional | ~3s |
| **LLM** | Mistral 7B | ~4.7 GB | Sim | ~10-15s |
| **TTS** | Bark | ~5 GB | Sim | ~15-20s |

### 3. Timeout de Requisição

```
Usuário fala → API recebe áudio → TIMEOUT (30s padrão)
                                      ↑
                            Processamento leva >30s
```

**Resultado**: Erro de timeout antes da resposta ficar pronta.

---

##  Por que CPU não é suficiente?

### Modelos de Deep Learning

- **Whisper**: Rede neural com milhões de parâmetros
- **Bark**: Transformers gigantes para síntese de voz
- **Ollama**: LLM com 7 bilhões de parâmetros

### CPU vs GPU

```
CPU (8 cores):      (8 operações paralelas)
GPU (CUDA):         (milhares de cores)
                   
                   
```

**Diferença de velocidade**:
- CPU: 20-30 segundos por resposta
- GPU: 2-5 segundos por resposta

---

##  Soluções

### Solução 1: Usar APIs Externas (Atual - mas paga)

**Substituir**:
- STT local (Whisper) → OpenAI Whisper API
- TTS local (Bark) → OpenAI TTS API

**Vantagem**: Rápido (~2-3s total)  
**Desvantagem**: Custos por uso ($0.006/minuto de áudio)

### Solução 2: Servidor com GPU (Recomendado)

**Opções**:

#### A) VM com GPU
- AWS EC2: `g4dn.xlarge` (~$0.526/hora)
- Google Cloud: `n1-standard-4` + Tesla T4
- Azure: `NC6` series

#### B) GPU Local
- NVIDIA GTX 1660+ (6GB VRAM mínimo)
- RTX 3060 12GB (ideal)
- RTX 4090 (excelente)

#### C) Servidores Dedicados
- Vast.ai (aluguel de GPU)
- RunPod.io
- Lambda Labs

### Solução 3: Modelos Mais Leves (Compromisso)

**Alternativas**:

| Original | Alternativa Leve | Velocidade CPU | Qualidade |
|----------|------------------|----------------|-----------|
| Whisper Large | Whisper Tiny | 3x mais rápido | -20% |
| Mistral 7B | Llama 3.2 3B | 2x mais rápido | -15% |
| Bark | Piper TTS | 10x mais rápido | -30% |

**Implementação**:

```bash
# Modelo LLM menor
ollama pull llama3.2:3b

# TTS mais rápido
pip install piper-tts
```

### Solução 4: Processamento Assíncrono

```python
# Mudar arquitetura:
# 1. Usuário envia áudio
# 2. Retorna ID de requisição
# 3. Processa em background
# 4. Cliente consulta status
# 5. Quando pronto, retorna áudio
```

**Vantagem**: Não dá timeout  
**Desvantagem**: Usuário precisa esperar (mas com feedback)

---

##  Recomendação

### Para Testes/Desenvolvimento

**Use APIs externas**:

```python
# api/main.py - configuração atual
STT: OpenAI Whisper API
TTS: OpenAI TTS API
LLM: Ollama local (OK sem GPU)
```

**Custo**: ~$5-10/mês para testes

### Para Produção

**Opção A - Híbrido** (Recomendado):
```
STT: OpenAI Whisper API (~$0.006/min)
LLM: Ollama local (grátis)
TTS: OpenAI TTS API (~$0.015/1M chars)
```

**Opção B - 100% Local com GPU**:
```
Servidor: GPU NVIDIA (mínimo 6GB VRAM)
STT: Faster-Whisper local
LLM: Ollama local
TTS: Bark local
Custo: Hardware (~$300-500) ou VM (~$300/mês)
```

---

##  Comparação de Custos (mensal)

| Solução | Setup | Mensal | Qualidade | Latência |
|---------|-------|--------|-----------|----------|
| APIs Externas | $0 | $10-30 |  | ~2s |
| VM com GPU | $0 | $300-500 |  | ~3s |
| CPU + Modelos Leves | $0 | $0 |  | ~10s |
| GPU Própria | $500 | $50 (energia) |  | ~2s |

---

##  Como Implementar Solução Leve (Teste)

### 1. Trocar TTS para Piper

```bash
# Instalar
pip install piper-tts

# Usar
from piper import PiperVoice
voice = PiperVoice.load("pt_BR-faber-medium")
audio = voice.synthesize("Olá!")
```

### 2. Trocar LLM para modelo menor

```bash
# Baixar modelo menor
ollama pull llama3.2:3b

# Atualizar config
# api/main.py: model="llama3.2:3b"
```

### 3. Aumentar timeout

```python
# api/main.py
@app.post("/voice-chat")
async def voice_chat(request: Request):
    # Timeout maior
    import asyncio
    try:
        result = await asyncio.wait_for(
            process_audio(file),
            timeout=120.0  # 2 minutos
        )
    except asyncio.TimeoutError:
        return {"error": "Processamento demorou muito"}
```

---

##  Próximos Passos

### Imediato (Hoje)

1.  Confirmar que o problema é performance/timeout
2.  Testar com timeout maior (120s)
3.  Considerar modelos mais leves

### Curto Prazo (Esta Semana)

1.  Implementar processamento assíncrono
2.  Adicionar feedback de progresso
3.  Testar Piper TTS (muito mais rápido)

### Médio Prazo (Este Mês)

1.  Avaliar custo de APIs vs VM com GPU
2.  Decisão: manter local ou migrar para APIs
3.  Se local: comprar GPU ou alugar VM

---

##  FAQ

### P: O chatbot funciona sem GPU?
**R**: Sim! Chatbot só usa texto, é muito mais leve. O gargalo é só no voicebot.

### P: Posso usar CPU mesmo assim?
**R**: Sim, mas será muito lento (30s+ por resposta). Use modelos leves + timeout maior.

### P: Vale a pena comprar uma GPU?
**R**: Se for usar voicebot em produção com alto volume, sim. Senão, APIs são mais baratas.

### P: Qual GPU comprar?
**R**: Mínimo RTX 3060 12GB (~R$ 2.000). Ideal RTX 4070 (~R$ 4.000).

### P: Posso usar Google Colab?
**R**: Sim para testes, mas não para produção (sessões limitadas).

---

**Conclusão**: Você está absolutamente correto - o voicebot falha porque CPU não aguenta processar os modelos pesados de áudio em tempo hábil, resultando em timeouts. A solução é GPU (local ou cloud) ou usar APIs externas.
