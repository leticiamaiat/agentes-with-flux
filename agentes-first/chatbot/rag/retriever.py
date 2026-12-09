"""
Módulo de Recuperação de Contexto (RAG Retriever)

Responsabilidades:
- Conectar ao vectorstore ChromaDB
- Realizar busca semântica
- Retornar contexto ENXUTO e RELEVANTE
- Evitar overflow de contexto em modelos 7B

Modelo de embeddings: paraphrase-multilingual-MiniLM-L12-v2 (PT-BR friendly)
"""

import json
import re
from functools import lru_cache
from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer

# =========================
# Configurações
# =========================
BASE_DIR = Path(__file__).resolve().parents[1]
DB_DIR = BASE_DIR / "vectorstore" / "chroma"

COLLECTION_NAME = "knowledge"
EMBEDDING_MODEL = "paraphrase-multilingual-MiniLM-L12-v2"

MAX_CONTEXT_CHARS = 9000
MAX_DOC_CHARS = 1800
TOP_K = 6
MAX_DISTANCE = None
# Para queries de listagem (palestrantes/expositores), pegamos mais chunks via amostragem
# direta para que o LLM possa enumerar bastante itens antes do '(entre outros)'.
LISTING_SAMPLE_SIZE = 20

# Routing por sub-intenção. Cada categoria tem seus próprios arquivos.
# Atendees (6811 linhas em ATD26_Attendee_Dashboard.txt) ≠ palestrantes (510 em atd26_speakers.txt)
# — manter separados é essencial para não contaminar respostas.

SPEAKER_SOURCES = {"atd26_speakers.txt"}
SCHEDULE_SOURCES = {"atd26_sessions_agenda.txt", "atd_conference_rag.txt", "atd_knowledge_base.txt"}
EXHIBITOR_SOURCES = {"atd26_exhibitors.txt", "atd26_showspecials.txt"}
ATTENDEE_SOURCES = {"ATD26_Attendee_Dashboard.txt"}
# Keynotes (sessões gerais) não estão na agenda JSON: aparecem nas páginas da conferência.
KEYNOTE_SOURCES = {"atd_conference_rag.txt", "atd_knowledge_base.txt"}
EVENT_GENERIC_SOURCES = {
    "atd26_exhibitors.txt", "atd26_sessions_agenda.txt", "atd26_showspecials.txt",
    "atd26_speakers.txt", "atd_conference_rag.txt", "atd_knowledge_base.txt",
}

SPEAKER_KEYWORDS = (
    "palestrante", "palestrantes", "speaker", "speakers",
    "apresentador", "apresentadores",
    # ES / IT
    "ponente", "ponentes", "conferencista", "conferencistas", "orador", "oradores",
    "relatore", "relatori", "relatrice", "relatrici",
)
SCHEDULE_KEYWORDS = (
    "agenda", "schedule", "programação", "programacao",
    "sessão", "sessao", "sessões", "sessoes", "session", "sessions",
    "hoje", "today", "amanhã", "amanha", "tomorrow",
    "monday", "tuesday", "wednesday", "thursday", "friday",
    "segunda", "terça", "terca", "quarta", "quinta", "sexta",
    "dia", "day", "horário", "horario",
    "hora", "horas", "tempo", "time", "when", "que horas",
    "começa", "termina", "início", "inicio", "fim",
    "manhã", "manha", "tarde", "noite", "morning", "afternoon", "evening",
    "trilha", "trilhas", "track", "tracks",
    "palestra", "palestras", "talk", "talks", "workshop", "workshops", "apresentação", "apresentações",
    # ES / IT
    "charla", "charlas", "taller", "talleres", "intervento", "interventi",
    "sesión", "sesion", "sesiones", "sessione", "sessioni", "programma",
    "orario", "orari", "hoy", "mañana", "oggi", "domani",
    "lunes", "martes", "miércoles", "jueves", "viernes",
    "lunedì", "martedì", "mercoledì", "giovedì", "venerdì",
)
KEYNOTE_KEYWORDS = (
    "keynote", "keynotes", "mainstage", "main stage", "general session", "general sessions",
    "sessão geral", "sessões gerais", "sessao geral", "plenária", "plenaria",
    "sesión general", "sesiones generales", "sessione plenaria",
)
EXHIBITOR_KEYWORDS = (
    "expositor", "expositores", "exhibitor", "exhibitors",
    "stand", "stands", "estande", "estandes", "booth", "booths", "showspecial", "show special", "show specials",
    "patrocinador", "patrocinadores", "sponsor", "sponsors",
    # IT (ES usa "expositor(es)", já coberto)
    "espositore", "espositori", "stand espositivo",
)
ATTENDEE_KEYWORDS = (
    "participante", "participantes", "attendee", "attendees",
    "lead", "leads", "inscrito", "inscritos", "registrado", "registrados",
    "presente", "presentes",
    # ES / IT
    "asistente", "asistentes", "partecipante", "partecipanti", "iscritti",
)
EVENT_KEYWORDS = (
    "evento", "conferência", "conferencia", "conference",
    "atd26", "atd 26", "atd 2026", "dashboard",
)


