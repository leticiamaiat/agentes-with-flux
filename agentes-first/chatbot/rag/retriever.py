"""
Módulo de Recuperação de Contexto (RAG Retriever)

Responsabilidades:
- Conectar ao vectorstore ChromaDB
- Realizar busca semântica
- Retornar contexto ENXUTO e RELEVANTE
- Evitar overflow de contexto em modelos 7B

Modelo de embeddings: paraphrase-multilingual-MiniLM-L12-v2 (PT-BR friendly)
"""

import re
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
EVENT_GENERIC_SOURCES = {
    "atd26_exhibitors.txt", "atd26_sessions_agenda.txt", "atd26_showspecials.txt",
    "atd26_speakers.txt", "atd_conference_rag.txt", "atd_knowledge_base.txt",
}

SPEAKER_KEYWORDS = (
    "palestrante", "palestrantes", "speaker", "speakers",
    "keynote", "mainstage", "apresentador", "apresentadores",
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
    # ES / IT
    "sesión", "sesion", "sesiones", "sessione", "sessioni", "programma",
    "orario", "orari", "hoy", "mañana", "oggi", "domani",
    "lunes", "martes", "miércoles", "jueves", "viernes",
    "lunedì", "martedì", "mercoledì", "giovedì", "venerdì",
)
EXHIBITOR_KEYWORDS = (
    "expositor", "expositores", "exhibitor", "exhibitors",
    "stand", "booth", "showspecial", "show special", "show specials",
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
    if not query:
        return None
    from datetime import date, timedelta

    month = day = None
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

    if month is None:
        for pattern, offset in _RELATIVE_DAYS:
            if pattern.search(query):
                d = date.today() + timedelta(days=offset)
                month, day = d.month, d.day
                break

    if month is None or not (1 <= month <= 12 and 1 <= day <= 31):
        return None
    return f"-{month:02d}-{day:02d}T"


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
    specific = _extract_specific_term(query)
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

        results = _query_collection(agent_collection, query, k)
        docs = results.get("documents", [[]])[0]
        metas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]

        return _format_chunks(docs, metas, distances)

    except Exception as e:
        print(f"Erro ao recuperar contexto de {vectorstore_path}: {e}")
        return ""
