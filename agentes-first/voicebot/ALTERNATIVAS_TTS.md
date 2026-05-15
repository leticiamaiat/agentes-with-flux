#  Alternativas Modernas de TTS com Voice Cloning

Comparação de soluções TTS locais com capacidade de clonagem/personalização de voz.

##  Comparação Rápida

| Solução | Qualidade | Velocidade | Voice Clone | Python 3.13 | Facilidade |
|---------|-----------|------------|-------------|-------------|------------|
| **Bark** (Suno AI) |  |  |  |  |  |
| **Piper** |  |  |  |  |  |
| **Coqui TTS** |  |  |  |  |  |
| **pyttsx3** |  |  |  |  |  |
| **StyleTTS2** |  |  |  |  |  |
| **F5-TTS** |  |  |  |  |  |

---

## 1.  Bark (Suno AI) - **RECOMENDADO**

###  Vantagens
- Qualidade de voz **excepcional** e natural
- Suporta **16+ idiomas** incluindo PT-BR
- Voice presets predefinidos (10 por idioma)
- Suporte a emoções: `[laughs]`, `[sighs]`, `[gasps]`
- Compatível com **Python 3.8-3.13**
- Sem limitações de licença

###  Desvantagens
- Modelos grandes (~5GB no download inicial)
- Síntese mais lenta que Piper (~15s por frase)
- Clonagem via presets, não treina vozes customizadas

###  Instalação
```bash
pip install git+https://github.com/suno-ai/bark.git scipy
```

###  Uso
```python
from api.local_tts_bark import text_to_speech

# Voz em português (speaker 6)
audio = text_to_speech(
    "Olá! Como você está?",
    voice_preset="v2/pt_speaker_6"
)

# Com emoção
audio = text_to_speech(
    "Isso é incrível! [laughs] Muito legal!",
    voice_preset="v2/pt_speaker_3"
)
```

###  Voice Presets Português
- `v2/pt_speaker_0` - Voz masculina grave
- `v2/pt_speaker_1` - Voz feminina jovem
- `v2/pt_speaker_2` - Voz masculina enérgica
- `v2/pt_speaker_3` - Voz feminina suave
- `v2/pt_speaker_4` - Voz masculina profissional
- `v2/pt_speaker_5` - Voz feminina madura
- `v2/pt_speaker_6` - Voz masculina amigável  (padrão)
- `v2/pt_speaker_7` - Voz feminina alegre
- `v2/pt_speaker_8` - Voz masculina calma
- `v2/pt_speaker_9` - Voz feminina profissional

---

## 2.  Piper - Mais Rápido

###  Vantagens
- **EXTREMAMENTE rápido** (tempo real)
- Leve (~50MB de modelos)
- Baixíssimo uso de CPU/RAM
- Compatível Python 3.13

###  Desvantagens
- Qualidade inferior ao Bark
- **Não tem voice cloning**
- Menos natural

###  Instalação
```bash
pip install piper-tts
```

###  Uso
```python
from piper import PiperVoice

voice = PiperVoice.load("pt_BR-faber-medium")
audio = voice.synthesize("Olá, mundo!")
```

---

## 3.  StyleTTS2 - Qualidade Máxima

###  Vantagens
- **Melhor qualidade** de todas
- Voice cloning com apenas 5 segundos de áudio
- Controle fino de estilo e emoção
- Compatível Python 3.13

###  Desvantagens
- **Muito lento** (30-60s por frase)
- Configuração complexa
- Alto uso de GPU recomendado

###  Instalação
```bash
pip install git+https://github.com/yl4579/StyleTTS2.git
```

###  Uso
```python
# Requer configuração adicional
from styletts2 import StyleTTS2

model = StyleTTS2()
audio = model.synthesize(
    "Texto aqui",
    reference_audio="voz_referencia.wav"
)
```

---

## 4.  F5-TTS - Novo e Promissor

###  Vantagens
- Tecnologia mais recente (2024)
- Excelente voice cloning
- Boa qualidade
- Compatível Python 3.13

###  Desvantagens
- Ainda em desenvolvimento ativo
- Documentação limitada
- Requer dependências específicas

###  Instalação
```bash
pip install f5-tts
```

---

## 5.  Coqui TTS (XTTS v2) - Clássico

###  Vantagens
- **Melhor voice cloning** geral
- Interface clara e simples
- Grande comunidade
- Multi-idioma

###  Desvantagens
- **NÃO compatível** Python 3.13
- Requer Python 3.8-3.11
- Projeto descontinuado oficialmente

###  Instalação (Somente Python ≤ 3.11)
```bash
pip install TTS
```

---

## 6.  pyttsx3 - Simples e Rápido

###  Vantagens
- **Extremamente simples**
- Instantâneo (usa vozes do sistema)
- Zero dependências pesadas
- Compatível todas versões Python

###  Desvantagens
- Qualidade robótica
- **Sem voice cloning**
- Limitado a vozes do SO

###  Instalação
```bash
pip install pyttsx3
```

---

##  Recomendação por Caso de Uso

### Para este projeto (voicebot local):
**1ª Opção: Bark** 
- Melhor balanço qualidade/facilidade/compatibilidade
- Voice presets funcionam bem para PT-BR
- Código já implementado em `local_tts_bark.py`

**2ª Opção: Piper**
- Se performance é crítica
- Aceita qualidade um pouco menor
- Sem voice cloning, mas muito rápido

**3ª Opção: Coqui TTS**
- Se puder usar Python 3.11
- Melhor voice cloning disponível
- Código original em `local_tts.py`

### Para produção com voz customizada:
**StyleTTS2 ou F5-TTS**
- Treinar com amostras da voz desejada
- Melhor qualidade possível
- Requer mais recursos

---

##  Migração para Bark

Para usar Bark no voicebot:

1. **Instalar Bark:**
```powershell
& "C:/Users/Letic/OneDrive/Documents/IVIS/IVIBE Agentes/.venv/Scripts/python.exe" -m pip install git+https://github.com/suno-ai/bark.git scipy
```

2. **Modificar main.py:**
```python
# Trocar linha de import
# De:
from api.local_tts import text_to_speech as local_tts

# Para:
from api.local_tts_bark import text_to_speech as local_tts
```

3. **Configurar voz (opcional):**
```python
# No código ou via env
os.environ["BARK_VOICE_PRESET"] = "v2/pt_speaker_6"
```

4. **Testar:**
```powershell
python voicebot/api/local_tts_bark.py
```

---

##  Benchmark Aproximado

| Modelo | Tempo/frase | Qualidade | GPU | Tamanho |
|--------|-------------|-----------|-----|---------|
| Bark | 10-15s | 9/10 | Opcional | 5GB |
| Piper | <1s | 6/10 | Não | 50MB |
| Coqui XTTS | 5-10s | 9/10 | Recomendado | 1.8GB |
| StyleTTS2 | 30-60s | 10/10 | Sim | 3GB |
| F5-TTS | 15-20s | 8/10 | Sim | 2GB |
| pyttsx3 | <0.5s | 4/10 | Não | 0MB |

---

##  Dicas

### Para melhorar velocidade do Bark:
```python
# Usar modelo menor
os.environ["SUNO_USE_SMALL_MODELS"] = "1"

# Ou usar GPU
os.environ["SUNO_OFFLOAD_CPU"] = "0"
```

### Para voice cloning real:
Use **StyleTTS2** ou **F5-TTS** e treine com 10-30s de áudio da voz alvo.

### Para desenvolvimento rápido:
Use **pyttsx3** para testes, depois migre para Bark em produção.
