# Flux API — contrato para integração

Assistente do evento **ATD26**. Ele responde sobre agenda, sessões, keynotes, palestrantes, participantes, trilhas e expositores, por texto ou por voz.

| | |
|---|---|
| Produção | `https://flux.multiagents.biz` |
| Swagger (testar no navegador) | `https://flux.multiagents.biz/docs` |
| OpenAPI | `https://flux.multiagents.biz/openapi.json` (cópia em [api/openapi.yaml](api/openapi.yaml)) |
| Postman | [api/postman_collection.json](api/postman_collection.json) |
| Autenticação | nenhuma |
| CORS | liberado para qualquer origem |
| Agente | `flux` (é o único e é o padrão) |

> Esta API substitui o contrato antigo da IVIBE ([../API_CONTRATO.md](../API_CONTRATO.md)), que falava dos agentes `pap`, `empresas` e `diagnostico`. Esses agentes não existem mais aqui.

---

## Resumo

| Método | Rota | Para quê |
|---|---|---|
| `POST` | `/chat` | Pergunta por texto e recebe a resposta em markdown |
| `POST` | `/voice-chat` | Pergunta por áudio e recebe JSON ou um WAV com a resposta falada |
| `GET` | `/health` | Saúde da API e estado da voz |
| `GET` | `/agents` | Lista de agentes |

As rotas `/analytics`, `/kpis` e `/diagnostics` vieram da API antiga e **não fazem parte deste contrato**.

---

## `POST /chat`

### Requisição

`Content-Type: application/json`

```json
{
  "message": "Quais sessões acontecem no dia 18 de maio de manhã?",
  "agent_id": "flux",
  "history": [
    { "role": "user", "content": "Oi" },
    { "role": "assistant", "content": "Olá! Sou o Flux..." }
  ]
}
```

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `message` | string | sim | A pergunta, em português, inglês, espanhol ou italiano |
| `agent_id` | string | não | Padrão `"flux"`. Qualquer outro valor devolve `400` |
| `history` | array | não | Turnos anteriores da conversa, do mais antigo ao mais recente. Cada item é `{ "role": "user" \| "assistant", "content": "..." }`. A API usa só os 8 últimos |

A API **não guarda conversa**. Para perguntas de continuação ("e à tarde?", "quem apresenta essa?"), o front precisa mandar o `history`.

Os campos `establishmentId`, `establishmentName`, `segment`, `score`, `temperature`, `contactStatus` e `lastInteraction` são da API antiga e são ignorados.

### Resposta `200`

```json
{
  "reply": "Em 18/05/2026, encontrei os seguintes registros:\n\n| Horário | Sessão | Local | Palestrante/Participante |\n|---|---|---|---|\n| 08:00–09:30 | Keynote | ATD Mainstage | Zack Kass |\n| 09:45–10:15 | Small Moments, Lasting Impact: ... | Learning Stage 3, EXPO, South Hall, Level One | Robyn Defelice (RADLearning) |\n\nSão 48 sessões nesse período; posso filtrar por horário ou tema.",
  "agent_name": "Flux",
  "agent_id": "flux",
  "language": "pt"
}
```

| Campo | Descrição |
|---|---|
| `reply` | A resposta, em **markdown** |
| `agent_name` | `"Flux"` |
| `agent_id` | `"flux"` |
| `language` | Idioma da resposta: `pt`, `en`, `es` ou `it` |

### A resposta vem em markdown: renderize

Listas (agenda, sessões, keynotes, expositores, palestrantes) chegam como **tabela markdown**. O front precisa renderizar markdown (por exemplo com `react-markdown` + `remark-gfm`), senão o usuário vê os `|` crus.

Não remova os caracteres `|` da resposta. A função `normalizeReply` de [Flux/apps/web/src/services/chatService.js](../../Flux/apps/web/src/services/chatService.js) faz isso hoje, e a tabela vira uma linha corrida de texto.

### Como o agente se comporta

