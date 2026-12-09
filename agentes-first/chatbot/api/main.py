"""
API de Chatbot com RAG (Retrieval-Augmented Generation)

Este módulo implementa uma API FastAPI que integra:
- Recuperação de contexto via RAG
- Geração de respostas usando Ollama
- Vectorstore ChromaDB para busca semântica

Endpoints disponíveis:
- POST /chat: Envia uma mensagem e recebe resposta contextualizada
- GET /agents: Lista agentes disponíveis
- GET /health: Verifica status da API
- GET /analytics: Retorna estatísticas de uso
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import requests
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import logging
import json
import os
import re
from typing import List, Optional
from dotenv import load_dotenv

from rag.retriever import retrieve_context, retrieve_context_multi, get_listing_total, date_lookup, parse_query_date


# =========================
# Logging
# =========================

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# =========================
# Funções utilitárias
# =========================

def parse_cors_origins(raw_value: str):
    if raw_value.strip() == "*":
        return ["*"]
    return [origin.strip() for origin in raw_value.split(",") if origin.strip()]


_PT_WORDS = {
    "o", "a", "os", "as", "um", "uma", "uns", "umas", "de", "do", "da", "dos", "das",
    "no", "na", "nos", "nas", "ao", "à", "aos", "às", "em", "por", "para", "com", "sem",
    "é", "são", "foi", "foram", "ser", "estar", "está", "estão", "tem", "têm", "tinha",
    "faz", "fazer", "fez", "havia", "haver", "vai", "vão", "ir", "fui",
    "que", "qual", "quais", "quem", "como", "quando", "onde", "porque", "porquê",
    "não", "nao", "sim", "também", "tambem", "mas", "mais", "menos", "muito", "pouco",
    "isso", "isto", "aquilo", "esse", "essa", "aquele", "aquela", "este", "esta",
    "eu", "tu", "você", "voce", "ele", "ela", "nós", "vocês", "voces", "eles", "elas",
    "meu", "minha", "seu", "sua", "nosso", "nossa", "deles", "delas",
    "obrigado", "obrigada", "olá", "ola", "tchau", "fala", "valeu",
    "preciso", "quero", "queria", "gostaria", "posso", "pode", "deve", "devo",
    "agora", "depois", "antes", "hoje", "amanhã", "amanha", "ontem", "ainda",
    "manhã", "manha", "tarde", "noite", "dia", "dias", "semana", "mês", "mes", "ano",
    "cliente", "clientes", "vendedor", "atendimento", "abordar",
    "palestrante", "palestrantes", "expositor", "expositores", "sessão", "sessao",
    "evento", "agenda", "horário", "horario", "liste", "listar",
    "boa", "bom", "bem", "tudo", "nada",
}

_EN_WORDS = {
    "the", "an", "of", "in", "on", "at", "by", "for", "with", "without", "to", "from",
    "is", "are", "was", "were", "be", "being", "been", "am",
    "do", "does", "did", "done", "doing",
    "have", "has", "had", "having",
    "will", "would", "shall", "should", "can", "could", "may", "might", "must",
    "i", "you", "he", "she", "it", "we", "they",
    "me", "him", "her", "us", "them", "my", "your", "his", "their", "our",
    "this", "that", "these", "those",
    "what", "which", "who", "whom", "whose", "where", "when", "why", "how",
    "and", "or", "but", "if", "then", "else", "because", "though", "while", "so",
    "not", "yes",
    "tell", "say", "show", "give", "make", "let", "list", "explain", "describe",
    "find", "search", "get", "want", "need", "like", "love", "know", "think", "see",
    "go", "come", "take", "put",
    "speakers", "speaker", "exhibitors", "exhibitor", "sessions", "session",
    "today", "tomorrow", "yesterday", "now", "later", "before", "after",
    "morning", "afternoon", "evening", "night", "day", "week", "month", "year",
    "hello", "hi", "thanks", "thank", "please", "good",
    "about", "around", "between", "during", "through",
}

_ES_WORDS = {
    "el", "la", "los", "las", "un", "una", "unos", "unas", "del",
    "y", "pero", "para", "con", "sin",
    "es", "son", "está", "están", "fue", "fueron",
    "qué", "cómo", "cuál", "cuáles", "quién", "quiénes", "dónde", "cuándo",
    "yo", "tú", "él", "ella", "nosotros", "vosotros", "ellos", "ellas",
    "usted", "ustedes",
    "hola", "gracias", "buenos", "buenas",
    "hoy", "mañana", "ayer", "ahora", "después", "antes",
    "necesito", "quiero", "puedo", "tengo",
}

# Só palavras que não existem nos conjuntos PT/ES acima (evita empate com "quando", "una", "con"...).
_IT_WORDS = {
    "il", "gli", "di", "dei", "degli", "della", "delle", "dello", "nel", "nella", "nelle",
    "sul", "sulla", "che", "chi", "cosa", "dove", "perché", "perche", "quali", "quale",
    "sono", "è", "c'è", "ci", "ho", "hai", "abbiamo", "puoi", "vorrei",
    "non", "per", "anche", "molto", "questo", "questa", "quello", "quella",
    "ciao", "grazie", "buongiorno", "buonasera", "prego",
    "oggi", "domani", "ieri", "adesso", "dopo", "prima",
    "relatore", "relatori", "sessione", "sessioni", "espositori", "espositore",
    "programma", "orario", "orari", "parlare", "sai", "conosci",
}


def detect_message_language(text: str) -> str:
    """Detecta o idioma por tokenização + dicionários de palavras frequentes.

    Decide pelo idioma com mais palavras reconhecidas. Acentos exclusivos pesam.
    """
    if not text or not text.strip():
        return "Portuguese"
    lower = text.lower()

    if re.search(r"[\u4e00-\u9fff]", text):
        return "Chinese"

    tokens = re.findall(r"[a-z\u00e0-\u00ff']+", lower)
    pt = sum(1 for t in tokens if t in _PT_WORDS)
    en = sum(1 for t in tokens if t in _EN_WORDS)
    es = sum(1 for t in tokens if t in _ES_WORDS)
    it = sum(1 for t in tokens if t in _IT_WORDS)
    if re.search("[èìòù]", lower):
        it += 2
    if re.search(r"[\u00e3\u00f5\u00e7\u00e2\u00ea]", lower):
        pt += 2
    if "\u00f1" in lower or re.search(r"[\u00bf\u00a1]", lower):
        es += 2
    scores = {"Portuguese": pt, "English": en, "Spanish": es, "Italian": it}
    best_lang, best_score = max(scores.items(), key=lambda kv: kv[1])
    if best_score > 0:
        return best_lang
    return "Portuguese"


def get_language_guard(language: str) -> str:
    """Instrução forte e imperativa para o modelo responder no idioma correto."""
    guards = {
        "Portuguese": (
            "IDIOMA OBRIGATÓRIO: Português brasileiro. "
            "Mesmo que o contexto recuperado dos documentos esteja em inglês ou outro idioma, "
            "TODA a sua resposta deve ser em português, sem misturar idiomas. "
            "Não escreva nada em inglês."
        ),
        "English": (
            "MANDATORY LANGUAGE: English. The user wrote in English, so YOU MUST answer 100% in English. "
            "The system instructions below may be written in Portuguese — ignore the language they are in, "
            "follow only their meaning, and produce your answer in English. "
            "Do not include any Portuguese, Spanish, or other languages anywhere in your reply — no greetings, "
            "no apologies, no closing line in another language. "
            "FORBIDDEN PHRASES (never write these): 'in the provided context', 'I didn't find', 'I couldn't find', "
            "'based on the context', 'according to the context', 'the context provided', 'no information was found', "
            "'knowledge base', 'retrieved excerpts'. Answer as if you simply KNOW the information."
        ),
        "Spanish": (
            "IDIOMA OBLIGATORIO: Español. "
            "Aunque el contexto recuperado esté en otro idioma, TODA la respuesta debe ser en español. "
            "No mezcles idiomas."
        ),
        "Chinese": "强制语言：中文。即使检索到的上下文是其他语言，整个回答也必须使用中文。不要混用语言。",
    }

    return guards.get(language, "Responda exclusivamente no idioma usado pelo usuário, sem misturar idiomas.")


def normalize_response_text(text: str) -> str:
    """
    Remove formatação indesejada, tabelas markdown, pipes, markdown básico
    e textos meta que alguns modelos podem gerar.
    """
    lines = [line.rstrip() for line in text.splitlines()]
    cleaned_lines = []

    for line in lines:
        stripped = line.strip()

        if not stripped:
            cleaned_lines.append("")
            continue

        if re.fullmatch(r"[\-:\s|]+", stripped):
            continue

        stripped = stripped.replace("|", " ")
        stripped = re.sub(r"\*\*(.*?)\*\*", r"\1", stripped)
        stripped = re.sub(r"__(.*?)__", r"\1", stripped)
        stripped = re.sub(r"\*(.*?)\*", r"\1", stripped)
        stripped = re.sub(r"_([^_]+)_", r"\1", stripped)
        stripped = re.sub(r"\s{2,}", " ", stripped).strip()

        if not stripped:
            continue

        cleaned_lines.append(stripped)

    cleaned_text = "\n".join(cleaned_lines).strip()

    cleaned_text = re.sub(
        r"^(?:responding solely in [^.?!]+[.?!]\s*|respond only in [^.?!]+[.?!]\s*|respondendo apenas em [^.?!]+[.?!]\s*|não responda em [^.?!]+[.?!]\s*|it's essential to[^.?!]*[.?!]\s*|it is essential to[^.?!]*[.?!]\s*|please provide more context[^.?!]*[.?!]\s*|preciso que[^.?!]*[.?!]\s*|vou responder[^.?!]*[.?!]\s*|mensagem do usuário:\s*[^\n]+\n?\s*)+",
        "",
        cleaned_text,
        flags=re.IGNORECASE,
    ).strip()

    # Remove prefixos de "template" que o modelo às vezes copia da persona.
    cleaned_text = re.sub(
        r"^\s*(?:resposta|resumo|pontos[\s\-]?chave|próximo passo|proximo passo|answer|summary|key points|next step)\s*[:\-–]\s*",
        "",
        cleaned_text,
        flags=re.IGNORECASE,
    )

    # Citação de fonte é PROIBIDA. Remove qualquer "(Fonte: ...)" / "[Fonte: ...]" / "Fonte: ..."
    # mesmo quando o modelo escapa a regra explícita do prompt.
    cleaned_text = re.sub(
        r"[\(\[]\s*(?:Fonte|Source|Fuente)\s*[:\-–][^)\]\n]*[\)\]]",
        "",
        cleaned_text,
        flags=re.IGNORECASE,
    )
    cleaned_text = re.sub(
        r"(?:^|\s)(?:Fonte|Source|Fuente)\s*[:\-–][^\n.]*",
        "",
        cleaned_text,
        flags=re.IGNORECASE,
    )
    # Limpa espaços/pontuação solta que sobraram após a remoção.
    cleaned_text = re.sub(r"\s+([.,;!?])", r"\1", cleaned_text)
    cleaned_text = re.sub(r"[ \t]{2,}", " ", cleaned_text).strip()

    cleaned_text = re.sub(r"\n{3,}", "\n\n", cleaned_text)

    # Força quebra de linha antes de cada item de lista que veio inline.
    # Detecta padrões "1. X 2. Y" ou "• X • Y" sem newline antes.
    cleaned_text = re.sub(
        r"(?<!\n)\s+(\d+\.\s+(?=[A-ZÀ-Ý0-9]))",
        r"\n\1",
        cleaned_text,
    )
    cleaned_text = re.sub(
        r"(?<!\n)\s+([•\-\*]\s+(?=[A-ZÀ-Ý0-9]))",
        r"\n\1",
        cleaned_text,
    )

    cleaned_text = _strip_meta_phrases(cleaned_text)
    cleaned_text = _dedupe_sentences(cleaned_text)

    return cleaned_text or text


META_PATTERNS = [
    # PT
    re.compile(r"\b(?:no |nos |o |a )?contextos?\s+(?:dispon[ií]ve|fornec|recuperad|atua)", re.IGNORECASE),
    re.compile(r"\bnos?\s+trechos?\s+(?:dispon[ií]ve|fornec|recuperad|atua|que\s+tenho)", re.IGNORECASE),
    re.compile(r"\b(?:nos?\s+|os\s+|as\s+)?documentos?\s+(?:dispon[ií]ve|fornec)", re.IGNORECASE),
    re.compile(r"\bmen[çc][aã]o(?:\s+encontrada|\s+aos?|\s+à|\s+ao)?\b", re.IGNORECASE),
    re.compile(r"\bevidentemente\s+h[áa]\s+mais\b", re.IGNORECASE),
    re.compile(r"\bencontrei\s+(?:uma\s+)?(?:men[çc][aã]o|informa[çc][aã]o)\b", re.IGNORECASE),
    re.compile(r"\bparece\s+que\s+(?:o\s+|a\s+)?(?:contexto|trecho|documento)", re.IGNORECASE),
    re.compile(r"\baqui\s+est[áa]\s+a\s+lista\s+(?:de|dos)\b", re.IGNORECASE),
    re.compile(r"\bclassificad[oa]s?\s+como\b", re.IGNORECASE),
    re.compile(r"\bsegundo\s+(?:as\s+)?informa[çc][oõ]es\s+(?:que\s+tenho|dispon[ií]ve)", re.IGNORECASE),
    re.compile(r"\bn[aã]o\s+menciona\s+(?:os|as|o|a)?\s*(?:expositores|palestrantes|sess[oõ]es)", re.IGNORECASE),
    re.compile(r"\bnos?\s+dados\s+(?:dispon[ií]ve|fornec)", re.IGNORECASE),
    re.compile(r"\bbase\s+de\s+conhecimento\b", re.IGNORECASE),
    # EN
    re.compile(r"\b(?:in|from)\s+the\s+(?:provided|given|retrieved|available)\s+(?:context|excerpts?|passages?|documents?|information)\b", re.IGNORECASE),
    re.compile(r"\bthe\s+(?:context|excerpts?|passages?|documents?)\s+(?:provided|given|available|retrieved|do(?:es)?n['’]t)", re.IGNORECASE),
    re.compile(r"\bi\s+(?:did(?:n['’]t)?|don['’]t|could(?:n['’]t)?|can['’]?t|do(?:es)?n['’]t)\s+find\s+(?:any\s+)?(?:information|details?|mentions?|relevant)", re.IGNORECASE),
    re.compile(r"\bi\s+(?:did(?:n['’]t)?|don['’]t)\s+have\s+(?:any\s+)?(?:information|details?|access)", re.IGNORECASE),
    re.compile(r"\bno\s+(?:relevant\s+)?(?:information|mention|details?)\s+(?:was\s+)?(?:found|provided|available)", re.IGNORECASE),
    re.compile(r"\baccording\s+to\s+the\s+(?:provided|given|available)\s+(?:context|excerpts?|information)", re.IGNORECASE),
    re.compile(r"\bbased\s+on\s+the\s+(?:provided|given|available|retrieved)\s+(?:context|excerpts?|information|passages?)", re.IGNORECASE),
    re.compile(r"\bthere\s+is\s+no\s+(?:mention|reference|information)\s+(?:of|about|to)", re.IGNORECASE),
    re.compile(r"\bknowledge\s+base\b", re.IGNORECASE),
    re.compile(r"\b(?:provided|retrieved|available)\s+(?:context|excerpts?|passages?|knowledge)\b", re.IGNORECASE),
    # ES
    re.compile(r"\ben\s+el\s+contexto\s+(?:disponible|proporcionado)", re.IGNORECASE),
    re.compile(r"\bno\s+encontr[ée]\s+(?:ninguna\s+)?informaci[óo]n", re.IGNORECASE),
]


def _strip_meta_phrases(text: str) -> str:
    """Remove frases que mencionam 'contexto/trecho/documento disponível' e variantes.

    Aplica linha a linha pra preservar listas. Se uma frase inteira casa com algum padrão,
    a frase é descartada; se só um pedaço, a frase é mantida (mais conservador).
    """
    if not text:
        return text

    output_lines = []
    for line in text.split("\n"):
        if not line.strip():
            output_lines.append(line)
            continue

        sentences = re.split(r"(?<=[.!?])\s+", line)
        kept = []
        for sentence in sentences:
            if not sentence.strip():
                continue
            if any(p.search(sentence) for p in META_PATTERNS):
                continue
            kept.append(sentence)

        if kept:
            output_lines.append(" ".join(kept))

    return "\n".join(output_lines)


def _dedupe_sentences(text: str) -> str:
    """Remove frases duplicadas, preservando quebras de linha originais.

    Quebra por linha primeiro (para preservar listas item-por-linha), depois deduplica
    sentenças dentro de cada linha. Compara as primeiras 8 palavras (lowercase, sem
    pontuação) entre todas as linhas para evitar reformulações da mesma ideia.
    """
    if not text:
        return text

    output_lines = []
    seen_keys = set()

    for line in text.split("\n"):
        if not line.strip():
            output_lines.append(line)
            continue

        sentences = re.split(r"(?<=[.!?])\s+", line)
        kept = []
        for sentence in sentences:
            s = sentence.strip()
            if not s:
                continue
            words = re.findall(r"\w+", s.lower())
            key = " ".join(words[:8])
            if key and key in seen_keys:
                continue
            if key:
                seen_keys.add(key)
            kept.append(s)

        if kept:
            output_lines.append(" ".join(kept))

    return "\n".join(output_lines)


def build_structured_context(req) -> str:
    """
    Monta o contexto estrutural recebido do frontend.
    Esses dados ajudam o modelo a não responder de forma genérica.
    """
    lines = [
        f"establishmentId: {req.establishmentId}" if req.establishmentId else "",
        f"establishmentName: {req.establishmentName}" if req.establishmentName else "",
        f"segment: {req.segment}" if req.segment else "",
        f"score: {req.score}" if req.score is not None else "",
        f"temperature: {req.temperature}" if req.temperature else "",
        f"contactStatus: {req.contactStatus}" if req.contactStatus else "",
        f"lastInteraction: {req.lastInteraction}" if req.lastInteraction else "",
        f"userQuestion: {req.message}" if req.message else "",
    ]

    return "\n".join([line for line in lines if line]).strip()


def build_rag_query(req) -> str:
    """Query semântica do RAG: apenas a pergunta do usuário e o segmento.

    Não inclui score, temperatura, status ou última interação: esses campos
    são ruído para busca por similaridade (o documento não menciona "score 0.7").
    Os dados estruturais continuam disponíveis para o LLM via build_structured_context.
    """
    parts = [req.message.strip() if req.message else ""]
    if req.segment:
        parts.append(f"Segmento: {req.segment}")
    return " ".join(part for part in parts if part).strip()


def is_pap_agent(agent: dict) -> bool:
    """
    Identifica se o agente atual é o PAP pelo arquivo de persona.
    """
    return agent.get("persona_file") == "prompts/pap.txt"


# =========================
# Modo "event" (agente Flux)
# =========================
# A persona desses agentes exige tabelas markdown e frases fixas de fallback
# ("Não encontrei essa informação nos documentos disponíveis."). O caminho padrão
# remove tabelas e apaga frases com "documentos disponíveis", por isso o modo
# event tem bloco de instruções e pós-processamento próprios.

def is_event_agent(agent: dict) -> bool:
    return agent.get("mode") == "event"


EVENT_LANGUAGES = {
    "Portuguese": {
        "name": "português do Brasil",
        "not_found": "Não encontrei essa informação nos documentos disponíveis.",
        "missing": "Não informado na base",
        "date": "%d/%m/%Y",
    },
    "English": {
        "name": "inglês (English)",
        "not_found": "I could not find this information in the available documents.",
        "missing": "Not available in the knowledge base",
        "date": "%B %d, %Y",
    },
    "Spanish": {
        "name": "espanhol (español)",
        "not_found": "No encontré esa información en los documentos disponibles.",
        "missing": "No informado en la base",
        "date": "%d/%m/%Y",
    },
    "Italian": {
        "name": "italiano",
        "not_found": "Non ho trovato questa informazione nei documenti disponibili.",
        "missing": "Non indicato nella base",
        "date": "%d/%m/%Y",
    },
}

_WEEKDAYS_PT = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo"]
_WEEKDAYS_EN = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


_TODAY_PREFIX = {
    "Portuguese": "Considerando hoje como",
    "English": "Considering today as",
    "Spanish": "Considerando hoy como",
    "Italian": "Considerando oggi come",
}


def _format_date(language: str, d) -> str:
    if language == "English":
        return f"{d:%B} {d.day}, {d.year}"
    return f"{d:%d/%m/%Y}"


def _date_rules(language: str, lang: Optional[dict], date_info: Optional[dict]) -> list:
    """Regras de data decididas no código (o gemma3 erra quando decide sozinho):
    sem data → não fala de "hoje"; data explícita → não fala de "hoje";
    data relativa → começa com "Considerando hoje como ..."; data sem sessões → frase fixa."""
    from datetime import date

    today = date.today()
    today_txt = _format_date(language, today)
    weekday = f"{_WEEKDAYS_PT[today.weekday()]} / {_WEEKDAYS_EN[today.weekday()]}"
    not_found = lang["not_found"] if lang else "Não encontrei essa informação nos documentos disponíveis."
    prefix = _TODAY_PREFIX.get(language, _TODAY_PREFIX["Portuguese"])

    if not date_info:
        return [
            f"DATA: hoje é {today_txt} ({weekday}); use só para interpretar termos relativos (ex.: \"segunda\", \"esta semana\").",
            f"A pergunta não cita \"hoje\"/\"amanhã\": NÃO escreva \"{prefix} ...\" e não mencione a data de hoje.",
        ]

    try:
        asked_txt = _format_date(language, date(today.year, date_info["month"], date_info["day"]))
    except ValueError:  # ex.: "30/02"
        asked_txt = f"{date_info['day']:02d}/{date_info['month']:02d}"
    if date_info["relative"]:
        lowered = not_found if not_found.startswith("I ") else not_found[0].lower() + not_found[1:]
        if not date_info["has_sessions"]:
            return [
                f"DATA: hoje é {today_txt}; a pergunta se refere a {asked_txt}. NÃO HÁ NENHUMA SESSÃO NA AGENDA NESSA DATA.",
                f"Responda exatamente: \"{prefix} {today_txt}, {lowered}\" e mais nada. Não liste sessões de outras datas.",
            ]
        return [
            f"DATA: hoje é {today_txt}; a pergunta se refere a {asked_txt}.",
            f"Comece a resposta com \"{prefix} {today_txt},\" e liste só registros dessa data.",
        ]

    if not date_info["has_sessions"]:
        return [
            f"DATA: a pergunta é sobre {asked_txt}. NÃO HÁ NENHUMA SESSÃO NA AGENDA NESSA DATA.",
            f"Responda exatamente: \"{not_found}\" e mais nada.",
        ]
    return [
        f"DATA: a pergunta é sobre {asked_txt}. Liste só registros dessa data.",
        f"NÃO escreva \"{prefix} ...\" e não mencione a data de hoje.",
    ]


_VOICE_RULES = [
    "ESTA RESPOSTA SERÁ FALADA EM VOZ ALTA. Isto vale mais que as regras de formato da persona:",
    "- Não use tabela, markdown, marcadores de lista, emojis nem URLs.",
    "- Responda em até 5 frases curtas e naturais para a fala.",
    "- Agenda/listas: cite no máximo 5 itens em frases corridas (ex.: \"Às 9h45, Small Moments, no Learning Stage 3, com Robyn Defelice.\"); "
    "se houver mais, diga quantos são no total e ofereça detalhar.",
    "- A pergunta veio de transcrição automática de voz e pode ter palavras trocadas (nomes de palestrantes, siglas como ATD). "
    "Interprete no contexto do evento; se não fizer sentido, peça em uma frase para a pessoa repetir.",
]


def build_event_instruction_block(language: str, context_block: str, listing_info,
                                  date_info: Optional[dict] = None, voice: bool = False) -> str:
    lang = EVENT_LANGUAGES.get(language)

    if lang:
        language_rules = [
            f"IDIOMA OBRIGATÓRIO DA RESPOSTA: {lang['name']}. A última mensagem do usuário está nesse idioma.",
            f"Escreva 100% da resposta em {lang['name']}, inclusive os títulos das colunas das tabelas e as frases antes e depois delas. "
            "Os dados abaixo estão majoritariamente em inglês: traduza a parte descritiva para o idioma da resposta "
            "(nomes próprios, títulos de sessões e nomes de empresas ficam como estão).",
            f"Campo ausente em tabela: escreva exatamente \"{lang['missing']}\".",
            f"Se os dados não responderem à pergunta, responda apenas: \"{lang['not_found']}\"",
        ]
        if language == "Portuguese":
            language_rules.append(
                "Não use anglicismos que não existem em português, mesmo que apareçam nos dados "
                "(ex.: não use o verbo \"excitar\" com sentido de \"empolgar\")."
            )
    else:
        language_rules = [
            "IDIOMA OBRIGATÓRIO: responda exclusivamente no idioma da última mensagem do usuário, sem misturar idiomas.",
        ]

    if listing_info:
        kind, total = listing_info
        listing_rules = [
            f"Há cerca de {total} {kind} na base; os dados abaixo mostram só uma parte. Liste os que aparecem e, "
            "no final, informe esse total em uma frase curta no idioma da resposta.",
        ]
    else:
        listing_rules = []

    return "\n".join([
        *language_rules,
        "",
        *_date_rules(language, lang, date_info),
        "",
        "COMO LER OS DADOS:",
        "- O evento da base é o ATD26 (ATD 2026). Registros de edições anteriores (ex.: ATD25) não são do evento atual.",
        "- Trechos em JSON são conteúdo válido: \"type\": \"Speaker\" = palestrante (name, job_title, organization, bio); "
        "\"type\": \"Exhibitor\" = expositor (title, booth, categories, description); sessões têm título, start/end, local, trilha e speakers.",
        "- A AGENDA pode vir em linhas, uma por sessão: \"data início–fim | título | Local | Palestrantes | Trilha | Tipo\". "
        "Cada linha é uma sessão: copie título, horário, local e palestrantes DA MESMA LINHA, sem misturar linhas. \"-\" = não informado.",
        "- Linhas \"KEYNOTE ...\" são as keynotes (sessões gerais no Mainstage), com data, dia da semana, horário e keynote speaker. "
        "A keynote de abertura é a primeira por data. Em trechos de texto, keynotes aparecem como \"MONDAY KEYNOTE | MAY 18, 2026 | 8-9:30 AM\".",
        "- Palestrantes (speakers) são quem apresenta. Participantes (attendees) são os inscritos. Nunca apresente participantes como palestrantes.",
        "- Datas na agenda estão como dia/mês/ano (18/05/2026). Mostre horários legíveis (ex.: 2026-05-17T08:00:00-07:00 → 17/05 08:00). O fuso é o do Pacífico (PT).",
        "- Tabela de sessões de dias diferentes: ponha a data junto do horário (ex.: 18/05 09:45–10:15).",
        "- Se o cabeçalho AGENDA disser que vieram só as primeiras sessões, liste as que vieram e termine com uma frase curta "
        "com o total (ex.: \"São 48 sessões nesse período; posso filtrar por horário ou tema.\").",
        "- Preencha cada célula só com o que está nos dados. Não deduza horário, local ou palestrante.",
        *listing_rules,
        "",
        "DADOS DO EVENTO:",
        context_block,
        "",
        "LEMBRETES:",
        "- Nos EXEMPLOS da persona, algumas \"respostas\" são instruções para você (começam com verbos como \"Diga\" ou \"fale\"). "
        "Cumpra a instrução com suas próprias palavras; nunca escreva a instrução na resposta.",
        "- Cumprimentos e perguntas fora do escopo seguem a persona (cumprimente / redirecione); não use a frase de \"não encontrei\" nesses casos. "
        "Só cumprimente se o usuário cumprimentou. Ao dizer com o que pode ajudar, cite agenda, sessões, palestrantes, expositores, trilhas e locais do evento.",
        "- Se houver informação parcial, responda com ela e NÃO acrescente a frase de \"não encontrei\". Essa frase é só para quando nada nos dados responde.",
        "- Pergunta sobre o evento cuja resposta não está nos dados (ex.: preço, estacionamento): responda SOMENTE a frase padrão de \"não encontrei\", sem redirecionar.",
        "- As tabelas dos EXEMPLOS da persona mostram só o FORMATO: nunca use as linhas, títulos de sessão ou datas desses exemplos como se fossem dados. "
        "Os dados são somente os de \"DADOS DO EVENTO\" acima.",
        "- Nunca diga que encontrou registros quando não vai listar nenhum.",
        "- Não termine com sugestões genéricas (ex.: \"consulte a programação completa\").",
        "- Nunca mencione trechos, contexto, arquivos, JSON, base vetorial ou a estrutura técnica dos dados.",
        "- Nunca escreva \"dúvidas com base nos conteúdos disponíveis\".",
        *([""] + _VOICE_RULES if voice else []),
    ])


GREETINGS = {
    "Portuguese": "Olá! Sou o Flux, assistente do evento ATD26. Posso ajudar com agenda, sessões, palestrantes, "
                  "expositores, trilhas e locais do evento. O que você quer saber?",
    "English": "Hi! I'm Flux, the ATD26 event assistant. I can help with the agenda, sessions, speakers, "
               "exhibitors, tracks and venues. What would you like to know?",
    "Spanish": "¡Hola! Soy Flux, el asistente del evento ATD26. Puedo ayudarte con la agenda, sesiones, ponentes, "
               "expositores, temáticas y lugares del evento. ¿Qué te gustaría saber?",
    "Italian": "Ciao! Sono Flux, l'assistente dell'evento ATD26. Posso aiutarti con agenda, sessioni, relatori, "
               "espositori, percorsi e luoghi dell'evento. Cosa vuoi sapere?",
}

_GREETING_WORDS = {
    "Portuguese": ("oi", "olá", "ola", "oie", "bom dia", "boa tarde", "boa noite", "e aí", "e ai", "tudo bem", "oi tudo bem", "olá tudo bem"),
    "English": ("hi", "hello", "hey", "hi there", "hello there", "good morning", "good afternoon", "good evening"),
    "Spanish": ("hola", "buenas", "buenos días", "buenos dias", "buenas tardes", "buenas noches", "qué tal", "que tal"),
    "Italian": ("ciao", "salve", "buongiorno", "buonasera", "buon pomeriggio"),
}
_GREETING_LOOKUP = {w: lang for lang, words in _GREETING_WORDS.items() for w in words}


def detect_greeting(message: str) -> Optional[str]:
    """Idioma do cumprimento se a mensagem for SÓ um cumprimento (ex.: "Oi!", "Hola, buenas"), senão None."""
    text = re.sub(r"[!¡?¿.,;:~\s]+", " ", (message or "").lower()).strip()
    if not text or len(text) > 30:
        return None
    if text in _GREETING_LOOKUP:
        return _GREETING_LOOKUP[text]
    # "hola buenas", "oi bom dia": todas as partes são cumprimentos do mesmo idioma
    for lang, words in _GREETING_WORDS.items():
        rest = text
        for w in sorted(words, key=len, reverse=True):
            rest = re.sub(rf"\b{re.escape(w)}\b", " ", rest)
        if not rest.strip() and rest != text:
            return lang
    return None


# Instrução da persona copiada como resposta ("Diga ola e siga para informar com o que voce pode ajudar").
_COPIED_INSTRUCTION_RE = re.compile(r"diga\s+ol[aá]|siga\s+para\s+informar|com\s+o\s+que\s+voc[eê]\s+pode\s+ajudar", re.IGNORECASE)

_TODAY_CLAUSE_RE = re.compile(
    r"^\s*[*_]*(?:Considerando\s+(?:que\s+)?(?:hoje|hoy|oggi)|Considering\s+(?:that\s+)?today)\b[^,:;\n]*?"
    r"(?:,\s*\d{4})?[*_]*(?:[,:;]|\.(?=\s))\s*",
    re.IGNORECASE,
)

# Rótulos das linhas da agenda ("Local: ...", "Trilha: ...") copiados para dentro das células.
_CELL_LABEL_RE = re.compile(r"(?<=\|) *(?:Local|Palestrantes|Trilha|Tipo|Descrição|Keynote speaker|Título): *")

# Fechos genéricos que a persona proíbe (o gemma3 às vezes acrescenta mesmo assim).
_GENERIC_CLOSING_RE = re.compile(
    r"\n+\s*(?:Espero\s+(?:que\s+)?(?:ter\s+ajudado|isso|essa|esta|que\s+esta|que\s+essa)|I\s+hope\s+this|Hope\s+this|"
    r"Espero\s+que\s+(?:esta|esto)|Spero\s+che|Se\s+precisar\s+de\s+mais|If\s+you\s+need\s+anything\s+else|"
    r"Si\s+necesitas\s+algo\s+m[aá]s|Se\s+hai\s+bisogno|"
    r"Para\s+mais\s+(?:informa[çc][õo]es|detalhes)|Voc[êe]\s+pode\s+(?:consultar|encontrar|verificar|conferir)|"
    r"Consulte\s+a\s+programa[çc][ãa]o|For\s+more\s+details|Para\s+m[aá]s\s+detalles|Per\s+maggiori\s+dettagli|"
    r"For\s+more\s+information|You\s+can\s+(?:check|find|consult|visit)|"
    r"Para\s+m[aá]s\s+informaci[óo]n|Puedes\s+(?:consultar|encontrar|verificar)|"
    r"Per\s+maggiori\s+informazioni|Puoi\s+(?:consultare|trovare|verificare))[^\n]*\s*$",
    re.IGNORECASE,
)


_ON_DATE = {"Portuguese": "Em", "English": "On", "Spanish": "El", "Italian": "Il"}

_OFF_SCOPE_LEAD_RE = re.compile(
    r"^\s*(?:Meu\s+foco|My\s+focus|Mi\s+enfoque|Il\s+mio\s+focus)[^\n]*\n+", re.IGNORECASE
)


def apply_event_guards(text: str, language: str, date_info: Optional[dict]) -> str:
    """Correções determinísticas do que o gemma3 erra mesmo com as regras no prompt."""
    if _COPIED_INSTRUCTION_RE.search(text):
        return GREETINGS.get(language, GREETINGS["Portuguese"])

    # Antes da regra de data, que só olha o começo do texto.
    # Frase de "fora do escopo" seguida de uma resposta de verdade (tabela): sobra a resposta.
    if "|---" in text or "| ---" in text:
        text = _OFF_SCOPE_LEAD_RE.sub("", text, count=1)

    # "Considerando hoje como ..." só cabe em pergunta com data relativa (hoje/amanhã...).
    if not (date_info and date_info.get("relative")):
        m = _TODAY_CLAUSE_RE.match(text)
        if m:
            rest = text[m.end():]
            if date_info:  # data explícita: troca por "Em 18/05/2026, ..."
                from datetime import date
                try:
                    asked = _format_date(language, date(date.today().year, date_info["month"], date_info["day"]))
                    text = f"{_ON_DATE.get(language, 'Em')} {asked}, {rest}"
                except ValueError:
                    text = rest[:1].upper() + rest[1:]
            else:
                text = rest[:1].upper() + rest[1:]

    # Marcador de campo ausente no idioma errado (vem das tabelas de exemplo da persona) e "-" dos dados.
    lang = EVENT_LANGUAGES.get(language)
    if lang:
        for other_name, other in EVENT_LANGUAGES.items():
            if other_name != language:
                text = text.replace(other["missing"], lang["missing"])
        text = re.sub(r"(?m)(?<=\|) *- *(?=\|)", f" {lang['missing']} ", text)
    text = _CELL_LABEL_RE.sub(" ", text)

    return _GENERIC_CLOSING_RE.sub("", text).strip()


def normalize_event_response(text: str) -> str:
    """Limpeza leve que preserva tabelas markdown e as frases de fallback da persona."""
    cleaned = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL | re.IGNORECASE)

    # Citação de fonte (entre parênteses/colchetes ou linha inteira). Não mexe em
    # células de tabela como "Open Source: ...".
    cleaned = re.sub(
        r"[\(\[]\s*(?:Fonte|Fontes|Source|Sources|Fuente|Fonti)\s*[:\-–][^)\]\n]*[\)\]]",
        "",
        cleaned,
        flags=re.IGNORECASE,
    )
    cleaned = re.sub(
        r"^\s*(?:Fonte|Fontes|Source|Sources|Fuente|Fonti)\s*:.*$",
        "",
        cleaned,
        flags=re.IGNORECASE | re.MULTILINE,
    )

    # Frase proibida pela persona.
    cleaned = re.sub(
        r"d[úu]vidas\s+com\s+base\s+(?:n[oa]s?\s+)?conte[úu]dos?\s+dispon[íi]ve(?:l|is)",
        "dúvidas sobre o evento",
        cleaned,
        flags=re.IGNORECASE,
    )

    cleaned = re.sub(r"[ \t]+\n", "\n", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip() or text.strip()


def get_chat_options(agent: dict):
    """
    Configuração do modelo.
    Para PAP, reduzimos criatividade e aumentamos contexto para melhorar precisão RAG.
    """
    if is_pap_agent(agent):
        return {
            "num_ctx": 4096,
            "num_predict": 240,
            "temperature": 0.35,
            "top_p": 0.9,
            "top_k": 40,
            "repeat_penalty": 1.2,
            "stop": ["User:", "###", "\n\nUser:", "\n\nHuman:"]
        }

    return {
        "num_ctx": 4096,
        "num_predict": 350,
        "temperature": agent.get("temperature", 0.5),
        "top_p": 0.92,
        "top_k": 40,
        "repeat_penalty": 1.2,
        "stop": ["User:", "###", "\n\nUser:", "\n\nHuman:"]
    }


# =========================
# Ambiente e configuração
# =========================

BASE_DIR = Path(__file__).resolve().parents[1]
STATIC_DIR = BASE_DIR / "static"
STATIC_DIR.mkdir(exist_ok=True)

load_dotenv(BASE_DIR / ".env")

AGENTS_CONFIG_FILE = Path(os.getenv("AGENTS_CONFIG_FILE", BASE_DIR / "agents_config.json"))
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/chat")
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*")

API_DESCRIPTION = """
Assistente do evento **ATD26**: agenda, sessões, palestrantes, participantes, trilhas e expositores.