def _match_any(query: str, keywords) -> bool:
    if not query:
        return False
    q = query.lower()
    return any(re.search(r"\b" + re.escape(kw) + r"\b", q) for kw in keywords)


LISTING_TOTALS = {
    "speakers": 510,
    "exhibitors": 510,
}


def get_listing_total(query: str):
    """Retorna (kind, total) se a query for de listagem conhecida, senão None."""
    if not query:
        return None
    if _match_any(query, SPEAKER_KEYWORDS) and _is_listing_query(query):
        return ("palestrantes", LISTING_TOTALS["speakers"])
    if _match_any(query, EXHIBITOR_KEYWORDS) and _is_listing_query(query):
        return ("expositores", LISTING_TOTALS["exhibitors"])
    return None


def _route_sources(query: str):
    """Retorna o conjunto de arquivos a usar como filtro, ou None para buscar em tudo.

    Sub-intenções têm prioridade sobre o filtro genérico do evento — isso evita
    que ATD26_Attendee_Dashboard.txt (lista de participantes) seja confundido com
    a lista de palestrantes (atd26_speakers.txt).
    """
    if _match_any(query, KEYNOTE_KEYWORDS):
        return KEYNOTE_SOURCES
    if _match_any(query, SPEAKER_KEYWORDS):
        return SPEAKER_SOURCES
    if _match_any(query, EXHIBITOR_KEYWORDS):
        return EXHIBITOR_SOURCES
    if _match_any(query, ATTENDEE_KEYWORDS):
        return ATTENDEE_SOURCES
    if _match_any(query, SCHEDULE_KEYWORDS):
        return SCHEDULE_SOURCES
    if _match_any(query, EVENT_KEYWORDS):
        return EVENT_GENERIC_SOURCES
    return None  # query geral de T&D — usa o corpus inteiro


model = SentenceTransformer(EMBEDDING_MODEL)

# =========================
# Função principal
# =========================
def _format_chunks(docs, metas, distances):
    """Concatena os trechos como contexto puro, sem rótulo de fonte (citação proibida)."""
    if not docs:
        return ""

    context_parts = []
    total_chars = 0

    for doc, dist in zip(docs, distances or [None] * len(docs)):
        if not doc:
            continue
        if MAX_DISTANCE is not None and dist is not None and dist > MAX_DISTANCE:
            continue

        body = doc.strip()[:MAX_DOC_CHARS]
        if total_chars + len(body) > MAX_CONTEXT_CHARS:
            break

        context_parts.append(body)
        total_chars += len(body)

    return "\n\n---\n\n".join(context_parts)


def _expand_query(query: str, sources):
    """Expande a query em PT com termos do schema/idioma dos arquivos.

    O corpus está em inglês e os JSONs têm chaves específicas (Speaker, Exhibitor,
    type, name, organization, etc). Termos PT (palestrante, expositor) não casam
    com isso semanticamente. Concatenamos termos bilíngues para melhorar o recall.
    """
    if _topic_term(query) == "AI":
        query = f"{query} AI artificial intelligence"
    if sources == SPEAKER_SOURCES:
        return f"{query} Speaker name job_title organization bio presenter keynote palestrante"
    if sources == EXHIBITOR_SOURCES:
        return f"{query} Exhibitor title description company booth sponsor categories expositor"
    if sources == ATTENDEE_SOURCES:
        return f"{query} attendee participant registered name organization session"
    if sources == SCHEDULE_SOURCES:
        return f"{query} session date time speaker agenda track keynote workshop"
    if sources == KEYNOTE_SOURCES:
        return f"{query} keynote speaker general session ATD26 conference"
    return query


LISTING_KEYWORDS = (
    "liste", "lista", "list", "todos", "todas", "quais", "quem são",
    "quem sao", "enumere", "cite", "mencione", "nomes", "names", "examples",
    "exemplos", "alguns", "principais",
    # EN / ES / IT
    "cuáles", "cuales", "quiénes", "quienes", "algunos", "algunas",
    "nombres", "quali", "chi sono", "elenca", "elenco", "alcuni", "alcune", "nomi", "tutti",
)


def _is_listing_query(query: str) -> bool:
    return _match_any(query, LISTING_KEYWORDS)


def _sample_chunks(collection, sources, k: int):
    """Pega os primeiros K chunks dos arquivos indicados, em ordem natural de inserção.

    Útil para listagens (palestrantes, expositores): busca semântica converge num único
    item; amostragem direta garante diversidade. Pega bastante chunks (LISTING_SAMPLE_SIZE)
    para o LLM poder enumerar muitos itens antes do '(entre outros)'.
    """
    sample = collection.get(
        where={"source": {"$in": sorted(sources)}},
        limit=max(k, LISTING_SAMPLE_SIZE),
        include=["documents", "metadatas"],
    )
    docs = sample.get("documents", []) or []
    metas = sample.get("metadatas", []) or []
    return {
        "documents": [docs],
        "metadatas": [metas],
        "distances": [[0.0] * len(docs)],
    }