- **Idioma.** Responde no idioma da pergunta: português, inglês, espanhol ou italiano.
- **Datas.** As datas do evento vão de 17 a 20/05/2026, no fuso do Pacífico. "Hoje", "amanhã", "today", "mañana" e "domani" são calculados a partir da data real do servidor. Fora da semana do evento, a resposta é "Considerando hoje como DD/MM/AAAA, não encontrei essa informação nos documentos disponíveis."
- **Listas longas.** A tabela traz no máximo 12 linhas e termina com o total (ex.: "São 48 sessões nesse período").
- **Sem informação.** Quando a base não tem a resposta, ele diz uma frase fixa por idioma:
  - pt: "Não encontrei essa informação nos documentos disponíveis."
  - en: "I could not find this information in the available documents."
  - es: "No encontré esa información en los documentos disponibles."
  - it: "Non ho trovato questa informazione nei documenti disponibili."
- **Campo ausente numa tabela.** A célula mostra "Não informado na base" ou o equivalente no idioma da pergunta.
- **Cumprimento.** "Oi", "Hello", "Hola" e "Ciao" recebem uma apresentação fixa, sem passar pelo modelo.
- **Fora do escopo.** Perguntas como futebol recebem uma frase dizendo o que o agente sabe responder.

### Exemplos

cURL:

```bash
curl -X POST https://flux.multiagents.biz/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Who are the keynote speakers?"}'
```

JavaScript:

```js
const res = await fetch("https://flux.multiagents.biz/chat", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ message: pergunta, agent_id: "flux", history }),
});
if (!res.ok) throw new Error(`Flux API ${res.status}`);
const { reply, language } = await res.json(); // reply é markdown
```

---

## `POST /voice-chat`

Segue o mesmo contrato do `/voice-chat` da API da Claro. O fluxo é: o áudio é transcrito (Whisper), a transcrição vai para o mesmo agente do `/chat` e, se pedido, a resposta volta falada (Coqui XTTS v2).

### Requisição

`Content-Type: multipart/form-data`

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `audio` | arquivo | sim | A pergunta gravada: WAV, MP3, OGG, WEBM, M4A etc. O formato do `MediaRecorder` do navegador (`audio/webm`) funciona |
| `return_audio` | `"true"` / `"false"` | não | Padrão `"false"`. Com `"true"`, a resposta é um WAV |
| `agent_id` | string | não | Padrão `"flux"` |
| `history` | string (JSON) | não | O mesmo `history` do `/chat`, serializado: `'[{"role":"user","content":"..."}]'` |

O idioma é **detectado no áudio** (pt, en, es ou it) e a resposta sai nesse idioma.

### Resposta com `return_audio=false` (padrão): JSON

```json
{
  "transcription": "Quem faz a keynote de terça-feira?",
  "reply": "A keynote de terça-feira (19/05/2026) é ministrada por Will Guidara...\n\n| Horário | Sessão | Local | Palestrante/Participante |\n|---|---|---|---|\n| 08:00–09:00 | Unreasonable Hospitality: ... | ATD Mainstage | Will Guidara |",
  "agent_name": "Flux",
  "agent_id": "flux",
  "language": "pt",
  "response_time": 6.93
}
```

O `reply` é o mesmo texto do `/chat`, com tabelas. Use este modo quando o front mostra a resposta escrita.

### Resposta com `return_audio=true`: WAV

O corpo é `audio/wav` e a resposta é **gerada para ser ouvida**:
- sem tabela e sem markdown;
- até cerca de 5 frases;
- até 5 itens citados, com o total quando houver mais.

O texto vem nos headers:

| Header | Conteúdo |
|---|---|
| `X-Transcription-B64` | O que o usuário falou (UTF-8 em base64) |
| `X-Reply-B64` | O texto que foi falado (UTF-8 em base64) |
| `X-Transcription` | A transcrição em ASCII, sem acentos (troca por `?`). Prefira o B64 |
| `X-Language` | `pt`, `en`, `es` ou `it` |
| `X-Agent-Name`, `X-Agent-Id` | `Flux`, `flux` |
| `X-Response-Time` | Segundos no servidor |