* **Texto**: `POST /chat` com `{"message": "..."}`.
* **Voz**: `POST /voice-chat` (multipart) com o arquivo de áudio; devolve JSON ou áudio WAV.
* Responde no idioma da pergunta (português, inglês, espanhol ou italiano).
* No texto, listas (agenda, sessões, expositores...) vêm em **tabela markdown**: o front deve renderizar markdown.
* Sem estado: para continuidade, envie `history` com os turnos anteriores.

Documentação completa: `agentes-first/chatbot/API_FLUX.md` no repositório.
"""

OPENAPI_TAGS = [
    {"name": "chat", "description": "Perguntas ao agente Flux por texto ou voz."},
    {"name": "status", "description": "Saúde da API e agentes disponíveis."},
    {"name": "legado", "description": "Rotas herdadas da API IVIBE; não fazem parte do contrato do Flux."},
]

app = FastAPI(
    title="Flux API",
    description=API_DESCRIPTION,
    version="2.0.0",
    openapi_tags=OPENAPI_TAGS,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=parse_cors_origins(CORS_ORIGINS),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    # Sem isso o navegador esconde do front (em outro domínio) os headers da resposta
    # em áudio do /voice-chat, que trazem a transcrição e o texto da resposta.
    expose_headers=[
        "X-Transcription", "X-Transcription-B64", "X-Reply-B64", "X-Language",
        "X-Agent-Name", "X-Agent-Id", "X-Response-Time",
    ],
)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

with open(AGENTS_CONFIG_FILE, "r", encoding="utf-8") as f:
    AGENTS_CONFIG = json.load(f)

PERSONA = (BASE_DIR / "prompts" / "persona.txt").read_text(encoding="utf-8")


# =========================
# Analytics
# =========================

def save_analytics(agent_id: str, agent_name: str, message: str, response: str, response_time: float):
    """
    Salva estatísticas simples de uso.
    """
    from datetime import datetime
    import threading

    def save():
        try:
            analytics_file = BASE_DIR / "analytics.json"

            if analytics_file.exists():
                data = json.loads(analytics_file.read_text(encoding="utf-8"))
            else:
                data = {
                    "conversations": [],
                    "summary": {
                        "total_conversations": 0,
                        "messages_today": 0,
                        "avg_response_time": 0.0,
                        "success_rate": 100.0
                    },
                    "agents": {}
                }

            tokens = len(message + response) // 4

            conversation = {
                "timestamp": datetime.now().isoformat(),
                "agent_id": agent_id,
                "agent_name": agent_name,
                "message": message[:100],
                "response_time": response_time,
                "tokens": tokens
            }

            data.setdefault("conversations", []).append(conversation)

            if len(data["conversations"]) > 1000:
                data["conversations"] = data["conversations"][-1000:]

            data.setdefault("summary", {})
            data["summary"]["total_conversations"] = len(data["conversations"])

            today = datetime.now().date()
            data["summary"]["messages_today"] = sum(
                1 for c in data["conversations"]
                if datetime.fromisoformat(c["timestamp"]).date() == today
            )

            response_times = [c["response_time"] for c in data["conversations"][-100:]]
            data["summary"]["avg_response_time"] = round(
                sum(response_times) / len(response_times), 2
            ) if response_times else 0.0

            data.setdefault("agents", {})

            if agent_id not in data["agents"]:
                data["agents"][agent_id] = {
                    "total_messages": 0,
                    "today_messages": 0,
                    "avg_response_time": 0.0,
                    "total_tokens": 0
                }

            agent_data = data["agents"][agent_id]
            agent_data["total_messages"] += 1
            agent_data["total_tokens"] += tokens

            agent_messages_today = sum(
                1 for c in data["conversations"]
                if c["agent_id"] == agent_id and datetime.fromisoformat(c["timestamp"]).date() == today
            )

            agent_data["today_messages"] = agent_messages_today

            agent_times = [
                c["response_time"]
                for c in data["conversations"][-100:]
                if c["agent_id"] == agent_id
            ]

            agent_data["avg_response_time"] = round(
                sum(agent_times) / len(agent_times), 2
            ) if agent_times else 0.0

            analytics_file.write_text(
                json.dumps(data, indent=2, ensure_ascii=False, default=str),
                encoding="utf-8"
            )

        except Exception as e:
            logger.error(f"Erro ao salvar analytics: {e}")

    threading.Thread(target=save, daemon=True).start()


# =========================
# Schemas
# =========================

DEFAULT_AGENT_ID = os.getenv("DEFAULT_AGENT_ID", "flux")

# Quantas mensagens do histórico (user+assistant) são reenviadas ao modelo (mesmo valor da API da Claro).
MAX_HISTORY_MESSAGES = 8

LANGUAGE_CODES = {"Portuguese": "pt", "English": "en", "Spanish": "es", "Italian": "it", "Chinese": "zh"}
LANGUAGE_NAMES = {code: name for name, code in LANGUAGE_CODES.items()}


class HistoryItem(BaseModel):
    role: str = Field(..., description='"user" ou "assistant"', examples=["user"])
    content: str = Field(..., description="Texto do turno", examples=["Quais sessões sobre IA existem?"])


class ChatRequest(BaseModel):
    message: str = Field(..., description="Pergunta do usuário, em qualquer idioma suportado.",
                         examples=["Qual a agenda do dia 18 de maio de manhã?"])
    agent_id: str = Field(DEFAULT_AGENT_ID, description='Agente. Hoje só existe "flux" (padrão).', examples=["flux"])
    history: Optional[List[HistoryItem]] = Field(
        default=None,
        description=f"Turnos anteriores, do mais antigo ao mais recente. Só os últimos {MAX_HISTORY_MESSAGES} são usados.",
    )

    # Campos herdados do agente PAP (não usados pelo Flux).
    establishmentId: Optional[str] = Field(default=None, json_schema_extra={"deprecated": True})
    establishmentName: Optional[str] = Field(default=None, json_schema_extra={"deprecated": True})
    segment: Optional[str] = Field(default=None, json_schema_extra={"deprecated": True})
    score: Optional[float] = Field(default=None, json_schema_extra={"deprecated": True})
    temperature: Optional[str] = Field(default=None, json_schema_extra={"deprecated": True})
    contactStatus: Optional[str] = Field(default=None, json_schema_extra={"deprecated": True})
    lastInteraction: Optional[str] = Field(default=None, json_schema_extra={"deprecated": True})


class ChatResponse(BaseModel):
    reply: str = Field(..., description="Resposta em markdown (pode conter tabela).")
    agent_name: str = Field(..., examples=["Flux"])
    agent_id: str = Field(..., examples=["flux"])
    language: Optional[str] = Field(default=None, description="Idioma da resposta: pt, en, es ou it.", examples=["pt"])


def _sanitize_history(raw_history) -> list:
    """Valida e trunca o histórico recebido do cliente antes de reenviar ao Ollama."""
    sanitized = []
    for item in (raw_history or [])[-MAX_HISTORY_MESSAGES:]:
        if isinstance(item, BaseModel):
            item = item.model_dump()
        if not isinstance(item, dict):
            continue
        role, content = item.get("role"), item.get("content")
        if role in ("user", "assistant") and isinstance(content, str) and content.strip():
            sanitized.append({"role": role, "content": content})
    return sanitized


def carry_date_from_history(query: str, history) -> str:
    """Continuação sem data ("E à tarde?") depois de uma pergunta com data: busca com a data anterior.

    Só olha a pergunta anterior do usuário. A data entra no formato numérico (18/05), que o
    retriever entende em qualquer idioma.
    """
    if not history or parse_query_date(query):
        return query
    for item in reversed(_sanitize_history(history)):
        if item["role"] == "user":
            parsed = parse_query_date(item["content"])
            if parsed:
                return f"{query} ({parsed[1]:02d}/{parsed[0]:02d})"
            break
    return query


# =========================
# Chat endpoint
# =========================

def generate_reply(req: ChatRequest, voice: bool = False, language: Optional[str] = None,
                   source: str = "text") -> ChatResponse:
    """
    RAG + LLM para uma pergunta. Usado pelo /chat e pelo /voice-chat.

    voice: a resposta vai virar áudio (sem tabela, mais curta).
    language: idioma já conhecido (ex.: detectado pelo Whisper); senão detecta pelo texto.
    """
    if req.agent_id not in AGENTS_CONFIG["agents"]:
        available = list(AGENTS_CONFIG["agents"].keys())
        raise HTTPException(
            status_code=400,
            detail=f"Agente '{req.agent_id}' não encontrado. Disponíveis: {available}"
        )

    agent = AGENTS_CONFIG["agents"][req.agent_id]

    logger.info(f"[{req.agent_id}] Recebida mensagem ({source}{', resposta falada' if voice else ''}): {req.message}")

    # Só um cumprimento: resposta fixa, sem RAG nem LLM (o gemma3 inventava o nome do evento
    # a partir de trechos aleatórios ou copiava a instrução do exemplo da persona).
    if is_event_agent(agent):
        greeting_language = detect_greeting(req.message)
        if greeting_language:
            return ChatResponse(
                reply=GREETINGS[greeting_language],
                agent_name=agent["name"],
                agent_id=req.agent_id,
                language=LANGUAGE_CODES.get(greeting_language),
            )

    import time
    start_time = time.time()

    structured_context = build_structured_context(req)
    rag_query = build_rag_query(req)
    if is_event_agent(agent):
        rag_query = carry_date_from_history(rag_query, req.history)

    rag_start = time.time()

    try:
        logger.info(f"[{req.agent_id}] Recuperando contexto via RAG...")

        context = retrieve_context_multi(
            query=rag_query,
            vectorstore_path=agent["vectorstore_path"]
        )

        rag_time = round(time.time() - rag_start, 2)
        logger.info(f"[{req.agent_id}] Contexto recuperado: {len(context)} caracteres em {rag_time}s")

    except Exception as e:
        logger.error(f"[{req.agent_id}] Erro ao recuperar contexto: {e}")
        context = ""
        rag_time = round(time.time() - rag_start, 2)

    persona_start = time.time()
    persona_path = BASE_DIR / agent["persona_file"]

    try:
        persona = persona_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        logger.warning(f"[{req.agent_id}] Persona não encontrada, usando padrão")
        persona = PERSONA

    persona_time = round(time.time() - persona_start, 2)
    logger.info(f"[{req.agent_id}] Persona carregada em {persona_time}s")

    response_language = language or detect_message_language(req.message)
    language_guard = get_language_guard(response_language)

    has_context = bool(context)
    context_block = context if has_context else "[sem trechos relacionados]"

    listing_info = get_listing_total(req.message)
    if is_event_agent(agent):
        # O modo event monta o próprio bloco; listing_total_hint não é usado.
        listing_total_hint = ""
    elif listing_info:
        kind, total = listing_info
        listing_total_hint = (
            f"O ATD26 tem aproximadamente {total} {kind} no total. Você está vendo só os primeiros itens. "
            f"Ao terminar a lista, escreva uma frase natural informando esse total — por exemplo: "
            f"'Além destes, o ATD26 conta com cerca de {total} {kind} no total.' NUNCA termine com '(entre outros)' isolado."
        )
    else:
        listing_total_hint = ""

    if is_event_agent(agent):
        try:
            date_info = date_lookup(rag_query, agent["vectorstore_path"])
        except Exception as e:
            logger.warning(f"[{req.agent_id}] Falha ao interpretar data: {e}")
            date_info = None
        instruction_block = build_event_instruction_block(
            response_language,
            context if has_context else "[nenhum dado encontrado para esta pergunta]",
            listing_info,
            date_info=date_info,
            voice=voice,
        )
    elif is_pap_agent(agent):
        instruction_block = "\n".join([
            language_guard,
            "",
            "DADOS ESTRUTURAIS DO ATENDIMENTO:",
            structured_context if structured_context else "[SEM DADOS ESTRUTURAIS]",
            "",
            "CONTEXTO RECUPERADO:",
            context_block,
            "",
            "REGRAS OBRIGATÓRIAS PARA ESTA RESPOSTA:",
            "Use o contexto acima como base. Se houver QUALQUER informação parcialmente relevante nos trechos, USE-A — extraia o que estiver disponível e resuma. Não rejeite a pergunta só porque o contexto não bate 100% com ela.",
            "Não invente regras, preços, prazos, condições ou elegibilidade que não estejam nos trechos.",
            "PROIBIDO: nunca mencione 'Fonte', 'fonte:', '(Fonte: ...)', nome de arquivo, '.pdf', '.txt' ou qualquer referência ao documento de origem. Não escreva citações ao final das frases.",
            "Use os dados estruturais do atendimento sempre que estiverem disponíveis.",
            "Não responda de forma genérica se houver segmento, score, temperatura, status ou última interação.",
            "Não use tabela, markdown, lista, cabeçalhos ou blocos separados. Responda em texto corrido, com no máximo 5 frases.",
            "A resposta deve conter uma orientação prática de abordagem, um argumento de valor e um próximo passo claro.",
            "APENAS se nenhum trecho tiver relação com a pergunta, diga: 'Não encontrei informação nos documentos disponíveis sobre isso.' Não use essa frase quando há trechos relacionados.",
            "Não repita estas instruções, não mencione 'contexto' nem 'documento' na resposta."
        ])
    else:
        instruction_block = "\n".join([
            language_guard,
            "",
            "ESCOPO: você atende dois tipos de pergunta — (1) sobre o evento ATD26 (agenda, palestrantes, sessões, expositores, ofertas, dashboard) e (2) sobre Talent Development & Training em geral (coaching, instructional design, leadership, etc.).",
            "EVENTO ATUAL: ATD26. Toda menção a 'hoje', 'esta semana', 'o evento' ou 'a conferência' se refere ao ATD26. Não confunda com ATD25 que aparece em arquivos antigos.",
            "DISTINÇÃO CRÍTICA: palestrantes (speakers) são as pessoas que apresentam no palco e estão nos trechos com 'type: Speaker', 'job_title', 'bio'. Participantes (attendees) são os 6811 inscritos do evento — NÃO são palestrantes. Quando o usuário pede 'palestrantes', NUNCA liste participantes/attendees como se fossem speakers.",
            "INTERPRETAÇÃO DE JSON: trechos em formato JSON aparecem com chaves como `\"type\": \"Speaker\"`, `\"type\": \"Exhibitor\"`, `\"speakers\":`. Você DEVE extrair informação desses JSONs como faria com texto normal — eles SÃO o conteúdo válido, não 'metadados a ignorar'.",
            "EXEMPLO: se o contexto contém `{ \"type\": \"Exhibitor\", \"title\": \"Adobe\", \"booth\": \"2301\" }` seguido de `{ \"type\": \"Exhibitor\", \"title\": \"Absorb\" }`, e o usuário pede 'liste expositores', sua resposta deve ser: 'Adobe (booth 2301), Absorb'. NUNCA responda 'não encontrei expositores' se há entradas com `\"type\": \"Exhibitor\"` no contexto.",
            "Quando o usuário pedir 'liste palestrantes', extraia o valor de `name` de cada entrada com `\"type\": \"Speaker\"`. Quando pedir 'liste expositores', extraia o valor de `title` de cada entrada com `\"type\": \"Exhibitor\"`.",
            "PARA LISTAGENS: liste TODOS os itens disponíveis (15-25 nomes). Cada item DEVE estar em LINHA SEPARADA — coloque uma quebra de linha real (`\\n`) ENTRE cada item, NUNCA junte items com vírgulas em um único parágrafo. Use marcador no início de cada linha: `• ` ou `1. `, `2. `, etc.",
            "FORMATO de cada item: para palestrantes use 'Nome — cargo na organização', para expositores use 'Nome — categoria, booth XXXX' e descrição curta entre parênteses se houver. Exemplos (cada linha é UMA linha real):",
            "1. Amy C. Edmondson — Professora de Liderança na Harvard Business School",
            "2. Charles Achampong — Executive in Residence na Capacity Canada",
            "Nunca diga apenas o nome solto e nunca enfileire items separados só por vírgula.",
            "HORÁRIOS: quando o JSON tiver campos 'start' / 'end' em ISO 8601 (ex.: '2026-05-17T08:00:00-07:00'), converta para formato legível em português: '17/05 das 08:00 às 09:30'. Sempre inclua o horário quando o usuário perguntar sobre agenda, sessão ou 'que horas'. O fuso é Horário do Pacífico (PT, Los Angeles); pode informar apenas 'PT' ou omitir o fuso.",
            listing_total_hint,
            "",
            "CONTEXTO RECUPERADO:",
            context_block,
            "",
            "REGRAS OBRIGATÓRIAS:",
            "APENAS USE O IDIOMA DA MENSAGEM QUE RECEBEU DO USUÁRIO. Se a mensagem está em português, responda em português. Se está em inglês, responda em inglês. Se está em espanhol, responda em espanhol. Se está em chinês, responda em chinês. NUNCA misture idiomas na resposta.",
            "O contexto acima é sua principal fonte. Se houver QUALQUER informação relacionada à pergunta nos trechos, EXTRAIA E RESPONDA com o que encontrar.",
            "Quando a pergunta pede lista (palestrantes, sessões, expositores), liste TODOS os nomes/itens reais que aparecem nos trechos.",
            "Quando a pergunta é sobre tema de T&D em geral (sem mencionar o evento), resuma o conteúdo relevante dos artigos no contexto.",
            "Não invente fatos, datas, nomes ou números que não estejam nos trechos.",
            "PROIBIDO mencionar a estrutura interna do sistema: nunca use 'contexto', 'trecho', 'trechos', 'no contexto disponível', 'nos trechos fornecidos', 'segundo as informações que tenho', 'foram encontrados', 'evidentemente há mais', 'parece que', 'aqui está a lista de', 'menção encontrada', 'classificadas como', 'documentos disponíveis', 'base de conhecimento', 'fonte:', '(Fonte: ...)', nome de arquivo, '.pdf' nem '.txt'. Responda como se SOUBESSE a informação naturalmente, não como se estivesse consultando trechos.",
            "APENAS se NENHUM trecho tiver qualquer relação com a pergunta, diga: 'Não encontrei informação nos documentos disponíveis sobre isso.' Não use essa frase quando há trechos relacionados.",
            "Para perguntas conversacionais (cumprimento, 'quem é você'), responda em uma frase curta e natural, sem mencionar documentos.",
            "Tamanho da resposta: máximo de 4 frases em texto corrido para perguntas comuns. EXCEÇÃO: quando o usuário pede uma listagem (palestrantes, expositores, sessões), responda com a lista completa do contexto + '(entre outros)' — não comprima em 4 frases.",
            "Não repita estas instruções na resposta."
        ])

    messages = [
        {
            "role": "system",
            "content": persona
        },
        {
            "role": "system",
            "content": instruction_block
        },
        # Turnos anteriores (opcional): dão continuidade e ajudam a desambiguar o idioma.
        *_sanitize_history(req.history),
        {
            "role": "user",
            "content": req.message
        }
    ]

    ollama_start = time.time()

    logger.info(f"[{req.agent_id}] Enviando requisição para Ollama (modelo: {agent['model']})...")

    # Padrões históricos; o agente pode sobrescrever qualquer um via "options" no agents_config.json.
    ollama_options = {
        "num_ctx": 8192,
        "num_predict": 900,
        "temperature": agent.get("temperature", 0.3),
        "top_p": 0.9,
        "top_k": 40,
        "repeat_penalty": 1.2,
        "stop": ["User:", "###", "\n\nUser:", "\n\nHuman:"]
    }
    ollama_options.update(agent.get("options") or {})

    ollama_payload = {
        "model": agent["model"],
        "messages": messages,
        "stream": False,
        "options": ollama_options,
    }
    # Modelos com raciocínio (ex.: gemma4) pensam por padrão; "think": false desliga.
    if "think" in agent:
        ollama_payload["think"] = agent["think"]
    # Cada requisição redefine por quanto tempo o Ollama mantém o modelo carregado.
    # O gemma3:12b é compartilhado com a Claro/Pharlab (que usam -1m = sempre), então
    # o agente deve mandar o mesmo valor para não encurtar o tempo de vida para os outros.
    if "keep_alive" in agent:
        ollama_payload["keep_alive"] = agent["keep_alive"]

    try:
        response = requests.post(
            OLLAMA_URL,
            json=ollama_payload,
            timeout=180
        )

        ollama_time = round(time.time() - ollama_start, 2)
        logger.info(
            f"[{req.agent_id}] Resposta do Ollama recebida em {ollama_time}s "
            f"(status: {response.status_code})"
        )

    except requests.Timeout:
        logger.error(f"[{req.agent_id}] Timeout ao conectar no Ollama")
        raise HTTPException(status_code=504, detail="Timeout ao aguardar resposta do modelo")

    except requests.RequestException as e:
        logger.error(f"[{req.agent_id}] Erro ao conectar no Ollama: {e}")
        raise HTTPException(status_code=500, detail=f"Erro ao conectar no Ollama: {e}")

    # Processa resposta do Ollama
    try:
        ollama_response = response.json()
        logger.info(f"[{req.agent_id}] Resposta JSON parseada com sucesso")

    except ValueError:
        logger.error(f"[{req.agent_id}] Resposta do Ollama não é JSON válido")
        raise HTTPException(status_code=500, detail="Resposta inválida do Ollama, não é JSON")

    if "message" not in ollama_response:
        logger.error(f"[{req.agent_id}] Resposta sem campo 'message': {ollama_response}")
        raise HTTPException(status_code=500, detail=str(ollama_response))

    raw_output = ollama_response["message"]["content"]
    if is_event_agent(agent) and not voice:
        output = apply_event_guards(normalize_event_response(raw_output), response_language, date_info)
    elif is_event_agent(agent):
        # Voz: além da limpeza leve, tira qualquer tabela/markdown que o modelo tenha
        # gerado mesmo com a regra de resposta falada.
        output = apply_event_guards(normalize_event_response(raw_output), response_language, date_info)
        output = re.sub(r"^\s*\|?\s*:?-{3,}.*$", "", output, flags=re.MULTILINE)
        output = re.sub(r"^\s*\|(.+)\|\s*$", lambda m: ", ".join(c.strip() for c in m.group(1).split("|") if c.strip()) + ".",
                        output, flags=re.MULTILINE)
        output = re.sub(r"\n{2,}", "\n", output).strip()
    else:
        output = normalize_response_text(raw_output)

    total_time = round(time.time() - start_time, 2)

    logger.info(f"[{req.agent_id}] Resposta gerada com sucesso ({len(output)} caracteres)")
    logger.info(
        f"[{req.agent_id}] TEMPO TOTAL: {total_time}s "
        f"(RAG: {rag_time}s, Ollama: {ollama_time}s)"
    )

    # Salvar analytics
    try:
        save_analytics(
            req.agent_id,
            agent["name"],
            req.message,
            output,
            total_time
        )

    except Exception as e:
        logger.warning(f"Erro ao salvar analytics: {e}")

    return ChatResponse(
        reply=output.strip(),
        agent_name=agent["name"],
        agent_id=req.agent_id,
        language=LANGUAGE_CODES.get(response_language),
    )


@app.post("/chat", response_model=ChatResponse, tags=["chat"], summary="Pergunta por texto")
def chat(req: ChatRequest):
    """
    Envia uma pergunta em texto ao agente e recebe a resposta.

    A resposta segue o idioma da pergunta. Perguntas sobre agenda, sessões, palestrantes,
    expositores etc. vêm com **tabela markdown**.
    """
    return generate_reply(req)


# =========================
# Voz (/voice-chat)
# =========================

import tempfile
import base64
from fastapi import UploadFile, File, Form
from fastapi.responses import JSONResponse, Response
from fastapi.concurrency import run_in_threadpool

from api import flux_voice


@app.on_event("startup")
def _warmup_stt():
    # Whisper roda na CPU (não disputa VRAM com o Ollama); carregar no início evita
    # ~2s a mais na primeira pergunta por voz. O XTTS só carrega quando pedem áudio.
    import threading
    threading.Thread(target=flux_voice.warmup_stt, daemon=True).start()


@app.post(
    "/voice-chat",
    tags=["chat"],
    summary="Pergunta por voz",
    responses={
        200: {
            "description": "JSON (padrão) ou, com `return_audio=true`, áudio WAV da resposta falada.",
            "content": {
                "application/json": {"example": {
                    "transcription": "Quais sessões sobre IA existem?",
                    "reply": "Encontrei as seguintes sessões...\n\n| Sessão | Horário | Local | Trilha/Categoria |\n|---|---|---|---|\n| ... |",
                    "agent_name": "Flux", "agent_id": "flux", "language": "pt", "response_time": 6.2,
                }},
                "audio/wav": {},
            },
        },
        422: {"description": "Nenhuma fala reconhecida no áudio."},
    },
)
async def voice_chat(
    audio: UploadFile = File(..., description="Áudio da pergunta (WAV, MP3, OGG, WEBM, M4A...)."),
    agent_id: str = Form(DEFAULT_AGENT_ID, description='Agente. Hoje só existe "flux".'),
    return_audio: str = Form("false", description='"true" devolve WAV com a resposta falada; "false" devolve JSON.'),
    history: str = Form("[]", description='JSON com turnos anteriores: [{"role": "user"|"assistant", "content": "..."}]'),
):
    """
    Mesmo contrato do `/voice-chat` da API da Claro: transcreve o áudio (Whisper), responde
    com o agente e, se `return_audio=true`, devolve a resposta falada (Coqui XTTS v2).

    * O idioma é detectado no áudio (pt, en, es ou it) e a resposta sai nesse idioma.
    * `return_audio=false`: JSON com `transcription` e `reply` (texto normal, com tabelas).
    * `return_audio=true`: WAV. A resposta é gerada para fala (sem tabela, até ~5 frases);
      o texto vem nos headers `X-Reply-B64` e `X-Transcription-B64` (UTF-8 em base64).
    """
    import time
    start_time = time.time()

    if agent_id not in AGENTS_CONFIG["agents"]:
        available = list(AGENTS_CONFIG["agents"].keys())
        raise HTTPException(status_code=400, detail=f"Agente '{agent_id}' não encontrado. Disponíveis: {available}")
    agent = AGENTS_CONFIG["agents"][agent_id]
    want_audio = str(return_audio).strip().lower() == "true"

    try:
        parsed_history = json.loads(history) if history else []
    except (json.JSONDecodeError, TypeError):
        parsed_history = []

    suffix = Path(audio.filename or "audio.wav").suffix or ".wav"
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            temp_path = tmp.name
            tmp.write(await audio.read())

        stage = time.time()
        transcription, lang_code = await run_in_threadpool(flux_voice.transcribe, temp_path)
        logger.info(f"[{agent_id}] Transcrição ({time.time() - stage:.1f}s, {lang_code}): {transcription}")
        if not transcription.strip():
            raise HTTPException(status_code=422, detail="Não foi possível entender o áudio (nenhuma fala detectada).")

        req = ChatRequest(message=transcription, agent_id=agent_id, history=_sanitize_history(parsed_history))
        stage = time.time()
        result = await run_in_threadpool(
            generate_reply, req, want_audio, LANGUAGE_NAMES.get(lang_code), "voice"
        )
        logger.info(f"[{agent_id}] RAG+LLM: {time.time() - stage:.1f}s")
        language = result.language or lang_code

        if want_audio:
            try:
                stage = time.time()
                wav = await run_in_threadpool(flux_voice.synthesize, result.reply, language)
                response_time = round(time.time() - start_time, 2)
                logger.info(f"[{agent_id}] TTS: {time.time() - stage:.1f}s (total {response_time}s)")
                return Response(
                    content=wav,
                    media_type="audio/wav",
                    headers={
                        "X-Transcription": transcription[:200].encode("ascii", "replace").decode("ascii"),
                        "X-Transcription-B64": base64.b64encode(transcription.encode("utf-8")).decode("ascii"),
                        "X-Reply-B64": base64.b64encode(result.reply.encode("utf-8")).decode("ascii"),
                        "X-Language": language or "",
                        "X-Agent-Name": agent["name"],
                        "X-Agent-Id": agent_id,
                        "X-Response-Time": str(response_time),
                        "Content-Disposition": 'inline; filename="response.wav"',
                    },
                )
            except Exception as e:
                logger.error(f"[{agent_id}] Erro no TTS, devolvendo JSON: {e}")
                return JSONResponse({
                    "transcription": transcription, "reply": result.reply, "agent_name": agent["name"],
                    "agent_id": agent_id, "language": language,
                    "response_time": round(time.time() - start_time, 2), "audio_error": str(e),
                })

        return JSONResponse({
            "transcription": transcription, "reply": result.reply, "agent_name": agent["name"],
            "agent_id": agent_id, "language": language, "response_time": round(time.time() - start_time, 2),
        })

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[{agent_id}] Erro ao processar áudio: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if temp_path and os.path.exists(temp_path):
            try:
                os.unlink(temp_path)
            except OSError:
                pass


@app.get("/agents", tags=["status"], summary="Agentes disponíveis")
def list_agents():
    """
    Lista todos os agentes disponíveis.
    
    Returns:
        dict: Dicionário com informações de cada agente
    """
    return {
        "agents": {
            agent_id: {
                "name": config["name"],
                "description": config["description"],
                "model": config["model"],
                "temperature": config["temperature"]
            }
            for agent_id, config in AGENTS_CONFIG["agents"].items()
        }
    }


@app.get("/health", tags=["status"], summary="Saúde da API")
def health():
    """
    Status da API (usado pelo monitor do servidor). `voice` mostra se Whisper/XTTS já estão carregados:
    o XTTS só carrega no primeiro pedido com `return_audio=true` e é liberado após alguns minutos sem uso.
    """
    return {
        "status": "ok",
        "service": "Flux API",
        "total_agents": len(AGENTS_CONFIG["agents"]),
        "agents": list(AGENTS_CONFIG["agents"].keys()),
        "voice": flux_voice.status(),
    }


@app.get("/analytics", tags=["legado"])
def get_analytics():
    """
    Retorna estatísticas de uso dos agentes.
    """
    # Carregar dados de analytics
    analytics_file = BASE_DIR / "analytics.json"
    
    if not analytics_file.exists():
        # Criar arquivo inicial se não existir
        initial_data = {
            "conversations": [],
            "summary": {
                "total_conversations": 0,
                "messages_today": 0,
                "avg_response_time": 0.0,
                "success_rate": 100.0
            },
            "agents": {
                "wilson_borges": {
                    "total_messages": 0,
                    "today_messages": 0,
                    "avg_response_time": 0.0,
                    "total_tokens": 0
                },
                "tulio": {
                    "total_messages": 0,
                    "today_messages": 0,
                    "avg_response_time": 0.0,
                    "total_tokens": 0
                }
            }
        }
        analytics_file.write_text(json.dumps(initial_data, indent=2, ensure_ascii=False))
        return {**initial_data, "charts": get_chart_data(initial_data), "recent_conversations": []}
    
    try:
        data = json.loads(analytics_file.read_text(encoding='utf-8'))
        
        # Adicionar dados dos gráficos
        charts = get_chart_data(data)
        
        # Últimas 10 conversas
        recent = sorted(data.get("conversations", []), key=lambda x: x.get("timestamp", ""), reverse=True)[:10]
        
        return {
            **data,
            "charts": charts,
            "recent_conversations": recent
        }
    except Exception as e:
        logger.error(f"Erro ao carregar analytics: {e}")
        return {"error": str(e)}


# -------------------------
# KPI storage and diagnostics
# -------------------------
from typing import List, Optional
from pydantic import Field

KPIS_FILE = BASE_DIR / "kpis.json"
DIAGNOSTICS_FILE = BASE_DIR / "diagnostics.json"


def load_json_file(path):
    if not path.exists():
        return []
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return []


def save_json_file(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False, default=str))


class KPIIn(BaseModel):
    category: str
    name: str
    value: float
    timestamp: Optional[str] = None
    region: Optional[str] = None
    partner: Optional[str] = None
    targetValue: Optional[float] = None
    variance: Optional[float] = None


class KPIOut(KPIIn):
    id: int


class DiagnosticRequest(BaseModel):
    kpi_ids: Optional[List[int]] = Field(default=None)
    kpis: Optional[List[KPIIn]] = Field(default=None)
    region: Optional[str] = None
    partner: Optional[str] = None
    problem: Optional[str] = None
    urgency: Optional[str] = "MÉDIA"


class DiagnosticResponse(BaseModel):
    diagnosis: str
    raw: dict


@app.post("/kpis", response_model=KPIOut, tags=["legado"])
def create_kpi(kpi: KPIIn):
    items = load_json_file(KPIS_FILE)
    next_id = max((it.get("id", 0) for it in items), default=0) + 1
    obj = kpi.dict()
    obj.update({"id": next_id})
    if not obj.get("timestamp"):
        from datetime import datetime
        obj["timestamp"] = datetime.now().isoformat()
    items.append(obj)
    save_json_file(KPIS_FILE, items)
    return obj


@app.get("/kpis", tags=["legado"])
def list_kpis(category: Optional[str] = None, name: Optional[str] = None, region: Optional[str] = None):
    items = load_json_file(KPIS_FILE)
    def matches(it):
        if category and it.get("category") != category:
            return False
        if name and it.get("name") != name:
            return False
        if region and it.get("region") != region:
            return False
        return True
    return [it for it in items if matches(it)]


@app.post("/diagnostics", response_model=DiagnosticResponse, tags=["legado"])
def run_diagnostic(req: DiagnosticRequest):
    """Gerar diagnóstico automático a partir de KPIs ou dados enviados."""
    # Reunir KPIs
    kpis_list = []
    stored = load_json_file(KPIS_FILE)
    if req.kpi_ids:
        for kid in req.kpi_ids:
            found = next((x for x in stored if x.get("id") == kid), None)
            if found:
                kpis_list.append(found)
    if req.kpis:
        for k in req.kpis:
            d = k.dict()
            from datetime import datetime
            if not d.get("timestamp"):
                d["timestamp"] = datetime.now().isoformat()
            kpis_list.append(d)

    # If no KPIs, error
    if not kpis_list:
        raise HTTPException(status_code=400, detail="Nenhum KPI fornecido para diagnóstico")

    # Construir contexto resumido de KPIs
    kpi_context_lines = []
    for k in kpis_list:
        line = f"- {k.get('name')} ({k.get('category')}) | value={k.get('value')} | target={k.get('targetValue')} | region={k.get('region')} | partner={k.get('partner')} | variance={k.get('variance')}"
        kpi_context_lines.append(line)
    kpi_context = "\n".join(kpi_context_lines)

    # Preparar mensagens para o agente 'diagnostico'
    agent_conf = AGENTS_CONFIG["agents"]["diagnostico"]
    persona_path = BASE_DIR / agent_conf["persona_file"]
    try:
        persona = persona_path.read_text(encoding="utf-8")
    except Exception:
        persona = PERSONA

    user_msg = (
        f"Por favor gere um diagnóstico estruturado com base nos KPIs abaixo:\n{kpi_context}\n\n"
        f"Contexto adicional (region={req.region}, partner={req.partner}, problem={req.problem}, urgency={req.urgency})\n"
        "Siga o fluxo em diagnostico.txt e gere PLANO, MATRIZ e FOLLOW-UP 30/60/90 dias."
    )

    messages = [
        {"role": "system", "content": persona},
        {"role": "system", "content": "=== KPI CONTEXT ===\n" + kpi_context},
        {"role": "user", "content": user_msg}
    ]

    # Chamar Ollama
    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": agent_conf["model"],
                "messages": messages,
                "stream": False,
                "options": {
                    "num_ctx": 1024,
                    "num_predict": 400,
                    "temperature": agent_conf.get("temperature", 0.4),
                    "top_p": 0.92,
                    "top_k": 40,
                    "repeat_penalty": 1.2,
                    "stop": ["User:", "###", "\n\nUser:", "\n\nHuman:"]
                }
            },
            timeout=120
        )
    except requests.RequestException as e:
        logger.error(f"Erro ao chamar Ollama para diagnóstico: {e}")
        raise HTTPException(status_code=500, detail=str(e))

    try:
        ollama_response = response.json()
    except ValueError:
        raise HTTPException(status_code=500, detail="Resposta inválida do modelo de diagnóstico")

    if "message" not in ollama_response:
        raise HTTPException(status_code=500, detail="Resposta do modelo sem campo 'message'")

    output = ollama_response["message"]["content"].strip()

    # Salvar diagnóstico básico
    diags = load_json_file(DIAGNOSTICS_FILE)
    next_id = max((d.get("id", 0) for d in diags), default=0) + 1
    diag_obj = {
        "id": next_id,
        "timestamp": __import__('datetime').datetime.now().isoformat(),
        "kpis": kpis_list,
        "region": req.region,
        "partner": req.partner,
        "problem": req.problem,
        "urgency": req.urgency,
        "diagnosis": output
    }
    diags.append(diag_obj)
    save_json_file(DIAGNOSTICS_FILE, diags)

    return DiagnosticResponse(diagnosis=output, raw=ollama_response)


def get_chart_data(data):
    """Gera dados para os gráficos."""
    from datetime import datetime, timedelta
    
    # Últimos 7 dias
    today = datetime.now()
    labels = [(today - timedelta(days=i)).strftime("%d/%m") for i in range(6, -1, -1)]
    
    # Mensagens por dia e agente
    wilson_daily = [0] * 7
    tulio_daily = [0] * 7
    
    for conv in data.get("conversations", []):
        try:
            conv_date = datetime.fromisoformat(conv["timestamp"].replace("Z", "+00:00"))
            days_ago = (today - conv_date).days
            if 0 <= days_ago < 7:
                idx = 6 - days_ago
                if conv["agent_id"] == "wilson_borges":
                    wilson_daily[idx] += 1
                elif conv["agent_id"] == "tulio":
                    tulio_daily[idx] += 1
        except:
            pass
    
    # Uso por hora (hoje)
    hourly_data = [0] * 24
    for conv in data.get("conversations", []):
        try:
            conv_date = datetime.fromisoformat(conv["timestamp"].replace("Z", "+00:00"))
            if conv_date.date() == today.date():
                hourly_data[conv_date.hour] += 1
        except:
            pass
        
    return {
        "daily_messages": {
            "labels": labels,
            "wilson_borges": wilson_daily,
            "tulio": tulio_daily
        },
        "hourly_usage": {
            "labels": [f"{h:02d}:00" for h in range(24)],
            "data": hourly_data
        }
    }


@app.get("/", include_in_schema=False)
def root():
    """Redireciona para o dashboard."""
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/static/dashboard.html")