_GENERIC_TERMS = {
    "WHAT", "WHO", "HOW", "WHY", "WHEN", "WHERE", "WHICH", "ATD", "ATD26",
    "PT", "EN", "QUEM", "QUAL", "QUAIS", "COMO", "ONDE", "PORQUE", "PT-BR",
    "API", "URL", "PDF", "TXT", "JSON",
}

_KEYWORD_STOPWORDS = {
    # PT
    "quero", "queria", "gostaria", "preciso", "posso", "pode", "deve", "devo",
    "fala", "fale", "sobre", "diga", "explique", "descreva", "mostre", "liste",
    "também", "tambem", "mais", "menos", "tudo", "nada", "muito", "pouco",
    "este", "esta", "esse", "essa", "aquele", "aquela", "estes", "essas",
    "qual", "quais", "quem", "como", "quando", "onde", "porque", "porquê",
    "obrigado", "obrigada", "olá", "ola", "tchau",
    # EN
    "what", "who", "how", "when", "where", "why", "which", "whose",
    "tell", "say", "show", "give", "make", "let", "explain", "describe",
    "find", "search", "list", "want", "need", "like", "love", "know", "think", "see",
    "would", "could", "should", "shall", "might", "must",
    "good", "more", "some", "any", "many", "much", "very", "really",
    "this", "that", "these", "those", "with", "from", "for", "and", "but",
    "about", "around", "between", "during", "through", "into", "onto", "upon",
    "training", "methodology", "method", "approach", "topic", "subject",
    "thing", "things", "stuff", "something", "anything", "everything",
    "today", "tomorrow", "please", "thanks", "thank", "hello",
    "such", "other", "another", "same", "different", "general", "specific",
    # ES
    "necesito", "quiero", "puedo", "gracias", "hola",
    # Palavras de categoria/pergunta (PT/EN/ES/IT): o routing já trata a categoria;
    # o termo específico deve ser o TEMA da pergunta, não "sessões" ou "available".
    "sessão", "sessao", "sessões", "sessoes", "session", "sessions", "sesión", "sesion",
    "sesiones", "sessione", "sessioni", "palestrante", "palestrantes", "speaker", "speakers",
    "ponente", "ponentes", "relatore", "relatori", "expositor", "expositores", "exhibitor",
    "exhibitors", "espositore", "espositori", "participante", "participantes", "attendee",
    "attendees", "partecipanti", "evento", "eventos", "event", "events", "dell", "della",
    "agenda", "programação", "programacao", "programa", "programma", "trilha", "trilhas",
    "track", "tracks", "existem", "existe", "available", "disponíveis", "disponiveis",
    "palestra", "palestras", "talk", "talks", "workshop", "workshops", "charla", "charlas",
    "keynote", "keynotes", "acontece", "acontecem", "haverá", "havera", "alguma", "algum",
    "estande", "estandes", "stand", "stands", "booth", "booths",
    "disponibles", "disponibili", "there", "temas", "tema", "theme", "themes",
    "alguns", "algumas", "algunos", "algunas", "alcuni", "alcune", "quali", "sono",
    "cuáles", "cuales", "quiénes", "quienes", "hoje", "hoy", "oggi", "amanhã", "amanha",
    "mañana", "domani", "sobre", "about", "acerca",
}

# Temas cujo nome muda por idioma, mas no corpus (inglês) aparecem como um termo fixo.
_AI_TERM_CI = re.compile(
    r"intelig[êe]ncia\s+artificial|intelligenza\s+artificiale|artificial\s+intelligence|\bgen\s?ai\b",
    re.IGNORECASE,
)
_AI_TERM_CS = re.compile(r"\b(?:AI|IA)\b")


def _topic_term(query: str):
    """Retorna o termo do corpus para temas conhecidos (hoje: IA → 'AI'), senão None."""
    if query and (_AI_TERM_CI.search(query) or _AI_TERM_CS.search(query)):
        return "AI"
    return None


def _extract_specific_term(query: str):
    """Detecta o termo mais 'raro' da query — acrônimo ou substantivo específico.

    Estratégia:
    0. Tema conhecido com nome multilíngue (ex.: IA / inteligência artificial → 'AI').
    1. Acrônimo todo em maiúsculas (3+ letras), não-genérico: retorna como está.
    2. Senão: pega a primeira palavra de 4+ letras que não é stopword (em qualquer case).
       Retorna em UPPERCASE para a busca substring tentar variações de case.
    """
    if not query:
        return None

    topic = _topic_term(query)
    if topic:
        return topic

    for c in re.findall(r"\b[A-Z][A-Z0-9]{2,}\b", query):
        if c not in _GENERIC_TERMS:
            return c

    words = re.findall(r"[A-Za-zÀ-ÿ]{4,}", query)
    for w in words:
        if w.lower() not in _KEYWORD_STOPWORDS and w.upper() not in _GENERIC_TERMS:
            return w
    return None


