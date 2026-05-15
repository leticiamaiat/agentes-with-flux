#  Configuração de Vozes TTS

O IVIBE Voicebot usa a API de Text-to-Speech da OpenAI, que oferece 6 vozes diferentes.

##  Vozes Disponíveis

### 1. **alloy** (Padrão)
- **Características**: Voz neutra e equilibrada
- **Tom**: Neutro
- **Melhor para**: Uso geral, assistentes corporativos

### 2. **echo**
- **Características**: Voz masculina clara
- **Tom**: Médio-grave
- **Melhor para**: Narrativas, explicações técnicas

### 3. **fable**
- **Características**: Voz masculina expressiva
- **Tom**: Médio
- **Melhor para**: Storytelling, conteúdo educacional

### 4. **onyx**
- **Características**: Voz masculina profunda
- **Tom**: Grave
- **Melhor para**: Apresentações formais, notícias

### 5. **nova**
- **Características**: Voz feminina energética
- **Tom**: Médio-agudo
- **Melhor para**: Conteúdo dinâmico, entretenimento

### 6. **shimmer**
- **Características**: Voz feminina suave
- **Tom**: Agudo
- **Melhor para**: Atendimento, conversas amigáveis

##  Como Configurar

### Método 1: Configuração Global (api/main.py)

Edite o arquivo `api/main.py`:

```python
# Configuração do TTS (OpenAI API)
TTS_API_URL = "https://api.openai.com/v1/audio/speech"
TTS_VOICE = "nova"  # ← Altere aqui
TTS_MODEL = "tts-1"
```

Vozes disponíveis: `alloy`, `echo`, `fable`, `onyx`, `nova`, `shimmer`

### Método 2: Por Agente (agents_config.json)

Você pode configurar vozes diferentes para cada agente:

```json
{
  "agents": {
    "wilson_borges": {
      "name": "Wilson Borges",
      "model": "llama3:8b",
      "persona_file": "prompts/wilson_borges.txt",
      "vectorstore_path": "vectorstore/wilson_borges",
      "tts_voice": "onyx"  ← Adicione esta linha
    },
    "assistente": {
      "name": "Assistente Virtual",
      "model": "llama3:8b",
      "persona_file": "prompts/assistente.txt",
      "vectorstore_path": "vectorstore/assistente",
      "tts_voice": "nova"  ← Voz diferente
    }
  }
}
```

**Nota:** Esta funcionalidade requer modificação no código para ler a voz do config.

##  Modelos TTS

### tts-1 (Padrão)
- **Latência**: Baixa (~2-3s)
- **Qualidade**: Boa
- **Custo**: Menor
- **Uso**: Recomendado para produção

### tts-1-hd
- **Latência**: Média (~3-5s)
- **Qualidade**: Excelente (HD)
- **Custo**: Maior
- **Uso**: Quando qualidade é prioridade

Para alterar, edite em `api/main.py`:

```python
TTS_MODEL = "tts-1-hd"  # Alta qualidade
```

##  Custos (OpenAI)

**TTS-1:**
- $0.015 por 1,000 caracteres

**TTS-1-HD:**
- $0.030 por 1,000 caracteres

**Exemplo:**
- Resposta de 500 caracteres com tts-1 = $0.0075
- 100 respostas/dia = ~$0.75/dia

##  Customização Avançada

### Implementar Seleção de Voz no Frontend

Adicione um seletor no HTML:

```html
<select id="voiceSelect">
    <option value="alloy">Alloy (Neutro)</option>
    <option value="echo">Echo (Masculino)</option>
    <option value="fable">Fable (Narrativo)</option>
    <option value="onyx">Onyx (Profundo)</option>
    <option value="nova">Nova (Feminino Energético)</option>
    <option value="shimmer">Shimmer (Feminino Suave)</option>
</select>
```

Modifique o JavaScript:

```javascript
formData.append('tts_voice', voiceSelect.value);
```

E atualize a API para aceitar o parâmetro:

```python
@app.post("/voice-chat")
async def voice_chat(
    audio: UploadFile = File(...),
    agent_id: str = Form("default"),
    return_audio: str = Form("true"),
    tts_voice: str = Form(TTS_VOICE)  # ← Novo parâmetro
):
    # Usar tts_voice na chamada text_to_speech()
    audio_bytes = text_to_speech(response_text, voice=tts_voice)
```

##  Suporte a Idiomas

A API TTS suporta múltiplos idiomas automaticamente:
- Português 
- Inglês 
- Espanhol 
- Francês 
- Alemão 
- E mais...

O idioma é detectado automaticamente pelo texto de entrada.

##  Comparação de Vozes

| Voz     | Tom        | Gênero    | Energia | Formalidade |
|---------|------------|-----------|---------|-------------|
| alloy   | Neutro     | Neutro    | Média   | Média       |
| echo    | Médio-Grave| Masculino | Média   | Alta        |
| fable   | Médio      | Masculino | Alta    | Baixa       |
| onyx    | Grave      | Masculino | Baixa   | Muito Alta  |
| nova    | Médio-Agudo| Feminino  | Alta    | Baixa       |
| shimmer | Agudo      | Feminino  | Média   | Média       |

##  Recomendações por Caso de Uso

**Assistente Corporativo:**
- Voz: `onyx` ou `echo`
- Modelo: `tts-1`

**Atendimento ao Cliente:**
- Voz: `nova` ou `shimmer`
- Modelo: `tts-1`

**Educação/Tutorial:**
- Voz: `fable` ou `nova`
- Modelo: `tts-1-hd`

**Notícias/Formal:**
- Voz: `onyx`
- Modelo: `tts-1-hd`

**Conversação Casual:**
- Voz: `alloy` ou `shimmer`
- Modelo: `tts-1`

##  Testes

Para testar diferentes vozes, use o script de teste:

```bash
# Criar arquivo de teste
echo "Olá! Esta é uma mensagem de teste para avaliar a qualidade da voz." > test.txt

# Testar com curl (se implementar endpoint de teste)
curl -X POST http://localhost:8001/test-tts \
  -F "text=@test.txt" \
  -F "voice=nova" \
  -o output.mp3

# Reproduzir
start output.mp3  # Windows
# ou
open output.mp3   # Mac
```

---

**Nota:** Todas as vozes funcionam em português sem configuração adicional!