O CORS já expõe esses headers ao navegador.

Se a síntese de voz falhar, a API devolve o **JSON** do modo anterior com um campo extra, `audio_error`. Confira o `Content-Type` antes de tratar o corpo como áudio.

### Exemplo em JavaScript (gravar, enviar e tocar)

```js
const form = new FormData();
form.append("audio", blob, "pergunta.webm"); // blob do MediaRecorder
form.append("return_audio", "true");
form.append("history", JSON.stringify(history));

const res = await fetch("https://flux.multiagents.biz/voice-chat", { method: "POST", body: form });
if (res.status === 422) { /* não entendeu o áudio: peça para repetir */ }
if (!res.ok) throw new Error(`Flux API ${res.status}`);

const b64 = (h) => h ? new TextDecoder().decode(Uint8Array.from(atob(h), (c) => c.charCodeAt(0))) : "";

if (res.headers.get("Content-Type")?.startsWith("audio/")) {
  const transcription = b64(res.headers.get("X-Transcription-B64"));
  const reply = b64(res.headers.get("X-Reply-B64"));
  new Audio(URL.createObjectURL(await res.blob())).play();
} else {
  const { transcription, reply, audio_error } = await res.json(); // TTS falhou: mostre o texto
}
```

cURL:

```bash
# JSON
curl -X POST https://flux.multiagents.biz/voice-chat -F "audio=@pergunta.wav"

# WAV + headers
curl -X POST https://flux.multiagents.biz/voice-chat \
  -F "audio=@pergunta.wav" -F "return_audio=true" -D headers.txt -o resposta.wav
```

---

## `GET /health`

```json
{
  "status": "ok",
  "service": "Flux API",
  "total_agents": 1,
  "agents": ["flux"],
  "voice": {
    "stt_loaded": true,
    "stt": "faster-whisper small (cpu)",
    "tts_loaded": false,
    "tts": "xtts_v2 (carrega sob demanda)"
  }
}
```

`tts_loaded: false` é normal. A voz de resposta só é carregada no primeiro pedido com `return_audio=true` e é liberada depois de 10 minutos sem uso.

## `GET /agents`

```json
{ "agents": { "flux": { "name": "Flux", "description": "Assistente do evento: ...", "model": "gemma3:12b", "temperature": 0.3 } } }
```

---

## Erros

| Status | Quando | Corpo |
|---|---|---|
| `400` | `agent_id` diferente de `flux` | `{"detail": "Agente 'x' não encontrado. Disponíveis: ['flux']"}` |
| `422` | `/chat` sem `message` ou JSON inválido; `/voice-chat` sem `audio` ou sem fala reconhecível | `{"detail": ...}` |
| `500` | Erro interno ou modelo indisponível | `{"detail": "..."}` |
| `504` | O modelo não respondeu em 180 s | `{"detail": "Timeout ao aguardar resposta do modelo"}` |

Use um timeout de cliente de **pelo menos 120 s**.

## Tempos típicos

| Pedido | Tempo |
|---|---|
| Cumprimento | instantâneo |
| Pergunta curta ou sem resultado | 1–3 s |
| Resposta com tabela (agenda, lista) | 8–17 s |
| `/voice-chat` em JSON | tempo do texto + 2–5 s de transcrição |
| `/voice-chat` com áudio | 15–30 s; o primeiro pedido depois de 10 min parado leva ~10 s a mais |

O modelo (gemma3:12b) roda numa GPU dividida com outras APIs. Com vários pedidos ao mesmo tempo, eles entram em fila.

## O que o agente sabe

A base são os arquivos do evento ingeridos no servidor:
- agenda com 226 sessões entre 17 e 20/05;
- as 4 keynotes;
- palestrantes, expositores e show specials;
- participantes inscritos;
- páginas e FAQ da conferência;
- artigos de T&D.

Ele não busca nada na internet. Quando os dados do evento mudarem, é preciso rodar a ingestão de novo no servidor (`python ingest/ingest_multi.py flux`).