def _term_variants(term: str):
    """Gera variantes de case para tentar no Chroma `$contains` (case-sensitive)."""
    if not term:
        return []
    variants = []
    seen = set()
    for v in (term, term.upper(), term.lower(), term.capitalize()):
        if v not in seen:
            variants.append(v)
            seen.add(v)
    return variants


# =========================
# Agenda: datas e períodos
# =========================
# A agenda (atd26_sessions_agenda.txt) é JSON com "start": "2026-05-18T08:00:00-07:00".
# Busca semântica não entende "18 de maio" / "amanhã"; aqui a data vira o token
# literal "-05-18T" (e "-05-18T08:" para períodos) e filtra via where_document.

AGENDA_SOURCE = "atd26_sessions_agenda.txt"

_MONTHS = {
    # PT
    "janeiro": 1, "fevereiro": 2, "março": 3, "marco": 3, "abril": 4, "maio": 5, "junho": 6,
    "julho": 7, "agosto": 8, "setembro": 9, "outubro": 10, "novembro": 11, "dezembro": 12,
    # EN
    "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6, "july": 7,
    "august": 8, "september": 9, "october": 10, "november": 11, "december": 12,
    "jan": 1, "feb": 2, "apr": 4, "jun": 6, "jul": 7, "aug": 8, "sep": 9, "sept": 9,
    "oct": 10, "nov": 11, "dec": 12,
    # ES
    "enero": 1, "febrero": 2, "marzo": 3, "mayo": 5, "junio": 6, "julio": 7,
    "septiembre": 9, "setiembre": 9, "octubre": 10, "noviembre": 11, "diciembre": 12,
    # IT
    "gennaio": 1, "febbraio": 2, "aprile": 4, "maggio": 5, "giugno": 6, "luglio": 7,
    "settembre": 9, "ottobre": 10, "dicembre": 12,
}
_MONTH_ALT = "|".join(sorted(_MONTHS, key=len, reverse=True))
_DAY_MONTH_RE = re.compile(
    r"\b(\d{1,2})(?:st|nd|rd|th|º|°)?\s*(?:de\s+|di\s+|of\s+)?(" + _MONTH_ALT + r")\b", re.IGNORECASE
)
_MONTH_DAY_RE = re.compile(r"\b(" + _MONTH_ALT + r")\s*(\d{1,2})(?:st|nd|rd|th)?\b", re.IGNORECASE)
_NUMERIC_DATE_RE = re.compile(r"\b(\d{1,2})[/.](\d{1,2})(?:[/.]\d{2,4})?\b")
# "dia 20", "día 20", "giorno 20", "the 20th": sem mês. Dias do evento (17–20) = maio; outros, o mês atual.
_DAY_ONLY_RE = re.compile(r"\b(?:dia|día|giorno|day)\s+(\d{1,2})\b|\b(\d{1,2})(?:st|nd|rd|th)\b", re.IGNORECASE)
EVENT_MONTH, EVENT_DAYS = 5, range(17, 21)

# Ordem importa: "depois de amanhã" antes de "amanhã". Em ES, "la/esta mañana" = manhã (período).
_RELATIVE_DAYS = [
    (re.compile(r"depois\s+de\s+amanh[ãa]|day\s+after\s+tomorrow|pasado\s+mañana|dopodomani", re.IGNORECASE), 2),
    (re.compile(r"\b(?:amanh[ãa]|tomorrow|domani)\b", re.IGNORECASE), 1),
    (re.compile(r"(?<!la )(?<!esta )\bmañana\b", re.IGNORECASE), 1),
    (re.compile(r"\b(?:hoje|today|hoy|oggi)\b|\besta\s+mañana\b", re.IGNORECASE), 0),
    (re.compile(r"\b(?:ontem|yesterday|ayer|ieri)\b", re.IGNORECASE), -1),
]

_PERIODS = [
    (re.compile(r"\b(?:manh[ãa]|morning|mattin[ao]|mattinata)\b|\b(?:la|esta)\s+mañana\b", re.IGNORECASE), range(5, 12)),
    (re.compile(r"\b(?:tarde|afternoon|pomeriggio)\b", re.IGNORECASE), range(12, 18)),
    (re.compile(r"\b(?:noite|evening|night|noche|sera|serata)\b", re.IGNORECASE), range(18, 24)),
]


def _date_token(query: str):
    """'18 de maio' / 'May 18' / '18/05' / 'amanhã' → '-05-18T'. Sem data → None."""
    parsed = _parse_date(query)
    return f"-{parsed[0]:02d}-{parsed[1]:02d}T" if parsed else None


def date_lookup(query: str, vectorstore_path: str):
    """Para o modo event: se a pergunta cita uma data, diz qual, se é relativa
    (hoje/amanhã...) e se a agenda tem sessões nela. Sem data → None.

    Serve para o código dar ao modelo uma instrução determinística, em vez de
    deixá-lo decidir sozinho se menciona "hoje" ou se há registros na data.
    """
    parsed = _parse_date(query)
    if not parsed:
        return None
    month, day, relative = parsed
    token = f"-{month:02d}-{day:02d}T"
    try:
        client = chromadb.PersistentClient(path=str(BASE_DIR / vectorstore_path))
        got = client.get_or_create_collection(name=COLLECTION_NAME).get(
            where={"source": AGENDA_SOURCE}, where_document={"$contains": token}, limit=1, include=[]
        )
        has_sessions = bool(got.get("ids"))
    except Exception as e:
        print(f"Erro ao consultar a agenda ({vectorstore_path}): {e}")
        has_sessions = True  # na dúvida, deixa o modelo decidir pelos dados
    return {"month": month, "day": day, "relative": relative, "has_sessions": has_sessions}


