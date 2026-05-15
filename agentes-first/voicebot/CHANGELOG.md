#  Changelog - IVIBE Voicebot

## [1.1.0] - 08/02/2026

###  Adicionado
- **Text-to-Speech (TTS)**: Respostas agora são convertidas em áudio
  - Integração com OpenAI TTS API
  - Suporte a 6 vozes diferentes (alloy, echo, fable, onyx, nova, shimmer)
  - Configuração de modelo (tts-1 ou tts-1-hd)
  
- **Player de Áudio no Chat**:
  - Player HTML5 integrado nas mensagens
  - Reprodução automática de respostas
  - Controles de reprodução (play, pause, volume)
  
- **Documentação**:
  - `CONFIGURACAO_VOZES.md` - Guia completo de configuração de vozes TTS
  - Atualização do README com informações sobre TTS
  - Exemplos de uso de vozes diferentes

###  Modificado
- **API Endpoint `/voice-chat`**:
  - Agora retorna áudio MP3 por padrão
  - Parâmetro `return_audio` para escolher formato de resposta
  - Headers customizados com metadados (transcrição, agente, tempo)
  - Fallback para JSON se TTS falhar
  
- **Frontend (`voice-chat.html`)**:
  - Nova função `addAudioMessage()` para mensagens com áudio
  - Detecção automática de tipo de resposta (áudio vs JSON)
  - Melhor tratamento de erros de TTS
  - Status atualizado durante reprodução

- **Arquitetura**:
  - Fluxo estendido: Áudio → Texto → Processamento → Texto → Áudio
  - Função `text_to_speech()` adicionada em `api/main.py`
  - Configurações de TTS adicionadas

###  Corrigido
- Limpeza adequada de objetos URL após reprodução
- Tratamento de erros quando TTS não está disponível
- Timeout ajustado para chamadas TTS (30s)

###  Performance
- Latência de TTS: ~2-5s (depende do modelo)
- Áudio em formato MP3 compactado
- Streaming de resposta (não aguarda download completo)

---

## [1.0.0] - 05/02/2026

###  Lançamento Inicial
- **Speech-to-Text**: Transcrição de áudio usando OpenAI Whisper
- **RAG**: Sistema de recuperação de contexto com ChromaDB
- **LLM**: Geração de respostas com Ollama (llama3:8b)
- **Multi-Agente**: Suporte a múltiplos agentes configuráveis
- **Interface Web**: Chat com gravação de áudio no navegador
- **Analytics**: Sistema de métricas e estatísticas
- **API RESTful**: Endpoints FastAPI bem documentados
- **Documentação**: README, QUICKSTART e guias completos

###  Estrutura
- Organização de pastas seguindo padrão do chatbot
- Scripts de setup para Windows e Linux
- Configuração via JSON
- Suporte a vectorstores personalizados

---

## Próximas Versões

### [1.2.0] - Planejado
- [ ] Seleção de voz no frontend
- [ ] Ajuste de velocidade de reprodução
- [ ] Download de respostas em áudio
- [ ] Histórico de conversas com áudio
- [ ] Suporte a múltiplos idiomas configurável

### [2.0.0] - Futuro
- [ ] Streaming de áudio em tempo real
- [ ] Reconhecimento de emoção na voz
- [ ] Vozes customizadas (fine-tuning)
- [ ] Suporte a voice cloning
- [ ] Interface mobile nativa

---

## Versionamento

Este projeto segue [Semantic Versioning](https://semver.org/):

- **MAJOR**: Mudanças incompatíveis na API
- **MINOR**: Funcionalidades novas compatíveis
- **PATCH**: Correções de bugs compatíveis

## Como Atualizar

### De 1.0.0 para 1.1.0

1. Puxar código atualizado
2. Não há mudanças breaking na API
3. Respostas agora incluem áudio por padrão
4. Para manter comportamento antigo (JSON):
   ```javascript
   formData.append('return_audio', 'false');
   ```

### Custos Adicionais

Com a versão 1.1.0, há custos adicionais da API TTS da OpenAI:
- TTS-1: $0.015 por 1,000 caracteres
- TTS-1-HD: $0.030 por 1,000 caracteres

Estimativa para 100 conversas/dia (média 400 chars/resposta):
- TTS-1: ~$0.60/dia
- TTS-1-HD: ~$1.20/dia

---

**Desenvolvido por:** Equipe IVIBE  
**Licença:** Proprietária
