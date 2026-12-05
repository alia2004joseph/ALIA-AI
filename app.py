from datetime import datetime, timezone
import html
import inspect
import io
import json
import os
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from PIL import Image
import streamlit as st
import streamlit.components.v1 as components

try:
    from google import genai
    from google.genai import types
    HAS_GEMINI = True
except Exception:
    HAS_GEMINI = False

try:
    import torch
    HAS_TORCH = True
except Exception:
    HAS_TORCH = False

try:
    from transformers import AutoModelForCausalLM, AutoTokenizer
    HAS_TRANSFORMERS = True
except Exception:
    HAS_TRANSFORMERS = False

try:
    from ddgs import DDGS
    HAS_DDGS = True
except Exception:
    try:
        from duckduckgo_search import DDGS
        HAS_DDGS = True
    except Exception:
        HAS_DDGS = False

try:
    from pypdf import PdfReader
    HAS_PYPDF = True
except Exception:
    HAS_PYPDF = False

# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="ALIA AI",
    page_icon="A",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# =========================================================
# 2. CLEAN DARK CHATGPT THEME & SINGLE-BORDER CAPSULE CSS
# =========================================================

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

html, body, [class*="css"], .stApp {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
    background-color: #000000 !important;
    background: #000000 !important;
    color: #FFFFFF !important;
}

code, pre, [data-testid="stCode"] {
    font-family: 'JetBrains Mono', monospace !important;
}

/* Hide only Streamlit deploy/status clutter — NEVER hide stToolbar or sidebar expand button */
[data-testid="stStatusWidget"],
[data-testid="stToolbarActions"],
[data-testid="stAppDeployButton"],
[data-testid="stMainMenu"],
[data-testid="stDecoration"],
footer {
    display: none !important;
    visibility: hidden !important;
}

/* Native top header bar with visible sidebar toggle + ALIA AI branding */
[data-testid="stHeader"] {
    background-color: #000000 !important;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08) !important;
    height: 56px !important;
}

[data-testid="stHeader"]::after {
    content: "ALIA AI";
    position: absolute;
    left: 66px;
    top: 50%;
    transform: translateY(-50%);
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    font-size: 18px;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: #FFFFFF;
    pointer-events: none;
    z-index: 2;
}

/* Native sidebar expand/collapse button across Streamlit 1.4x–1.5x */
div[data-testid="stExpandSidebarButton"],
div[data-testid="stSidebarCollapsedControl"],
div[data-testid="collapsedControl"] {
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    visibility: visible !important;
    opacity: 1 !important;
    background: transparent !important;
    border: none !important;
    margin-left: 8px !important;
    z-index: 5 !important;
}

button[data-testid="stExpandSidebarButton"],
[data-testid="stExpandSidebarButton"] button,
[data-testid="stSidebarCollapsedControl"] button,
[data-testid="collapsedControl"] button,
[data-testid="stSidebarCollapseButton"] button {
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    visibility: visible !important;
    opacity: 1 !important;
    width: 44px !important;
    height: 44px !important;
    min-width: 44px !important;
    min-height: 44px !important;
    border-radius: 50% !important;
    background-color: #1F2024 !important;
    color: #FFFFFF !important;
    border: 1px solid rgba(255, 255, 255, 0.12) !important;
    transition: background-color 0.15s ease !important;
}

button[data-testid="stExpandSidebarButton"]:hover,
[data-testid="stExpandSidebarButton"] button:hover,
[data-testid="stSidebarCollapsedControl"] button:hover,
[data-testid="collapsedControl"] button:hover,
[data-testid="stSidebarCollapseButton"] button:hover {
    background-color: #2A2B30 !important;
}

[data-testid="stExpandSidebarButton"] span,
[data-testid="stSidebarCollapsedControl"] span,
[data-testid="collapsedControl"] span,
[data-testid="stSidebarCollapseButton"] span,
[data-testid="stExpandSidebarButton"] svg,
[data-testid="stSidebarCollapsedControl"] svg,
[data-testid="collapsedControl"] svg,
[data-testid="stSidebarCollapseButton"] svg {
    color: #FFFFFF !important;
    fill: #FFFFFF !important;
}

.block-container {
    max-width: 760px;
    padding-top: 4.5rem !important;
    padding-bottom: 6.5rem !important;
}

[data-testid="stMain"] p,
[data-testid="stMain"] li,
[data-testid="stMain"] h1,
[data-testid="stMain"] h2,
[data-testid="stMain"] h3 {
    color: #FFFFFF !important;
}

/* =========================================================
   NATIVE SIDEBAR DRAWER STYLING
   ========================================================= */

[data-testid="stSidebar"] {
    background-color: #121316 !important;
    border-right: 1px solid rgba(255, 255, 255, 0.08) !important;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
}

[data-testid="stSidebar"] .stButton > button {
    border-radius: 24px !important;
    min-height: 44px !important;
    font-weight: 600 !important;
}