def _parse_date(query: str):
    """Retorna (mês, dia, relativa?) ou None."""
    if not query:
        return None
    from datetime import date, timedelta

    month = day = None
    relative = False
    m = _DAY_MONTH_RE.search(query)
    if m:
        day, month = int(m.group(1)), _MONTHS[m.group(2).lower()]
    else:
        m = _MONTH_DAY_RE.search(query)
        if m:
            month, day = _MONTHS[m.group(1).lower()], int(m.group(2))
        else:
            m = _NUMERIC_DATE_RE.search(query)
            if m:
                a, b = int(m.group(1)), int(m.group(2))
                # dd/mm por padrão (PT/ES/IT); se o segundo número > 12, é mm/dd.
                day, month = (b, a) if b > 12 and a <= 12 else (a, b)
            else:
                m = _DAY_ONLY_RE.search(query)
                if m:
                    day = int(m.group(1) or m.group(2))
                    month = EVENT_MONTH if day in EVENT_DAYS else date.today().month

    if month is None:
        for pattern, offset in _RELATIVE_DAYS:
            if pattern.search(query):
                d = date.today() + timedelta(days=offset)
                month, day, relative = d.month, d.day, True
                break

    if month is None or not (1 <= month <= 12 and 1 <= day <= 31):
        return None
    return month, day, relative


def parse_query_date(query: str):
    """(mês, dia, relativa?) da pergunta, ou None. Público para o main.py."""
    return _parse_date(query)


def _period_hours(query: str):
    for pattern, hours in _PERIODS:
        if pattern.search(query or ""):
            return list(hours)
    return None


def _query_agenda(collection, query: str, date_token, k: int):
    """Busca dirigida na agenda. Retorna resultados no formato do Chroma, ou None
    para o chamador seguir o caminho padrão (sem data/tema reconhecível, ou data sem sessões)."""
    where = {"source": AGENDA_SOURCE}
    n = max(k, 12)

    topic = _topic_term(query) or _extract_specific_term(query)
    topic_filters = [{"$contains": v} for v in _term_variants(topic)] if topic else []

    date_filter = None
    if date_token:
        hours = _period_hours(query)
        tokens = [f"{date_token}{h:02d}:" for h in hours] if hours else [date_token]
        date_filter = {"$contains": tokens[0]} if len(tokens) == 1 else {"$or": [{"$contains": t} for t in tokens]}

    embedding = model.encode(_expand_query(query, SCHEDULE_SOURCES)).tolist()

    def run(doc_filter):
        res = collection.query(
            query_embeddings=[embedding],
            n_results=n,
            include=["documents", "metadatas", "distances"],
            where=where,
            where_document=doc_filter,
        )
        return res if res.get("documents") and res["documents"][0] else None

    if date_filter:
        for tf in topic_filters:
            res = run({"$and": [date_filter, tf]})
            if res:
                return res
        # Agenda do dia/período inteira: ordem cronológica (= ordem do arquivo), com as
        # sessões de conteúdo antes dos serviços (traslado, credenciamento, loja...), que
        # senão ocupam o limite de contexto logo no começo do dia.
        got = collection.get(
            where=where,
            where_document=date_filter,
            limit=200,
            include=["documents", "metadatas"],
        )
        docs = got.get("documents") or []
        if not docs:
            return None
        metas = got.get("metadatas") or [{}] * len(docs)
        pairs = sorted(
            zip(docs, metas),
            key=lambda p: ("ATD Resources & Services" in (p[0] or ""), (p[1] or {}).get("chunk", 0)),
        )
        return {
            "documents": [[d for d, _ in pairs]],
            "metadatas": [[m for _, m in pairs]],
            "distances": [[0.0] * len(pairs)],
        }

    for tf in topic_filters:
        res = run(tf)
        if res:
            return res
    return None


def _query_collection(collection, query: str, k: int):
    """Faz a query no Chroma com routing por sub-intenção e expansão da query.

    Estratégia:
    0. Pergunta com data (ou de agenda com tema) → busca dirigida na agenda.
    1. Listagens (palestrantes/expositores) → amostragem direta do arquivo.
    2. Query com acrônimo específico (ex.: LLAMA, ADDIE, SCRUM) → tenta primeiro
       filtrar por chunks que CONTÊM o termo literal (`where_document`), porque
       embedding semântico é fraco para nomes/acrônimos.
    3. Fallback → busca semântica padrão.
    """
    sources = _route_sources(query)

    date_token = _date_token(query)
    if date_token or sources == SCHEDULE_SOURCES:
        agenda = _query_agenda(collection, query, date_token, k)
        if agenda is not None:
            return agenda

    # Listagem "pura" → amostragem; listagem com tema (ex.: "palestrantes de IA") → busca dirigida.
    if sources in (SPEAKER_SOURCES, EXHIBITOR_SOURCES) and _is_listing_query(query) and not _topic_term(query):
        return _sample_chunks(collection, sources, k)

    expanded = _expand_query(query, sources)
    embedding = model.encode(expanded).tolist()
    where = {"source": {"$in": sorted(sources)}} if sources else None

    effective_k = max(k, 10) if sources in (SPEAKER_SOURCES, EXHIBITOR_SOURCES) else k

    # Busca dirigida por substring para acrônimos/nomes específicos.
    # Tenta variantes de case porque Chroma `$contains` é case-sensitive.
    # "KEYNOTE" em maiúsculas pega a página dos keynotes (dia, horário, nome); "keynote" sozinho
    # cai em termos de inscrição e depoimentos.
    specific = "KEYNOTE" if sources == KEYNOTE_SOURCES else _extract_specific_term(query)
    if specific:
        for variant in _term_variants(specific):
            substring_results = collection.query(
                query_embeddings=[embedding],
                n_results=effective_k,
                include=["documents", "metadatas", "distances"],
                where=where,
                where_document={"$contains": variant},
            )
            if substring_results.get("documents") and substring_results["documents"][0]:
                return substring_results

    results = collection.query(
        query_embeddings=[embedding],
        n_results=effective_k,
        include=["documents", "metadatas", "distances"],
        where=where,
    )

    if where is not None and not (results.get("documents") and results["documents"][0]):
        results = collection.query(
            query_embeddings=[embedding],
            n_results=effective_k,
            include=["documents", "metadatas", "distances"],
        )

    return results


# =========================
# Agenda estruturada (modo event)
# =========================
# A agenda é um JSON pequeno (≈250 sessões): filtrar em Python por data/período/tema e
# mandar uma linha por sessão dá ao modelo dados limpos. Pedaços de JSON cortados no meio
# (chunks do Chroma) faziam o gemma3 trocar horário e local entre sessões.
# As keynotes não estão na agenda: vêm da página de keynotes da base da conferência.

RAW_DATA_DIR = BASE_DIR / "data" / "shared" / "raw"
KEYNOTE_PAGE_SOURCE = "atd_knowledge_base.txt"
MAX_AGENDA_LINES_WITH_DESCRIPTION = 12
# Tabela com mais linhas passa de 20 s no gemma3 e estoura o num_predict: manda as primeiras
# e o total; o modelo informa o total e oferece filtrar.
MAX_AGENDA_ROWS = 12
# Ordem dentro do dia: conteúdo primeiro, depois atividades da EXPO, por último serviços.
_TYPE_PRIORITY = {"EXPO Happenings": 1, "ATD Resources & Services": 2}

_WEEKDAY_NAMES = {
    "SUNDAY": "domingo / Sunday / domingo / domenica",
    "MONDAY": "segunda-feira / Monday / lunes / lunedì",
    "TUESDAY": "terça-feira / Tuesday / martes / martedì",
    "WEDNESDAY": "quarta-feira / Wednesday / miércoles / mercoledì",
    "THURSDAY": "quinta-feira / Thursday / jueves / giovedì",
    "FRIDAY": "sexta-feira / Friday / viernes / venerdì",
    "SATURDAY": "sábado / Saturday / sábado / sabato",
}
_KEYNOTE_HEAD_RE = re.compile(
    r"##\s*([^#\\\n]+?)\s*(?:\\n|\n)+#####\s*([A-Z]+) KEYNOTE \| ([A-Z]+) (\d{1,2}), (\d{4}) \| ([^\\\n]+)"
)
_KEYNOTE_TITLE_RE = re.compile(r"KEYNOTE SESSION DESCRIPTION(?:\\n|\n)+###\s*([^\\\n]+)")
_AI_WORD_RE = re.compile(r"\bAI\b")


@lru_cache(maxsize=1)
def _agenda_sessions():
    try:
        return json.loads((RAW_DATA_DIR / AGENDA_SOURCE).read_text(encoding="utf-8"))
    except Exception as e:
        print(f"Agenda estruturada indisponível: {e}")
        return []


def _start_hour(time_text: str):
    """'8-9:30 AM' → 8; '4:30-6 PM' → 16; '11:30 AM-12:30 PM' → 11."""
    m = re.match(r"\s*(\d{1,2})(?::\d\d)?\s*(AM|PM)?\s*-\s*\d{1,2}(?::\d\d)?\s*(AM|PM)", time_text or "")
    if not m:
        return None
    return int(m.group(1)) % 12 + (12 if (m.group(2) or m.group(3)) == "PM" else 0)