/* =========================================================
   CLEAN EMPTY WELCOME STATE
   ========================================================= */

.alia-empty-state {
    margin-top: 30vh;
    text-align: center;
    padding: 0 16px;
}

.alia-empty-title {
    font-size: 24px;
    font-weight: 600;
    letter-spacing: -0.02em;
    color: #FFFFFF;
    margin-bottom: 6px;
}

.alia-empty-subtitle {
    font-size: 14px;
    color: #94A3B8;
}

/* =========================================================
   CHAT MESSAGES & SOURCE LINKS
   ========================================================= */

[data-testid="stChatMessage"] {
    background-color: transparent !important;
    border: none !important;
    padding: 0.6rem 0 !important;
    margin-bottom: 0.45rem !important;
}

[data-testid="stChatMessage"] p {
    color: #FFFFFF !important;
    font-size: 15.5px !important;
    line-height: 1.65 !important;
}

/* =========================================================
   SINGLE-BORDER CHATGPT CAPSULE PILL COMPOSER (STREAMLIT 1.52+)
   ========================================================= */

[data-testid="stBottom"],
[data-testid="stBottom"] > div,
[data-testid="stBottomBlockContainer"] {
    background: linear-gradient(to top, #000000 72%, rgba(0, 0, 0, 0)) !important;
    border: none !important;
    box-shadow: none !important;
}

[data-testid="stChatInput"],
.stChatInputContainer {
    background: transparent !important;
    background-color: transparent !important;
    border: none !important;
    box-shadow: none !important;
    outline: none !important;
    padding: 0 8px 16px 8px !important;
}

/* Single clean elevated capsule pill */
.stChatInputContainer > div,
[data-testid="stChatInputContainer"] {
    background-color: #212328 !important;
    border: 1px solid rgba(255, 255, 255, 0.16) !important;
    border-radius: 28px !important;
    padding: 6px 10px !important;
    min-height: 52px !important;
    box-shadow: 0 8px 28px rgba(0, 0, 0, 0.75) !important;
    transition: border-color 0.15s ease !important;
}

.stChatInputContainer > div:focus-within,
[data-testid="stChatInputContainer"]:focus-within {
    border-color: rgba(255, 255, 255, 0.3) !important;
    box-shadow: 0 8px 28px rgba(0, 0, 0, 0.85) !important;
}

/* Strip inner BaseWeb borders/shadows inside the pill so only ONE border shows */
.stChatInputContainer > div [data-baseweb="textarea"],
.stChatInputContainer > div [data-baseweb="base-input"],
.stChatInputContainer > div [data-baseweb="base-input"] > div,
.stChatInputContainer > div textarea,
[data-testid="stChatInputContainer"] [data-baseweb="textarea"],
[data-testid="stChatInputContainer"] [data-baseweb="base-input"],
[data-testid="stChatInputContainer"] [data-baseweb="base-input"] > div,
[data-testid="stChatInputContainer"] textarea {
    background: transparent !important;
    background-color: transparent !important;
    border: none !important;
    box-shadow: none !important;
    outline: none !important;
}

[data-testid="stChatInput"] textarea {
    color: #FFFFFF !important;
    font-size: 15.5px !important;
    line-height: 1.45 !important;
    padding: 8px 4px !important;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: rgba(255, 255, 255, 0.5) !important;
}

/* Composer action buttons (+ upload, mic, send) */
[data-testid="stChatInput"] button:not([data-testid="stChatInputSubmitButton"]) {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    color: #CBD5E1 !important;
    min-width: 40px !important;
    min-height: 40px !important;
    border-radius: 50% !important;
    transition: color 0.15s ease, background-color 0.15s ease !important;
}

[data-testid="stChatInput"] button:not([data-testid="stChatInputSubmitButton"]):hover {
    color: #FFFFFF !important;
    background-color: rgba(255, 255, 255, 0.08) !important;
}

[data-testid="stChatInputSubmitButton"] {
    background-color: #2563EB !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 50% !important;
    width: 38px !important;
    height: 38px !important;
    min-width: 38px !important;
    min-height: 38px !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    transition: background-color 0.15s ease !important;
}

[data-testid="stChatInputSubmitButton"]:hover:not(:disabled) {
    background-color: #3B82F6 !important;
}

[data-testid="stChatInputSubmitButton"]:disabled {
    background-color: rgba(255, 255, 255, 0.14) !important;
    color: rgba(255, 255, 255, 0.45) !important;
}

/* Subtle typographic thinking shimmer */
@keyframes alia-shimmer {
    0% { background-position: 200% 0; }
    100% { background-position: -200% 0; }
}

.thinking-shimmer {
    display: inline-block;
    font-size: 14.5px;
    font-weight: 500;
    background: linear-gradient(90deg, #64748B 25%, #E2E8F0 50%, #64748B 75%);
    background-size: 200% 100%;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: alia-shimmer 1.8s linear infinite;
    padding: 4px 0;
}
</style>
""",
    unsafe_allow_html=True,
)

# =========================================================
# 3. API KEY DETECTION & SESSION STATE
# =========================================================


def load_api_keys() -> list[str]:
    keys: list[str] = []
    for name in ["GEMINI_API_KEY", "GEMINI_KEY"]:
        val = os.environ.get(name) or (
            st.secrets.get(name) if hasattr(st, "secrets") else None
        )
        if val and str(val).strip():
            keys.append(str(val).strip())

    for i in range(1, 6):
        name = f"GEMINI_KEY_{i}"
        val = os.environ.get(name) or (
            st.secrets.get(name) if hasattr(st, "secrets") else None
        )
        if val and str(val).strip() and str(val).strip() not in keys:
            keys.append(str(val).strip())

    return keys


API_KEYS = load_api_keys()

if "messages" not in st.session_state:
    st.session_state.messages = []

if "current_key_index" not in st.session_state:
    st.session_state.current_key_index = 0

if "use_search" not in st.session_state:
    st.session_state.use_search = True

if "offline_mode_toggle" not in st.session_state:
    st.session_state.offline_mode_toggle = False


def reset_conversation():
    st.session_state.messages = []


# =========================================================
# 4. NATIVE STREAMLIT SIDEBAR (HAMBURGER DRAWER)
# =========================================================

with st.sidebar:
    st.markdown("### ALIA AI")
    if st.button("＋  New Chat", use_container_width=True, type="primary", key="sidebar_new_chat"):
        reset_conversation()
        st.rerun()

    st.divider()

    st.session_state.offline_mode_toggle = st.toggle(
        "Offline Local Mode",
        value=st.session_state.offline_mode_toggle,
        help="Run SmolLM2-360M-Instruct locally instead of Gemini.",
        key="sidebar_offline_toggle",
    )

    st.session_state.use_search = st.toggle(
        "Web Search Grounding",
        value=st.session_state.use_search,
        help="Ground answers using live Google Search, DuckDuckGo, Bing, News & Wikipedia.",
        key="sidebar_search_toggle",
    )

    st.divider()

    st.caption("Recent")
    if st.session_state.messages:
        first_msg = next(
            (m.get("content", "") for m in st.session_state.messages if m.get("role") == "user" and m.get("content")),
            "Active conversation",
        )
        preview = (first_msg[:58] + "…") if len(first_msg) > 58 else first_msg
        st.markdown(
            f"<div style='font-size:13px;color:#CBD5E1;padding:8px 10px;background:rgba(255,255,255,0.05);border-radius:10px;'>{html.escape(preview)}</div>",
            unsafe_allow_html=True,
        )
    else:
        st.caption("No recent conversations")

    st.markdown("<div style='height:16px;'></div>", unsafe_allow_html=True)
    active_engine = (
        "SmolLM2-360M-Instruct"
        if (st.session_state.offline_mode_toggle or not HAS_GEMINI or not API_KEYS)
        else "Gemini 2.5 Flash"
    )
    st.caption(f"Engine: {active_engine}")

# =========================================================
# 5. MULTI-SOURCE WEB SEARCH GROUNDING & SMOLLM2-360M (CHATML)
# =========================================================

SYSTEM_INSTRUCTION = (
    "You are ALIA AI, a helpful, accurate, and conversational AI assistant. "
    "Your name is ALIA AI. You help users with programming, engineering, research, writing, "
    "explanations, problem solving, and general questions. "
    "Always identify yourself as ALIA AI when asked. If a question requires current facts, "
    "use the search results provided and never fabricate unverified data."
)

MODEL_NAME = "gemini-2.5-flash"
LOCAL_MODEL_ID = "HuggingFaceTB/SmolLM2-360M-Instruct"

HTTP_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}

GREETING_WORDS = {
    "hi", "hello", "hey", "greetings", "hiya", "yo",
    "good morning", "good afternoon", "good evening", "howdy",
}

LIVE_FACT_PATTERN = re.compile(
    r"\b(currently|current|today|latest|position|standings|table|score|scores|fixture|"
    r"news|price|weather|president|prime minister|ceo|winner|champion|2025|2026|now|recent)\b",
    re.IGNORECASE,
)


def extract_clean_query(text: str) -> str:
    cleaned = text.split("\n\n[Uploaded File:")[0].strip()
    return cleaned[:260]


def is_simple_greeting(text: str) -> bool:
    normalized = re.sub(r"[^\w\s]", "", text.lower()).strip()
    return normalized in GREETING_WORDS


def is_identity_question(text: str) -> bool:
    normalized = re.sub(r"[^\w\s]", "", text.lower()).strip()
    return normalized in {
        "who are you",
        "what is your name",
        "whats your name",
        "introduce yourself",
        "tell me about yourself",
    }


def should_search_web(text: str, use_search: bool) -> bool:
    if not use_search or not text:
        return False
    clean = extract_clean_query(text)
    if not clean or is_simple_greeting(clean) or is_identity_question(clean):
        return False
    normalized = re.sub(r"[^\w\s]", "", clean.lower()).strip()
    if normalized in {"ok", "okay", "thanks", "thank you", "bye", "cool", "yes", "no"}:
        return False
    return len(normalized.split()) >= 2


def needs_live_facts(text: str) -> bool:
    clean = extract_clean_query(text)
    return bool(LIVE_FACT_PATTERN.search(clean))


def _strip_html(raw: str) -> str:
    no_tags = re.sub(r"<[^>]+>", " ", raw or "")
    return re.sub(r"\s+", " ", html.unescape(no_tags)).strip()


def _http_get_text(url: str, timeout: int = 5) -> str:
    req = urllib.request.Request(url, headers=HTTP_HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="ignore")


def _search_ddgs(query: str, max_results: int = 5) -> list[dict]:
    if not HAS_DDGS:
        return []
    results = []
    for backend in ("auto", "duckduckgo", "bing"):
        try:
            client = DDGS(timeout=5)
            try:
                raw = client.text(query, region="us-en", safesearch="moderate", max_results=max_results, backend=backend)
            except TypeError:
                raw = client.text(query, max_results=max_results)
            if raw:
                for item in raw:
                    title = (item.get("title") or "").strip()
                    body = (item.get("body") or item.get("snippet") or "").strip()
                    href = (item.get("href") or item.get("link") or "").strip()
                    if title or body:
                        results.append({"title": title, "body": body, "href": href})
            if results:
                return results[:max_results]
        except Exception:
            continue
    return results


def _search_bing_rss(query: str, max_results: int = 5) -> list[dict]:
    try:
        encoded = urllib.parse.quote_plus(query)
        xml_text = _http_get_text(f"https://www.bing.com/search?q={encoded}&format=rss", timeout=5)
        root = ET.fromstring(xml_text)
        items = []
        for item in root.findall(".//item")[:max_results]:
            title = _strip_html(item.findtext("title") or "")
            desc = _strip_html(item.findtext("description") or "")
            link = (item.findtext("link") or "").strip()
            if title or desc:
                items.append({"title": title, "body": desc, "href": link})
        return items
    except Exception:
        return []


def _search_google_news_rss(query: str, max_results: int = 5) -> list[dict]:
    try:
        encoded = urllib.parse.quote_plus(query)
        xml_text = _http_get_text(
            f"https://news.google.com/rss/search?q={encoded}&hl=en-US&gl=US&ceid=US:en",
            timeout=5,
        )
        root = ET.fromstring(xml_text)
        items = []
        for item in root.findall(".//item")[:max_results]:
            title = _strip_html(item.findtext("title") or "")
            desc = _strip_html(item.findtext("description") or "")
            pub_date = (item.findtext("pubDate") or "").strip()
            link = (item.findtext("link") or "").strip()
            body = f"{desc} ({pub_date})" if pub_date and desc else (desc or f"{title} ({pub_date})")
            if title:
                items.append({"title": title, "body": body, "href": link})
        return items
    except Exception:
        return []


def _search_wikipedia(query: str, max_results: int = 2) -> list[dict]:
    try:
        search_q = re.sub(r"^(who is|what is|tell me about|explain)\s+", "", query.strip(), flags=re.IGNORECASE)
        encoded = urllib.parse.quote_plus(search_q)
        raw_json = _http_get_text(
            f"https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={encoded}&utf8=&format=json&srlimit={max_results}",
            timeout=5,
        )
        data = json.loads(raw_json)
        hits = data.get("query", {}).get("search", [])
        results = []
        for hit in hits[:max_results]:
            title = hit.get("title", "")
            if not title:
                continue
            slug = urllib.parse.quote(title.replace(" ", "_"))
            try:
                summary_raw = _http_get_text(f"https://en.wikipedia.org/api/rest_v1/page/summary/{slug}", timeout=4)
                summary_json = json.loads(summary_raw)
                extract = (summary_json.get("extract") or "").strip()
                page_url = (
                    summary_json.get("content_urls", {}).get("desktop", {}).get("page")
                    or f"https://en.wikipedia.org/wiki/{slug}"
                )
                if extract:
                    results.append({"title": f"{title} - Wikipedia", "body": extract[:500], "href": page_url})
            except Exception:
                snippet = _strip_html(hit.get("snippet", ""))
                if snippet:
                    results.append(
                        {"title": f"{title} - Wikipedia", "body": snippet, "href": f"https://en.wikipedia.org/wiki/{slug}"}
                    )
        return results
    except Exception:
        return []


def search_web_live(query: str, max_results: int = 5) -> list[dict]:
    clean_query = extract_clean_query(query)
    if not clean_query:
        return []

    collected: list[dict] = []
    seen_keys: set[str] = set()

    def _add_items(items: list[dict]):
        for r in items:
            key = (r.get("href") or r.get("title") or "").lower().strip()
            if key and key not in seen_keys and (r.get("body") or r.get("title")):
                seen_keys.add(key)
                collected.append(r)

    # 1. Primary multi-engine ddgs client
    _add_items(_search_ddgs(clean_query, max_results=max_results))

    # 2. Reliable cloud-friendly Bing Search RSS fallback
    if len(collected) < 3:
        _add_items(_search_bing_rss(clean_query, max_results=max_results))

    # 3. For live news / standings / current figures, also pull Google News RSS
    if len(collected) < 3 or needs_live_facts(clean_query):
        _add_items(_search_google_news_rss(clean_query, max_results=3))

    # 4. For biography/entity/factual lookups, pull Wikipedia verified summary
    if len(collected) < 2 or re.search(r"\b(who is|what is|president|biography|history of)\b", clean_query, re.I):
        _add_items(_search_wikipedia(clean_query, max_results=2))

    return collected[:max_results]


@st.cache_resource(show_spinner=False)
def load_offline_model():
    if not HAS_TRANSFORMERS:
        raise ImportError("Transformers library is not available.")
    tokenizer = AutoTokenizer.from_pretrained(LOCAL_MODEL_ID)
    model_kwargs = {"low_cpu_mem_usage": True}
    if HAS_TORCH:
        model_kwargs["torch_dtype"] = torch.bfloat16
    try:
        model = AutoModelForCausalLM.from_pretrained(LOCAL_MODEL_ID, **model_kwargs)
    except Exception:
        model = AutoModelForCausalLM.from_pretrained(LOCAL_MODEL_ID, low_cpu_mem_usage=True)
    model.eval()
    return tokenizer, model


def _extract_message_text(msg) -> tuple[str, str]:
    role = getattr(msg, "role", None) or (msg.get("role", "user") if isinstance(msg, dict) else "user")
    mapped_role = "assistant" if role in ("model", "assistant") else "user"

    parts = getattr(msg, "parts", None)
    if parts:
        texts = []
        for p in parts:
            t = getattr(p, "text", None) or (p.get("text") if isinstance(p, dict) else None)
            if t:
                texts.append(t)
        return mapped_role, "\n".join(texts).strip()

    if isinstance(msg, dict):
        if msg.get("parts"):
            texts = [
                (getattr(p, "text", None) or (p.get("text") if isinstance(p, dict) else "") or "")
                for p in msg["parts"]
            ]
            return mapped_role, "\n".join(t for t in texts if t).strip()
        return mapped_role, str(msg.get("content", "")).strip()

    return mapped_role, ""


def _sanitize_local_output(text: str) -> str:
    cleaned = re.sub(r"<\|im_(?:start|end)\|>", "", text)
    cleaned = cleaned.replace("<|endoftext|>", "")
    cleaned = re.sub(r"^(?:Assistant|ALIA AI)\s*:\s*", "", cleaned.strip(), flags=re.IGNORECASE)
    return cleaned.strip()


def _stream_plain_text(text: str):
    words = text.split(" ")
    for i, word in enumerate(words):
        yield {"text": word + (" " if i < len(words) - 1 else "")}


def _build_local_system_prompt(search_results: list[dict]) -> str:
    today_str = datetime.now(timezone.utc).strftime("%B %d, %Y")
    base = (
        f"You are ALIA AI, a knowledgeable, accurate, and helpful AI assistant. Today's date is {today_str}. "
        "Your name is ALIA AI. You are an artificial intelligence assistant, never a human, politician, or historical figure. "
        "Give a clear, informative, well-written answer (2 to 4 concise sentences or clear bullet points). "
        "When Web Search Results are provided below, rely strictly on those verified facts, dates, positions, and figures rather than older memory."
    )
    if search_results:
        snippet_lines = []
        for idx, r in enumerate(search_results, start=1):
            body = (r.get("body") or "")[:340]
            snippet_lines.append(f"[{idx}] {r.get('title', '')} — {body}")
        joined = "\n".join(snippet_lines)[:1800]
        base += f"\n\nVerified Web Search Results:\n{joined}"
    return base


def get_offline_response(conversation, use_search: bool = True, has_audio_only: bool = False):
    sources: list[dict] = []

    if has_audio_only:
        msg = "Voice audio messages require Online mode to transcribe and analyze audio. Please type your question or switch off Offline Local Mode."
        return _stream_plain_text(msg), sources

    extracted_history = [_extract_message_text(m) for m in conversation]
    extracted_history = [(r, t) for r, t in extracted_history if t]

    last_user_msg = ""
    for role, content in reversed(extracted_history):
        if role == "user":
            last_user_msg = content
            break

    clean_query = extract_clean_query(last_user_msg)

    if is_simple_greeting(clean_query):
        greeting = "Hello! I am ALIA AI, your assistant. How can I help you today?"
        return _stream_plain_text(greeting), sources

    if is_identity_question(clean_query):
        intro = "I am ALIA AI, your intelligent assistant for coding, research, writing, and current questions. How can I help?"
        return _stream_plain_text(intro), sources

    search_results = []
    if should_search_web(last_user_msg, use_search):
        search_results = search_web_live(clean_query, max_results=5)
        sources = [
            {"title": r["title"] or r["href"], "uri": r["href"]}
            for r in search_results
            if r.get("href")
        ]

    if not search_results and needs_live_facts(clean_query):
        offline_notice = (
            "I couldn't reach live web search right now to verify current information for that question. "
            "Please check your connection or ensure Web Search Grounding is enabled in the sidebar menu and try again."
        )
        return _stream_plain_text(offline_notice), sources

    try:
        tokenizer, model = load_offline_model()

        system_prompt = _build_local_system_prompt(search_results)
        chat_messages = [{"role": "system", "content": system_prompt}]
        for role, content in extracted_history[-4:]:
            chat_messages.append({"role": role, "content": content[:1200]})

        prompt_str = tokenizer.apply_chat_template(
            chat_messages,
            tokenize=False,
            add_generation_prompt=True,
        )
        encoded = tokenizer(prompt_str, return_tensors="pt")
        input_ids = encoded["input_ids"].to(model.device)
        attention_mask = encoded["attention_mask"].to(model.device)

        gen_kwargs = {
            "input_ids": input_ids,
            "attention_mask": attention_mask,
            "max_new_tokens": 280,
            "do_sample": True,
            "temperature": 0.15,
            "top_p": 0.9,
            "repetition_penalty": 1.12,
            "pad_token_id": tokenizer.eos_token_id,
        }

        if HAS_TORCH:
            with torch.inference_mode():
                outputs = model.generate(**gen_kwargs)
        else:
            outputs = model.generate(**gen_kwargs)

        new_tokens = outputs[0][input_ids.shape[-1]:]
        decoded = tokenizer.decode(new_tokens, skip_special_tokens=True)
        response_text = _sanitize_local_output(decoded)

        if not response_text or len(response_text) < 20:
            if search_results:
                lines = [f"- **{r['title']}**: {r['body']}" for r in search_results[:3] if r.get("body")]
                response_text = "Here is what I found from current web results:\n\n" + "\n".join(lines)
            else:
                response_text = "I am ALIA AI. Could you share a bit more detail so I can give you a thorough answer?"

        return _stream_plain_text(response_text), sources

    except Exception:
        if search_results:
            summary_lines = [f"- **{r['title']}**: {r['body']}" for r in search_results[:3] if r.get("body")]
            if summary_lines:
                fallback_text = "Here is what I found from current web results:\n\n" + "\n".join(summary_lines)
                return _stream_plain_text(fallback_text), sources
        return _stream_plain_text("I am ALIA AI. Local model inference is unavailable right now—please check your connection or retry in Online mode."), sources


# =========================================================
# 6. GEMINI CLOUD ENGINE (WITH KEY ROTATION)
# =========================================================


def get_gemini_response_stream(contents, tools):
    if not HAS_GEMINI:
        raise RuntimeError("GOOGLE_GENAI_NOT_INSTALLED")
    if not API_KEYS:
        raise RuntimeError("NO_API_KEYS_CONFIGURED")

    total_keys = len(API_KEYS)
    start_index = st.session_state.current_key_index
    last_error = None

    for attempt in range(total_keys):
        key_index = (start_index + attempt) % total_keys
        api_key = API_KEYS[key_index]

        try:
            client = genai.Client(api_key=api_key)
            response_stream = client.models.generate_content_stream(
                model=MODEL_NAME,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION,
                    tools=tools if tools else None,
                ),
            )
            st.session_state.current_key_index = key_index
            return response_stream

        except Exception as error:
            last_error = error
            error_text = str(error).lower()
            if (
                "429" in error_text
                or "resource_exhausted" in error_text
                or "quota" in error_text
                or "rate limit" in error_text
            ):
                continue
            raise error

    raise RuntimeError("ALL_GEMINI_KEYS_EXHAUSTED") from last_error


# =========================================================
# 7. FILE EXTRACTION HELPERS
# =========================================================


def parse_uploaded_files(files):
    images = []
    doc_sections = []
    file_names = []

    for uploaded_file in files:
        file_names.append(uploaded_file.name)
        mime = (getattr(uploaded_file, "type", "") or "").lower()
        name_lower = uploaded_file.name.lower()

        if mime.startswith("image/") or name_lower.endswith((".png", ".jpg", ".jpeg", ".webp")):
            try:
                raw_bytes = uploaded_file.getvalue()
                img = Image.open(io.BytesIO(raw_bytes))
                images.append(img)
            except Exception:
                pass
        elif name_lower.endswith(".pdf") or mime == "application/pdf":
            extracted = ""
            if HAS_PYPDF:
                try:
                    reader = PdfReader(io.BytesIO(uploaded_file.getvalue()))
                    pages = [page.extract_text() or "" for page in reader.pages[:10]]
                    extracted = "\n".join(pages).strip()
                except Exception:
                    extracted = ""
            if not extracted:
                extracted = uploaded_file.getvalue().decode("utf-8", errors="ignore")
            doc_sections.append(f"\n\n[Uploaded File: {uploaded_file.name}]\n{extracted[:3500]}")
        else:
            text_content = uploaded_file.getvalue().decode("utf-8", errors="ignore")
            doc_sections.append(f"\n\n[Uploaded File: {uploaded_file.name}]\n{text_content[:3500]}")

    return images, "".join(doc_sections), file_names


# =========================================================
# 8. CLEAN EMPTY STATE (NO SUGGESTION BUTTONS)
# =========================================================

if len(st.session_state.messages) == 0:
    st.markdown(
        """
        <div class="alia-empty-state">
            <div class="alia-empty-title">How can I help?</div>
            <div class="alia-empty-subtitle">Ask anything, upload a file, or record a voice note.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# =========================================================
# 9. RENDER CHAT HISTORY, SOURCES & READ-ALOUD CONTROLS
# =========================================================

for idx, message in enumerate(st.session_state.messages):
    with st.chat_message(message["role"]):
        for img in message.get("images", []):
            st.image(img, use_container_width=True)
        if message.get("audio_bytes"):
            st.audio(message["audio_bytes"], format=message.get("audio_mime", "audio/wav"))
        if message.get("content"):
            st.markdown(message["content"])

        if message.get("sources"):
            with st.expander(f"Sources ({len(message['sources'])})"):
                for src in message["sources"]:
                    title = src.get("title") or src.get("uri")
                    uri = src.get("uri")
                    if uri:
                        st.markdown(f"- [{title}]({uri})")

        if message["role"] == "assistant" and message.get("content"):
            clean_speech = (
                message["content"]
                .replace("```", " ")
                .replace("`", "")
                .replace("#", "")
                .replace("*", "")
                .replace("\n", " ")
            )
            escaped_speech = clean_speech.replace("\\", "\\\\").replace("'", "\\'").replace('"', '\\"')[:600]

            components.html(
                f"""
                <div style="display:flex;align-items:center;gap:8px;padding-top:2px;">
                    <button id="spk_{idx}" onclick="playAudio_{idx}()" style="background:#1F2024;border:1px solid rgba(255,255,255,0.08);color:#94A3B8;border-radius:8px;padding:4px 10px;font-size:12px;cursor:pointer;display:inline-flex;align-items:center;gap:5px;">
                        Read aloud
                    </button>
                </div>
                <script>
                let isPlaying_{idx} = false;
                function playAudio_{idx}() {{
                    const btn = document.getElementById('spk_{idx}');
                    if (!window.speechSynthesis) return;
                    if (isPlaying_{idx}) {{
                        window.speechSynthesis.cancel();
                        isPlaying_{idx} = false;
                        btn.innerText = 'Read aloud';
                        btn.style.color = '#94A3B8';
                        return;
                    }}
                    window.speechSynthesis.cancel();
                    const u = new SpeechSynthesisUtterance('{escaped_speech}');
                    u.onend = () => {{ isPlaying_{idx} = false; btn.innerText = 'Read aloud'; btn.style.color = '#94A3B8'; }};
                    u.onerror = () => {{ isPlaying_{idx} = false; btn.innerText = 'Read aloud'; btn.style.color = '#94A3B8'; }};
                    window.speechSynthesis.speak(u);
                    isPlaying_{idx} = true;
                    btn.innerText = 'Stop audio';
                    btn.style.color = '#60A5FA';
                }}
                </script>
                """,
                height=32,
            )

# =========================================================
# 10. NATIVE MULTIMODAL ST.CHAT_INPUT (SINGLE CAPSULE PILL)
# =========================================================

chat_input_params = inspect.signature(st.chat_input).parameters
chat_kwargs = {}
if "accept_file" in chat_input_params:
    chat_kwargs["accept_file"] = "multiple"
    if "file_type" in chat_input_params:
        chat_kwargs["file_type"] = ["png", "jpg", "jpeg", "webp", "pdf", "txt", "csv"]
if "accept_audio" in chat_input_params:
    chat_kwargs["accept_audio"] = True

raw_input = st.chat_input("Ask ALIA AI...", **chat_kwargs)

prompt_text = ""
attached_files = []
recorded_audio = None

if raw_input is not None:
    if isinstance(raw_input, str):
        prompt_text = raw_input.strip()
    else:
        prompt_text = (getattr(raw_input, "text", None) or "").strip()
        attached_files = list(getattr(raw_input, "files", None) or [])
        recorded_audio = getattr(raw_input, "audio", None)

if prompt_text or attached_files or recorded_audio is not None:
    uploaded_images, doc_context, file_names = parse_uploaded_files(attached_files)

    audio_bytes = None
    audio_mime = "audio/wav"
    if recorded_audio is not None:
        audio_bytes = recorded_audio.getvalue()
        audio_mime = getattr(recorded_audio, "type", None) or "audio/wav"

    display_text = prompt_text
    if not display_text:
        if recorded_audio is not None and not file_names:
            display_text = "Voice message"
        elif file_names:
            display_text = f"Attached: {', '.join(file_names)}"

    model_prompt = (prompt_text or display_text) + doc_context

    user_message = {
        "role": "user",
        "content": display_text,
        "model_content": model_prompt,
    }
    if uploaded_images:
        user_message["images"] = uploaded_images
    if audio_bytes:
        user_message["audio_bytes"] = audio_bytes
        user_message["audio_mime"] = audio_mime

    st.session_state.messages.append(user_message)

    with st.chat_message("user"):
        for img in uploaded_images:
            st.image(img, use_container_width=True)
        if audio_bytes:
            st.audio(audio_bytes, format=audio_mime)
        if display_text:
            st.markdown(display_text)

    gemini_contents = []
    for idx_m, message in enumerate(st.session_state.messages):
        role = "model" if message["role"] == "assistant" else "user"
        msg_text = message.get("model_content") or message.get("content") or ""
        is_current = idx_m == len(st.session_state.messages) - 1

        if HAS_GEMINI:
            parts = []
            if is_current:
                for img in message.get("images", []):
                    buf = io.BytesIO()
                    img.save(buf, format="PNG")
                    parts.append(types.Part.from_bytes(data=buf.getvalue(), mime_type="image/png"))
                if message.get("audio_bytes"):
                    parts.append(
                        types.Part.from_bytes(
                            data=message["audio_bytes"],
                            mime_type=message.get("audio_mime", "audio/wav"),
                        )
                    )
            if msg_text:
                parts.append(types.Part(text=msg_text))
            if parts:
                gemini_contents.append(types.Content(role=role, parts=parts))
        else:
            gemini_contents.append({"role": role, "content": msg_text})

    tools = []
    if st.session_state.use_search and HAS_GEMINI:
        tools.append(types.Tool(google_search=types.GoogleSearch()))

    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        response_placeholder.markdown('<div class="thinking-shimmer">Thinking…</div>', unsafe_allow_html=True)

        full_response = ""
        collected_sources: list[dict] = []
        seen_uris: set[str] = set()

        is_offline = st.session_state.offline_mode_toggle or not HAS_GEMINI or not API_KEYS
        has_audio_only = bool(audio_bytes and not prompt_text)

        if is_offline:
            response_stream, collected_sources = get_offline_response(
                gemini_contents,
                use_search=st.session_state.use_search,
                has_audio_only=has_audio_only,
            )
        else:
            try:
                response_stream = get_gemini_response_stream(
                    contents=gemini_contents,
                    tools=tools,
                )
            except Exception:
                response_stream, collected_sources = get_offline_response(
                    gemini_contents,
                    use_search=st.session_state.use_search,
                    has_audio_only=has_audio_only,
                )

        try:
            for chunk in response_stream:
                chunk_text = ""
                if hasattr(chunk, "text") and chunk.text:
                    chunk_text = chunk.text
                elif isinstance(chunk, dict) and chunk.get("text"):
                    chunk_text = chunk.get("text")
                elif hasattr(chunk, "candidates") and chunk.candidates:
                    try:
                        chunk_text = chunk.candidates[0].content.parts[0].text
                    except Exception:
                        pass

                    try:
                        grounding_chunks = chunk.candidates[0].grounding_metadata.grounding_chunks
                        if grounding_chunks:
                            for g_chunk in grounding_chunks:
                                web = getattr(g_chunk, "web", None)
                                uri = getattr(web, "uri", None) if web else None
                                title = getattr(web, "title", None) if web else None
                                if uri and uri not in seen_uris:
                                    seen_uris.add(uri)
                                    collected_sources.append({"title": title or uri, "uri": uri})
                    except Exception:
                        pass

                if chunk_text:
                    full_response += chunk_text
                    response_placeholder.markdown(full_response + "▌")

            if full_response:
                response_placeholder.markdown(full_response)
            else:
                full_response = "I am ALIA AI. How can I assist you?"
                response_placeholder.markdown(full_response)

        except Exception:
            try:
                fallback_stream, collected_sources = get_offline_response(
                    gemini_contents,
                    use_search=st.session_state.use_search,
                    has_audio_only=has_audio_only,
                )
                for chunk in fallback_stream:
                    if isinstance(chunk, dict) and chunk.get("text"):
                        full_response += chunk["text"]
                        response_placeholder.markdown(full_response + "▌")
                if full_response:
                    response_placeholder.markdown(full_response)
            except Exception:
                full_response = "I am ALIA AI. How can I assist you?"
                response_placeholder.markdown(full_response)

    assistant_entry = {"role": "assistant", "content": full_response}
    if collected_sources:
        assistant_entry["sources"] = collected_sources

    st.session_state.messages.append(assistant_entry)
    st.rerun()