@lru_cache(maxsize=1)
def keynotes():
    """Lista de keynotes: [{date, weekday, time, hour, name, title}] em ordem cronológica."""
    try:
        text = (RAW_DATA_DIR / KEYNOTE_PAGE_SOURCE).read_text(encoding="utf-8", errors="replace")
    except OSError as e:
        print(f"Keynotes indisponíveis: {e}")
        return []
    i = text.find("ATD26 KEYNOTES")
    if i < 0:
        return []
    seg = text[i:i + 30000]
    heads = list(_KEYNOTE_HEAD_RE.finditer(seg))
    result = []
    for n, m in enumerate(heads):
        name, weekday, month_name, day, year, time_text = m.groups()
        month = _MONTHS.get(month_name.lower())
        if not month:
            continue
        end = heads[n + 1].start() if n + 1 < len(heads) else len(seg)
        t = _KEYNOTE_TITLE_RE.search(seg, m.end(), end)
        result.append({
            "date": f"{year}-{month:02d}-{int(day):02d}",
            "weekday": weekday,
            "time": time_text.strip(),
            "hour": _start_hour(time_text),
            "name": name.title() if name.isupper() else name,
            "title": t.group(1).strip() if t else "",
        })
    return sorted(result, key=lambda k: (k["date"], k["hour"] or 0))


def _dmy(iso_date: str) -> str:
    """'2026-05-18' → '18/05/2026' (dia > 12 em todo o evento: sem ambiguidade em inglês)."""
    return f"{iso_date[8:10]}/{iso_date[5:7]}/{iso_date[:4]}" if len(iso_date) >= 10 else iso_date


def _keynote_line(k: dict, opening: bool = False) -> str:
    title = f" | Título: {k['title']}" if k["title"] else ""
    label = "KEYNOTE DE ABERTURA (opening keynote)" if opening else "KEYNOTE"
    return (f"{label} {_dmy(k['date'])} ({_WEEKDAY_NAMES.get(k['weekday'], k['weekday'])}) {k['time']} | "
            f"Keynote speaker: {k['name']}{title} | Local: ATD Mainstage")


def keynote_summary() -> str:
    items = keynotes()
    if not items:
        return ""
    lines = [_keynote_line(k, opening=(i == 0)) for i, k in enumerate(items)]
    return ("KEYNOTES DO ATD26 (sessões gerais no Mainstage), em ordem cronológica; "
            "a primeira é a keynote de abertura:\n" + "\n".join(lines))


def _session_line(s: dict, with_description: bool) -> str:
    start, end = s.get("start") or "", s.get("end") or ""
    when = f"{_dmy(start[:10])} {start[11:16]}–{end[11:16]}" if len(start) >= 16 else (start or "-")
    parts = [
        when,
        s.get("title") or "-",
        f"Local: {s.get('location') or '-'}",
        f"Palestrantes: {s.get('speakers') or '-'}",
        f"Trilha: {s.get('track') or '-'}",
        f"Tipo: {s.get('type') or '-'}",
    ]
    if with_description and s.get("description"):
        desc = re.sub(r"\s+", " ", s["description"]).strip()
        parts.append(f"Descrição: {desc[:220]}{'…' if len(desc) > 220 else ''}")
    return " | ".join(parts)


def _matches_topic(s: dict, topic: str) -> bool:
    if topic == "AI":
        return bool(_AI_WORD_RE.search(f"{s.get('title', '')} {s.get('description', '')}"))
    t = topic.lower()
    return any(t in (s.get(f) or "").lower() for f in ("title", "description", "speakers", "track", "type", "location"))


_ABOUT_RE = re.compile(
    r"\b(?:sobre|about|regarding|acerca\s+de|su|riguardo)\s+(?:(?:o|a|os|as|el|la|los|las|il|lo|gli|le|the)\s+)?"
    r"([A-Za-zÀ-ÿ0-9][\w+#&.\-]{1,}(?:\s+[A-Za-zÀ-ÿ0-9][\w+#&.\-]*){0,2})",
    re.IGNORECASE,
)
_NOT_A_TOPIC = {m for m in _MONTHS} | {
    "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday",
    "segunda", "terça", "terca", "quarta", "quinta", "sexta", "sábado", "sabado", "domingo",
    "manhã", "manha", "tarde", "noite", "morning", "afternoon", "evening", "hoje", "amanhã", "amanha",
    "today", "tomorrow", "hoy", "mañana", "oggi", "domani", "dia", "día", "day", "giorno",
    "atd", "atd26", "expo", "evento", "event", "agenda", "o", "a", "the",
}


def _agenda_topic(query: str):
    """Tema para filtrar a agenda, só quando a pergunta tem um: IA, "sobre X"/"about X",
    sigla ou nome próprio (ex.: Articulate, LinkedIn). Palavras soltas da frase não contam
    (filtrar por "there" ou "tarde" esconderia sessões do dia)."""
    if not query:
        return None
    topic = _topic_term(query)
    if topic:
        return topic
    m = _ABOUT_RE.search(query)
    if m:
        words = [w for w in m.group(1).split() if w.lower().strip(".,?!") not in _NOT_A_TOPIC
                 and w.lower() not in _KEYWORD_STOPWORDS]
        if words:
            return words[0].strip(".,?!")
    for c in re.findall(r"\b[A-Z][A-Z0-9]{2,}\b", query):
        if c not in _GENERIC_TERMS and c.lower() not in _NOT_A_TOPIC:
            return c
    # nome próprio no meio da frase (a 1ª palavra é maiúscula por ser início de frase)
    for w in re.findall(r"(?<=[\s(\"'])([A-Z][a-zA-Z0-9+#&\-]{2,})", query):
        if w.lower() not in _NOT_A_TOPIC and w.lower() not in _KEYWORD_STOPWORDS:
            return w
    return None


def structured_agenda_context(query: str):
    """Contexto de agenda já filtrado e em linhas, ou None (o chamador usa o Chroma)."""
    sessions = _agenda_sessions()
    if not sessions:
        return None

    parsed = _parse_date(query)
    hours = _period_hours(query)
    topic = _agenda_topic(query)

    selected = sessions
    day_key = None
    if parsed:
        day_key = f"2026-{parsed[0]:02d}-{parsed[1]:02d}"
        selected = [s for s in selected if (s.get("start") or "")[:10] == day_key]
        if hours:
            selected = [s for s in selected if (s.get("start") or "")[11:13].isdigit()
                        and int(s["start"][11:13]) in hours]

    topic_applied = False
    if topic:
        by_topic = [s for s in selected if _matches_topic(s, topic)]
        if by_topic:
            selected, topic_applied = by_topic, True
        elif not parsed:
            return None  # tema sem sessão na agenda: busca semântica no resto da base
    elif not parsed:
        return None

    day_keynotes = [] if topic_applied or not day_key else [
        k for k in keynotes() if k["date"] == day_key and (not hours or k["hour"] in hours)
    ]
    if not selected and not day_keynotes:
        return ""  # data sem nada: o prompt já diz que não há sessões

    # Sessões de conteúdo antes da EXPO e dos serviços (traslado, credenciamento, loja...).
    selected = sorted(selected, key=lambda s: (_TYPE_PRIORITY.get(s.get("type"), 0), s.get("start") or ""))
    total_found = len(selected)
    selected = selected[:MAX_AGENDA_ROWS]
    with_desc = len(selected) <= MAX_AGENDA_LINES_WITH_DESCRIPTION
    header = (f"AGENDA: {total_found} sessões"
              + (f" em {_dmy(day_key)}" if day_key else "")
              + (f" sobre \"{topic}\"" if topic_applied else "")
              + (f" + {len(day_keynotes)} keynote" if day_keynotes else "")
              + (f" (abaixo só as {len(selected)} primeiras; informe o total de {total_found})" if total_found > len(selected) else "")
              + ". Formato: data início–fim | título | local | palestrantes | trilha | tipo. \"-\" = não informado.")
    first_keynote = keynotes()[0] if keynotes() else None
    lines = [header] + [_keynote_line(k, opening=(k is first_keynote)) for k in day_keynotes]
    total = sum(len(l) + 1 for l in lines)
    shown = 0
    for s in selected:
        line = _session_line(s, with_desc)
        if total + len(line) > MAX_CONTEXT_CHARS:
            break
        lines.append(line)
        total += len(line) + 1
        shown += 1
    return "\n".join(lines)


def retrieve_context(query: str, k: int = TOP_K) -> str:
    """Recupera contexto do vectorstore default (legacy single-agent)."""
    client = chromadb.PersistentClient(path=str(DB_DIR))
    collection = client.get_or_create_collection(name=COLLECTION_NAME)

    results = _query_collection(collection, query, k)
    docs = results.get("documents", [[]])[0]
    metas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    return _format_chunks(docs, metas, distances)


# =========================
# Função Multi-Agente
# =========================
def retrieve_context_multi(query: str, vectorstore_path: str, k: int = TOP_K) -> str:
    """Recupera contexto do vectorstore do agente, com routing por intenção (evento vs geral)."""
    try:
        full_path = BASE_DIR / vectorstore_path
        agent_client = chromadb.PersistentClient(path=str(full_path))
        agent_collection = agent_client.get_or_create_collection(name=COLLECTION_NAME)

        sources = _route_sources(query)
        if sources != KEYNOTE_SOURCES and (_parse_date(query) or sources == SCHEDULE_SOURCES):
            agenda = structured_agenda_context(query)
            if agenda is not None:
                return agenda

        results = _query_collection(agent_collection, query, k)
        if sources == KEYNOTE_SOURCES and keynote_summary():
            # Resumo limpo primeiro (dia/horário/nome); os trechos ficam para perguntas sobre bio.
            results = dict(results)
            results["documents"] = [[keynote_summary()] + (results.get("documents", [[]])[0] or [])]
            results["metadatas"] = [[{}] + (results.get("metadatas", [[]])[0] or [])]
            results["distances"] = [[0.0] + (results.get("distances", [[]])[0] or [])]
        docs = results.get("documents", [[]])[0]
        metas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]

        return _format_chunks(docs, metas, distances)

    except Exception as e:
        print(f"Erro ao recuperar contexto de {vectorstore_path}: {e}")
        return ""
