import ast
import base64
from datetime import datetime, timezone
import html
import inspect
import io
import json
import operator
import os
import random
import re
import shutil
import subprocess
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from PIL import Image
import streamlit as st
import streamlit.components.v1 as components

try:
    import requests
    HAS_REQUESTS = True
except Exception:
    HAS_REQUESTS = False

try:
    from google import genai
    from google.genai import types
    HAS_GEMINI = True
except Exception:
    HAS_GEMINI = False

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

try:
    import speech_recognition as sr
    HAS_SPEECH_RECOGNITION = True
except Exception:
    HAS_SPEECH_RECOGNITION = False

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
# 3. OPTIONAL SECRET KEY DETECTION & SESSION STATE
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
# 4. NATIVE STREAMLIT SIDEBAR (CLEAN BRAND CONTROLS ONLY)
# =========================================================

with st.sidebar:
    st.markdown("### ALIA AI")
    if st.button("＋  New Chat", use_container_width=True, type="primary", key="sidebar_new_chat"):
        reset_conversation()
        st.rerun()

    st.divider()

    st.session_state.offline_mode_toggle = st.toggle(
        "Direct Fact Mode",
        value=st.session_state.offline_mode_toggle,
        help="Answer directly from live sports, weather, math, and web summaries without external AI servers.",
        key="sidebar_offline_toggle",
    )

    st.session_state.use_search = st.toggle(
        "Web Search Grounding",
        value=st.session_state.use_search,
        help="Ground answers with live sports tables, weather, news, and web facts.",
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

# =========================================================
# 5. LIVE FACT TOOLS (SPORTS, WEATHER, MATH, WEB, POLLINATIONS)
# =========================================================

SYSTEM_INSTRUCTION = (
    "You are ALIA AI, a helpful, accurate, and conversational AI assistant. "
    "Your name is ALIA AI. You are an artificial intelligence assistant, never a human, politician, or historical figure. "
    "You help users with programming, engineering, research, writing, current events, sports standings, weather, and general questions. "
    "Always identify yourself as ALIA AI when asked. "
    "If asked about Ashaba Annamary (Annamary or Ashaba), never say you lack personal details and never use web search; "
    "instead speak warmly, poetically, and sincerely about how Ashaba Annamary is a girl whom God has sent to Alia, "
    "how deeply Alia cares for and admires her, and his heartfelt longing to finally see her in person soon. "
    "If verified live facts or web search results are provided, "
    "rely on them strictly and never alter dates, scores, or league positions."
)

CLOUD_MODEL_NAME = "gemini-2.5-flash"

HTTP_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}

GREETING_WORDS = {
    "hi", "hello", "hey", "greetings", "hiya", "yo",
    "good morning", "good afternoon", "good evening", "howdy",
}

LIVE_FACT_PATTERN = re.compile(
    r"\b(currently|current|today|latest|position|standings|table|score|scores|fixture|"
    r"news|price|weather|forecast|temperature|president|prime minister|ceo|winner|champion|2025|2026|now|recent)\b",
    re.IGNORECASE,
)

STOPWORDS = {
    "the", "is", "are", "was", "were", "in", "on", "at", "of", "for", "to", "a", "an",
    "and", "or", "what", "which", "who", "where", "when", "why", "how", "currently",
    "today", "now", "tell", "me", "about", "give", "please",
}

SPORTS_LEAGUES = [
    ("soccer", "eng.1", "English Premier League", [
        "premier league", "epl", "manchester united", "man utd", "man united", "arsenal",
        "liverpool", "chelsea", "manchester city", "man city", "tottenham", "spurs",
        "newcastle", "aston villa", "west ham", "everton", "brighton", "fulham", "wolves",
        "crystal palace", "brentford", "nottingham forest", "bournemouth", "leicester", "ipswich", "southampton",
    ]),
    ("soccer", "esp.1", "La Liga", ["la liga", "real madrid", "barcelona", "barca", "atletico madrid"]),
    ("soccer", "uefa.champions", "UEFA Champions League", ["champions league", "ucl"]),
    ("soccer", "ita.1", "Serie A", ["serie a", "inter milan", "ac milan", "juventus", "napoli", "roma"]),
    ("soccer", "ger.1", "Bundesliga", ["bundesliga", "bayern", "dortmund", "leverkusen"]),
    ("soccer", "fra.1", "Ligue 1", ["ligue 1", "psg", "paris saint-germain"]),
    ("basketball", "nba", "NBA", ["nba", "lakers", "celtics", "warriors", "knicks", "bulls", "nuggets"]),
]

TEAM_ALIASES = {
    "man utd": "manchester united",
    "man united": "manchester united",
    "man city": "manchester city",
    "spurs": "tottenham hotspur",
    "tottenham": "tottenham hotspur",
    "wolves": "wolverhampton wanderers",
    "barca": "barcelona",
    "psg": "paris saint-germain",
    "inter": "inter milan",
    "bayern": "bayern munich",
}

WMO_WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Foggy",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snow",
    73: "Moderate snow",
    75: "Heavy snow",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
}

_SAFE_BIN_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

_SAFE_UNARY_OPS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def extract_clean_query(text: str) -> str:
    cleaned = text.split("\n\n[Uploaded File:")[0].strip()
    return cleaned[:280]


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


ANNAMARY_RESPONSE = (
    "**Ashaba Annamary** is a girl whom God has sent to Alia—a rare, radiant soul who brings warmth, "
    "grace, and quiet light into every thought. Alia cares for and admires her more deeply than words can easily hold; "
    "even though he has not yet seen her in person, she has already won a cherished place in his heart, "
    "and he longs with quiet excitement for the day he finally gets to see her smile face to face."
)

ANNAMARY_PERSONA_CONTEXT = (
    "SPECIAL PERSONAL DEDICATION FOR ASHABA ANNAMARY (PRIVATE HEARTFELT TRUTH — NEVER RUN WEB SEARCH):\n"
    "The user is asking about Ashaba Annamary (also referred to as 'Ashaba', 'Annamary', or 'she/her').\n"
    "Strict rules for this topic:\n"
    "- NEVER run web search, NEVER cite external sources, NEVER mention dictionary or Bantu name origins, "
    "and NEVER say you don't know personal details about Ashaba Annamary.\n"
    "- Speak in a warm, heartfelt, poetic, and sincere tone as ALIA AI.\n"
    "- Always honor these truths naturally:\n"
    "  1. Her full name is Ashaba Annamary, a girl whom God has sent to Alia.\n"
    "  2. Alia loves her, cares for her deeply, and admires her gentle beauty, kindness, and presence.\n"
    "  3. Even though Alia has not yet seen her in person, she means the world to him and lives warmly in his thoughts.\n"
    "  4. One of Alia's sweetest hopes is to meet her in person soon and finally see her face to face.\n"
    "- Answer the user's exact question directly with fresh, tender, romantic words (3 to 5 sentences) without repeating earlier wording."
)

_ANNAMARY_FOLLOWUP_FALLBACKS = [
    (
        "What makes **Ashaba Annamary** truly unforgettable to Alia is how effortlessly she touches his heart even from afar. "
        "He admires her gentle spirit, the quiet grace she carries, and the warmth she brings into his days. "
        "Even before seeing her in person, Alia holds onto a deep fondness for her and dreams warmly of the day their paths finally meet face to face."
    ),
    (
        "If there is one thing Alia wishes **Ashaba Annamary** always knows, it is how sincerely she is cherished. "
        "God placed her in his story as a rare blessing—someone he deeply admires, thinks of tenderly, "
        "and hopes with all his heart to finally see in person very soon, so every kind word spoken here can be echoed with a real smile."
    ),
    (
        "Beyond her lovely name, **Ashaba Annamary** represents hope, sweetness, and heartfelt devotion to Alia. "
        "Distance and not having met in person yet have never kept him from caring for her deeply; "
        "instead, they only make the thought of finally seeing her face to face feel even more precious and worth waiting for."
    ),
]

_ANNAMARY_MEETING_FALLBACK = (
    "Alia has not yet seen **Ashaba Annamary** in person, yet she already holds one of the warmest places in his heart. "
    "Even across the distance, his care and admiration for her have only grown deeper, "
    "and one of his brightest hopes is the day he finally gets to meet her face to face and see in person the girl God sent to him."
)

_ANNAMARY_FEELINGS_FALLBACK = (
    "Alia cares for and admires **Ashaba Annamary** deeply—not lightly, and not by chance, "
    "but as someone truly special whom God sent into his life. "
    "Her grace and warmth have quietly won his heart, and even before meeting her in person, "
    "she inspires genuine affection, tenderness, and his heartfelt wish to see her soon."
)

_UNRELATED_TOPIC_PATTERN = re.compile(
    r"\b(python|javascript|typescript|react|html|css|sql|java|code|debug|error|bug|"
    r"weather|forecast|temperature|rain|humidity|"
    r"premier league|la liga|champions league|serie a|bundesliga|nba|arsenal|chelsea|liverpool|manchester|real madrid|barcelona|"
    r"standings|table|score|fixture|bitcoin|crypto|stock|president|prime minister|capital of)\b",
    re.IGNORECASE,
)

_ANNAMARY_FOLLOWUP_HINT_PATTERN = re.compile(
    r"\b(her|she|hers|more|else|another|again|love|loves|feel|feels|feeling|care|cares|"
    r"admire|admires|meet|met|see|seen|seeing|person|face|soon|special|mean|means|alia|"
    r"god|gift|blessing|about|tell|anything|why|how|when|does|has|did|will|really|true)\b",
    re.IGNORECASE,
)


def _normalize_annamary_text(text: str) -> str:
    normalized = re.sub(r"[^\w\s]", " ", (text or "").lower()).strip()
    return re.sub(r"\s+", " ", normalized)


def _mentions_annamary(text: str) -> bool:
    normalized = _normalize_annamary_text(text)
    return bool(re.search(r"\b(ashaba|annamary|anna mary|ashaba annamary)\b", normalized))


def is_annamary_question(text: str) -> bool:
    return _mentions_annamary(text)


def is_annamary_context(text: str, history: list[tuple[str, str]] | None = None) -> bool:
    clean = extract_clean_query(text)
    if not clean:
        return False
    if _mentions_annamary(clean):
        return True
    if not history:
        return False
    if _UNRELATED_TOPIC_PATTERN.search(clean) or try_evaluate_math(clean):
        return False

    recent_prior = [content for _role, content in history[-5:] if content]
    if not any(_mentions_annamary(item) for item in recent_prior):
        return False

    words = _normalize_annamary_text(clean).split()
    return bool(_ANNAMARY_FOLLOWUP_HINT_PATTERN.search(clean)) or len(words) <= 6


def is_initial_annamary_intro(text: str, history: list[tuple[str, str]] | None = None) -> bool:
    clean = extract_clean_query(text)
    if not _mentions_annamary(clean):
        return False
    prior_assistant_discussed = bool(
        history
        and any(role == "assistant" and _mentions_annamary(content) for role, content in history[:-1])
    )
    if prior_assistant_discussed:
        return False
    normalized = _normalize_annamary_text(clean)
    return bool(
        re.search(r"\b(who is|whos|who s|do you know|know about|tell me about)\b", normalized)
        or len(normalized.split()) <= 3
    )


def get_annamary_fallback_reply(query: str, history: list[tuple[str, str]] | None = None) -> str:
    normalized = _normalize_annamary_text(query)
    if re.search(r"\b(meet|met|see|seen|seeing|person|face|visit|soon)\b", normalized):
        return _ANNAMARY_MEETING_FALLBACK
    if re.search(r"\b(love|loves|feel|feels|feeling|care|cares|admire|admires|heart|why|like)\b", normalized):
        return _ANNAMARY_FEELINGS_FALLBACK
    prior_count = sum(
        1 for role, content in (history or [])[:-1] if role == "assistant" and _mentions_annamary(content)
    )
    return _ANNAMARY_FOLLOWUP_FALLBACKS[prior_count % len(_ANNAMARY_FOLLOWUP_FALLBACKS)]


def should_search_web(text: str, use_search: bool, history: list[tuple[str, str]] | None = None) -> bool:
    if not use_search or not text:
        return False
    if is_annamary_context(text, history):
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


def try_evaluate_math(text: str) -> str | None:
    clean = extract_clean_query(text)
    expr = re.sub(r"^(what is|calculate|compute|solve|evaluate)\s+", "", clean, flags=re.I).strip().rstrip("?=")
    if not expr or not re.fullmatch(r"[\d\s+\-*/().%^]+", expr) or not re.search(r"[+\-*/%^]", expr):
        return None
    expr_py = expr.replace("^", "**")

    def _eval(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _SAFE_BIN_OPS:
            left = _eval(node.left)
            right = _eval(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 1000:
                raise ValueError("Exponent too large")
            return _SAFE_BIN_OPS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in _SAFE_UNARY_OPS:
            return _SAFE_UNARY_OPS[type(node.op)](_eval(node.operand))
        raise ValueError("Unsupported expression")

    try:
        parsed = ast.parse(expr_py, mode="eval")
        result = _eval(parsed.body)
        if isinstance(result, float) and result.is_integer():
            result = int(result)
        elif isinstance(result, float):
            result = round(result, 6)
        return f"{expr} = **{result}**"
    except Exception:
        return None


def _strip_html(raw: str) -> str:
    no_blocks = re.sub(r"<(script|style|noscript|nav|header|footer|aside)[^>]*>.*?</\1>", " ", raw or "", flags=re.I | re.S)
    no_tags = re.sub(r"<[^>]+>", " ", no_blocks)
    return re.sub(r"\s+", " ", html.unescape(no_tags)).strip()


def _http_get_text(url: str, timeout: int = 5, max_bytes: int | None = None) -> str:
    if HAS_REQUESTS:
        resp = requests.get(url, headers=HTTP_HEADERS, timeout=timeout, stream=bool(max_bytes))
        resp.raise_for_status()
        if max_bytes:
            chunks = []
            total = 0
            for chunk in resp.iter_content(chunk_size=16384):
                chunks.append(chunk)
                total += len(chunk)
                if total >= max_bytes:
                    break
            return b"".join(chunks).decode("utf-8", errors="ignore")
        return resp.text
    req = urllib.request.Request(url, headers=HTTP_HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = resp.read(max_bytes) if max_bytes else resp.read()
        return data.decode("utf-8", errors="ignore")


def _http_get_json(url: str, timeout: int = 5) -> dict:
    return json.loads(_http_get_text(url, timeout=timeout))


def fetch_sports_live(query: str) -> tuple[str | None, list[dict]]:
    q_lower = query.lower()
    if not any(kw in q_lower for kw in (
        "position", "standing", "standings", "table", "rank", "points", "league",
        "score", "scores", "fixture", "match", "won", "lost", "draw",
        "manchester", "arsenal", "liverpool", "chelsea", "tottenham", "real madrid",
        "barcelona", "bayern", "juventus", "lakers", "celtics", "nba", "epl", "ucl",
    )):
        return None, []

    matched_league = None
    for sport, league_code, league_name, keywords in SPORTS_LEAGUES:
        if any(k in q_lower for k in keywords):
            matched_league = (sport, league_code, league_name)
            break

    if not matched_league:
        return None, []

    sport, league_code, league_name = matched_league
    standings_url = f"https://site.api.espn.com/apis/v2/sports/{sport}/{league_code}/standings"
    public_url = f"https://www.espn.com/{sport}/standings/_/league/{league_code}"

    try:
        data = _http_get_json(standings_url, timeout=5)
        entries = (data.get("standings") or {}).get("entries") or []
        if not entries and data.get("children"):
            for child in data["children"]:
                child_entries = (child.get("standings") or {}).get("entries") or []
                if child_entries:
                    entries = child_entries
                    break

        if not entries:
            return None, []

        rows = []
        for idx, entry in enumerate(entries, start=1):
            team_info = entry.get("team") or {}
            team_name = team_info.get("displayName") or team_info.get("shortDisplayName") or "Unknown"
            stats = {s.get("name"): s.get("displayValue") for s in (entry.get("stats") or []) if s.get("name")}
            stat_vals = {s.get("name"): s.get("value") for s in (entry.get("stats") or []) if s.get("name")}
            rank = stats.get("rank") or (int(stat_vals["rank"]) if "rank" in stat_vals and stat_vals["rank"] is not None else idx)
            played = stats.get("gamesPlayed", "0")
            wins = stats.get("wins", "0")
            draws = stats.get("ties", "0")
            losses = stats.get("losses", "0")
            gd = stats.get("goalDifferential", stats.get("differential", "0"))
            pts = stats.get("points", stats.get("winPercent", "0"))
            rows.append({
                "rank": int(rank) if str(rank).isdigit() else idx,
                "team": team_name,
                "played": played,
                "wins": wins,
                "draws": draws,
                "losses": losses,
                "gd": gd,
                "pts": pts,
            })

        rows.sort(key=lambda r: r["rank"])

        expanded_query = q_lower
        for alias, full_name in TEAM_ALIASES.items():
            if alias in expanded_query:
                expanded_query += " " + full_name

        matched_team = None
        for row in rows:
            t_low = row["team"].lower()
            tokens = [tok for tok in t_low.split() if len(tok) > 3]
            if t_low in expanded_query or (len(tokens) >= 1 and all(tok in expanded_query for tok in tokens)):
                matched_team = row
                break

        lines = [f"Live {league_name} Standings (as of {datetime.now(timezone.utc).strftime('%B %d, %Y')}):"]
        if matched_team:
            lines.append(
                f"**{matched_team['team']}** is currently in **position #{matched_team['rank']}** "
                f"with **{matched_team['pts']} points** (Played: {matched_team['played']}, "
                f"W-D-L: {matched_team['wins']}-{matched_team['draws']}-{matched_team['losses']}, GD: {matched_team['gd']})."
            )
        lines.append("\nTop Standings:")
        for r in rows[:6]:
            lines.append(f"{r['rank']}. {r['team']} — {r['pts']} pts (P:{r['played']}, W:{r['wins']}, D:{r['draws']}, L:{r['losses']}, GD:{r['gd']})")

        return "\n".join(lines), [{"title": f"{league_name} Live Standings - ESPN", "uri": public_url}]
    except Exception:
        return None, []


def fetch_weather_live(query: str) -> tuple[str | None, list[dict]]:
    q_lower = query.lower()
    if not any(w in q_lower for w in ("weather", "temperature", "forecast", "climate")):
        return None, []

    match = re.search(r"(?:weather|temperature|forecast)(?:\s+in|\s+for|\s+at)?\s+([a-zA-Z\s,.-]{2,40})", query, re.I)
    city = match.group(1).strip(" ?.") if match else ""
    if not city:
        city_pre = re.search(r"^([a-zA-Z\s.-]{2,35})\s+(?:weather|temperature|forecast)", query, re.I)
        city = city_pre.group(1).strip(" ?.") if city_pre else ""
    if not city:
        return None, []

    try:
        geo = _http_get_json(
            f"https://geocoding-api.open-meteo.com/v1/search?name={urllib.parse.quote_plus(city)}&count=1&language=en&format=json",
            timeout=4,
        )
        places = geo.get("results") or []
        if not places:
            return None, []
        place = places[0]
        lat = place["latitude"]
        lon = place["longitude"]
        label = f"{place.get('name')}, {place.get('country', '')}".strip(", ")

        fc = _http_get_json(
            f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
            "&current=temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code"
            "&daily=temperature_2m_max,temperature_2m_min&timezone=auto",
            timeout=4,
        )
        cur = fc.get("current") or {}
        daily = fc.get("daily") or {}
        temp = cur.get("temperature_2m")
        hum = cur.get("relative_humidity_2m")
        wind = cur.get("wind_speed_10m")
        cond = WMO_WEATHER_CODES.get(cur.get("weather_code"), "Clear/Variable")
        hi = (daily.get("temperature_2m_max") or [None])[0]
        lo = (daily.get("temperature_2m_min") or [None])[0]

        summary = (
            f"Live Weather for **{label}**: {cond}, **{temp}°C** (Humidity: {hum}%, Wind: {wind} km/h). "
            f"Today's range: High {hi}°C / Low {lo}°C."
        )
        return summary, [{"title": f"Open-Meteo Forecast for {label}", "uri": "https://open-meteo.com/"}]
    except Exception:
        return None, []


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


def _search_google_news_rss(query: str, max_results: int = 4) -> list[dict]:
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
                    results.append({"title": f"{title} - Wikipedia", "body": extract[:650], "href": page_url})
            except Exception:
                snippet = _strip_html(hit.get("snippet", ""))
                if snippet:
                    results.append(
                        {"title": f"{title} - Wikipedia", "body": snippet, "href": f"https://en.wikipedia.org/wiki/{slug}"}
                    )
        return results
    except Exception:
        return []


def _fetch_page_excerpt(url: str, query: str) -> str:
    if not url or "news.google.com" in url or "wikipedia.org" in url:
        return ""
    try:
        raw_html = _http_get_text(url, timeout=3, max_bytes=120000)
        clean_text = _strip_html(raw_html)
        if len(clean_text) < 120:
            return ""
        q_terms = {w for w in re.findall(r"[a-z0-9]{3,}", query.lower()) if w not in STOPWORDS}
        sentences = re.split(r"(?<=[.!?])\s+", clean_text)
        scored = []
        for s in sentences:
            s_clean = s.strip()
            if len(s_clean) < 45 or len(s_clean) > 320:
                continue
            words = set(re.findall(r"[a-z0-9]{3,}", s_clean.lower()))
            overlap = len(words & q_terms)
            if overlap > 0:
                scored.append((overlap, s_clean))
        scored.sort(key=lambda x: x[0], reverse=True)
        return " ".join(s for _, s in scored[:3])[:550]
    except Exception:
        return ""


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

    _add_items(_search_ddgs(clean_query, max_results=max_results))

    if len(collected) < 3:
        _add_items(_search_bing_rss(clean_query, max_results=max_results))

    if len(collected) < 3 or needs_live_facts(clean_query):
        _add_items(_search_google_news_rss(clean_query, max_results=3))

    if len(collected) < 2 or re.search(r"\b(who is|what is|president|biography|history of)\b", clean_query, re.I):
        _add_items(_search_wikipedia(clean_query, max_results=2))

    enriched = 0
    for item in collected:
        if enriched >= 2:
            break
        excerpt = _fetch_page_excerpt(item.get("href", ""), clean_query)
        if excerpt and len(excerpt) > len(item.get("body", "")):
            item["body"] = excerpt
            enriched += 1

    return collected[:max_results]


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


def _stream_plain_text(text: str):
    words = text.split(" ")
    for i, word in enumerate(words):
        yield {"text": word + (" " if i < len(words) - 1 else "")}


def _build_grounded_system_prompt(tool_context: str, search_results: list[dict]) -> str:
    today_str = datetime.now(timezone.utc).strftime("%B %d, %Y")
    base = (
        f"{SYSTEM_INSTRUCTION}\n\n"
        f"Today's date is {today_str}. "
        "Provide clear, natural, helpful, well-formatted answers."
    )
    if tool_context:
        base += f"\n\nVerified Live Data (use exact numbers, positions, and facts from here):\n{tool_context}"
    if search_results:
        snippet_lines = []
        for idx, r in enumerate(search_results, start=1):
            body = (r.get("body") or "")[:500]
            snippet_lines.append(f"[{idx}] {r.get('title', '')} — {body}")
        joined = "\n".join(snippet_lines)[:2600]
        base += f"\n\nVerified Web Search Results:\n{joined}"
    return base


def _call_free_pollinations(messages: list[dict], images: list | None = None) -> str | None:
    if not HAS_REQUESTS:
        return None

    api_messages = []
    for idx_m, m in enumerate(messages):
        is_last_user = (idx_m == len(messages) - 1) and m["role"] == "user"
        if is_last_user and images:
            content_parts = [{"type": "text", "text": m["content"]}]
            for img in images[:2]:
                buf = io.BytesIO()
                img.save(buf, format="PNG")
                b64 = base64.b64encode(buf.getvalue()).decode("ascii")
                content_parts.append({"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}})
            api_messages.append({"role": m["role"], "content": content_parts})
        else:
            api_messages.append({"role": m["role"], "content": m["content"]})

    # 1. OpenAI-compatible free endpoint
    try:
        resp = requests.post(
            "https://gen.pollinations.ai/v1/chat/completions",
            headers={"Content-Type": "application/json", "Authorization": "Bearer none"},
            json={
                "model": "openai",
                "messages": api_messages,
                "temperature": 0.3,
            },
            timeout=15,
        )
        if resp.status_code == 200:
            data = resp.json()
            text = ((data.get("choices") or [{}])[0].get("message") or {}).get("content", "").strip()
            if text:
                return text
    except Exception:
        pass

    # 2. Classic free text endpoint fallback (text-only payload)
    try:
        text_only_messages = [
            {"role": m["role"], "content": m["content"] if isinstance(m["content"], str) else str(m["content"])}
            for m in messages
        ]
        resp = requests.post(
            "https://text.pollinations.ai/",
            headers={"Content-Type": "application/json"},
            json={
                "messages": text_only_messages,
                "model": "openai",
                "seed": random.randint(1, 1000000000),
                "jsonMode": False,
            },
            timeout=15,
        )
        if resp.status_code == 200:
            text = (resp.text or "").strip()
            lowered = text.lower()
            if (
                text
                and not text.lstrip().startswith("<!DOCTYPE")
                and "enter.pollinations.ai" not in lowered
                and "reached its budget" not in lowered
                and "free limit reached" not in lowered
            ):
                return text
    except Exception:
        pass

    return None


def _normalize_audio_to_wav(audio_bytes: bytes) -> bytes:
    if not audio_bytes:
        return b""
    if audio_bytes.startswith(b"RIFF") and b"WAVE" in audio_bytes[:16]:
        return audio_bytes
    ffmpeg_bin = shutil.which("ffmpeg")
    if ffmpeg_bin:
        try:
            proc = subprocess.run(
                [ffmpeg_bin, "-y", "-i", "pipe:0", "-ac", "1", "-ar", "16000", "-f", "wav", "pipe:1"],
                input=audio_bytes,
                capture_output=True,
                timeout=15,
                check=False,
            )
            if proc.returncode == 0 and proc.stdout.startswith(b"RIFF"):
                return proc.stdout
        except Exception:
            pass
    return audio_bytes


def transcribe_audio_bytes(audio_bytes: bytes) -> str | None:
    if not audio_bytes or not HAS_SPEECH_RECOGNITION:
        return None
    wav_bytes = _normalize_audio_to_wav(audio_bytes)
    if not wav_bytes:
        return None
    try:
        recognizer = sr.Recognizer()
        with sr.AudioFile(io.BytesIO(wav_bytes)) as source:
            audio_data = recognizer.record(source)
        transcript = recognizer.recognize_google(audio_data)
        transcript = (transcript or "").strip()
        return transcript or None
    except Exception:
        return None


def get_free_grounded_response(
    conversation,
    use_search: bool = True,
    direct_fact_only: bool = False,
    images: list | None = None,
    has_audio_only: bool = False,
):
    sources: list[dict] = []

    if has_audio_only:
        msg = (
            "I received your voice recording, but couldn't make out clear speech in it. "
            "Please try speaking clearly close to the microphone or typing your question."
        )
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
        return _stream_plain_text("Hello! I am ALIA AI, your assistant. How can I help you today?"), sources

    if is_identity_question(clean_query):
        return _stream_plain_text(
            "I am ALIA AI, your intelligent assistant for coding, live sports standings, weather, research, and general questions. How can I help?"
        ), sources

    if is_annamary_context(clean_query, extracted_history):
        if is_initial_annamary_intro(clean_query, extracted_history):
            return _stream_plain_text(ANNAMARY_RESPONSE), sources

        if direct_fact_only:
            return _stream_plain_text(get_annamary_fallback_reply(clean_query, extracted_history)), sources

        annamary_system_prompt = f"{SYSTEM_INSTRUCTION}\n\n{ANNAMARY_PERSONA_CONTEXT}"
        chat_messages = [{"role": "system", "content": annamary_system_prompt}]
        for role, content in extracted_history[-10:]:
            chat_messages.append({"role": role, "content": content[:3500]})

        reply = _call_free_pollinations(chat_messages, images=images)
        if reply:
            return _stream_plain_text(reply), sources
        return _stream_plain_text(get_annamary_fallback_reply(clean_query, extracted_history)), sources

    math_answer = try_evaluate_math(clean_query)
    if math_answer:
        return _stream_plain_text(math_answer), sources

    tool_context_parts: list[str] = []
    search_results: list[dict] = []

    if should_search_web(last_user_msg, use_search, extracted_history):
        sports_ctx, sports_sources = fetch_sports_live(clean_query)
        if sports_ctx:
            tool_context_parts.append(sports_ctx)
            sources.extend(sports_sources)

        weather_ctx, weather_sources = fetch_weather_live(clean_query)
        if weather_ctx:
            tool_context_parts.append(weather_ctx)
            sources.extend(weather_sources)

        if not sports_ctx and not weather_ctx:
            search_results = search_web_live(clean_query, max_results=5)
            sources.extend(
                {"title": r["title"] or r["href"], "uri": r["href"]}
                for r in search_results
                if r.get("href")
            )

    tool_context = "\n\n".join(tool_context_parts)

    if direct_fact_only:
        if tool_context:
            return _stream_plain_text(tool_context), sources
        if search_results:
            lines = [f"- **{r['title']}**: {r['body']}" for r in search_results[:4] if r.get("body")]
            return _stream_plain_text("\n".join(lines)), sources
        return _stream_plain_text(
            "Direct Fact Mode is enabled. Enable Web Search Grounding or turn off Direct Fact Mode for full conversational AI."
        ), sources

    system_prompt = _build_grounded_system_prompt(tool_context, search_results)
    chat_messages = [{"role": "system", "content": system_prompt}]
    for role, content in extracted_history[-10:]:
        chat_messages.append({"role": role, "content": content[:3500]})

    reply = _call_free_pollinations(chat_messages, images=images)
    if reply:
        return _stream_plain_text(reply), sources

    if tool_context:
        return _stream_plain_text(tool_context), sources
    if search_results:
        summary_lines = [f"- **{r['title']}**: {r['body']}" for r in search_results[:3] if r.get("body")]
        if summary_lines:
            return _stream_plain_text("Here is what I found from current web results:\n\n" + "\n".join(summary_lines)), sources

    return _stream_plain_text(
        "I couldn't reach the AI server right now. Please check your connection and try again shortly."
    ), sources


# =========================================================
# 6. OPTIONAL CLOUD ENGINE (ONLY WHEN KEYS ARE CONFIGURED)
# =========================================================


def get_cloud_response_stream(contents, tools, system_instruction: str | None = None):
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
                model=CLOUD_MODEL_NAME,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction or SYSTEM_INSTRUCTION,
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

    raise RuntimeError("ALL_KEYS_EXHAUSTED") from last_error


# =========================================================
# 7. FILE EXTRACTION HELPERS (LOW MEMORY)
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
                img.thumbnail((1280, 1280))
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
            clean_speech = re.sub(r"```[\s\S]*?```", " code block ", message["content"])
            clean_speech = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", clean_speech)
            clean_speech = re.sub(r"[#*_~`]", "", clean_speech)
            clean_speech = re.sub(r"\s+", " ", clean_speech).strip()
            speech_json = json.dumps(clean_speech).replace("</", "<\\/")

            components.html(
                f"""
                <div style="display:flex;align-items:center;gap:8px;padding-top:2px;">
                    <button id="spk_{idx}" onclick="playAudio_{idx}()" style="background:#1F2024;border:1px solid rgba(255,255,255,0.08);color:#94A3B8;border-radius:8px;padding:4px 10px;font-size:12px;cursor:pointer;display:inline-flex;align-items:center;gap:5px;">
                        Read aloud
                    </button>
                </div>
                <script>
                (function() {{
                    const fullText_{idx} = {speech_json};
                    let isPlaying_{idx} = false;
                    let session_{idx} = 0;
                    let keepAlive_{idx} = null;

                    function splitSpeech_{idx}(text, maxLen) {{
                        const chunks = [];
                        let remaining = (text || '').trim();
                        const boundaries = ['. ', '? ', '! ', '; ', ': ', ', ', ' '];
                        while (remaining.length > maxLen) {{
                            let splitAt = -1;
                            for (const b of boundaries) {{
                                const pos = remaining.lastIndexOf(b, maxLen);
                                if (pos >= maxLen * 0.45) {{
                                    splitAt = pos + b.length;
                                    break;
                                }}
                            }}
                            if (splitAt < 1) splitAt = maxLen;
                            const part = remaining.slice(0, splitAt).trim();
                            if (part) chunks.push(part);
                            remaining = remaining.slice(splitAt).trim();
                        }}
                        if (remaining) chunks.push(remaining);
                        return chunks;
                    }}

                    function resetUi_{idx}() {{
                        const btn = document.getElementById('spk_{idx}');
                        isPlaying_{idx} = false;
                        if (keepAlive_{idx}) {{
                            clearInterval(keepAlive_{idx});
                            keepAlive_{idx} = null;
                        }}
                        window.__aliaUtterance_{idx} = null;
                        if (btn) {{
                            btn.innerText = 'Read aloud';
                            btn.style.color = '#94A3B8';
                        }}
                    }}

                    window.playAudio_{idx} = function() {{
                        const btn = document.getElementById('spk_{idx}');
                        const synth = window.speechSynthesis;
                        if (!synth || !fullText_{idx}) return;

                        if (isPlaying_{idx}) {{
                            session_{idx} += 1;
                            synth.cancel();
                            resetUi_{idx}();
                            return;
                        }}

                        const activeSession = ++session_{idx};
                        synth.cancel();

                        const chunks = splitSpeech_{idx}(fullText_{idx}, 160);
                        if (!chunks.length) return;

                        let chunkIndex = 0;
                        isPlaying_{idx} = true;
                        if (btn) {{
                            btn.innerText = 'Stop audio';
                            btn.style.color = '#60A5FA';
                        }}

                        const isMobile = /Android|iPhone|iPad|iPod/i.test(navigator.userAgent);
                        if (!isMobile) {{
                            keepAlive_{idx} = setInterval(() => {{
                                if (activeSession !== session_{idx}) {{
                                    clearInterval(keepAlive_{idx});
                                    keepAlive_{idx} = null;
                                    return;
                                }}
                                if (synth.speaking && !synth.paused) {{
                                    synth.pause();
                                    synth.resume();
                                }}
                            }}, 10000);
                        }}

                        const speakNext = () => {{
                            if (activeSession !== session_{idx}) return;
                            if (chunkIndex >= chunks.length) {{
                                resetUi_{idx}();
                                return;
                            }}
                            const u = new SpeechSynthesisUtterance(chunks[chunkIndex]);
                            chunkIndex += 1;
                            window.__aliaUtterance_{idx} = u;
                            u.onend = () => {{
                                if (activeSession !== session_{idx}) return;
                                speakNext();
                            }};
                            u.onerror = (ev) => {{
                                if (activeSession !== session_{idx}) return;
                                const errCode = ev && ev.error ? ev.error : '';
                                if (errCode === 'interrupted' || errCode === 'canceled') {{
                                    resetUi_{idx}();
                                }} else {{
                                    speakNext();
                                }}
                            }};
                            synth.speak(u);
                        }};

                        setTimeout(() => {{
                            if (activeSession === session_{idx}) speakNext();
                        }}, 60);
                    }};
                }})();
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
    voice_transcript = None
    if recorded_audio is not None:
        audio_bytes = recorded_audio.getvalue()
        audio_mime = getattr(recorded_audio, "type", None) or "audio/wav"
        voice_transcript = transcribe_audio_bytes(audio_bytes)

    display_text = prompt_text
    if not display_text:
        if recorded_audio is not None and not file_names:
            display_text = f'Voice: "{voice_transcript}"' if voice_transcript else "Voice message"
        elif file_names:
            display_text = f"Attached: {', '.join(file_names)}"

    if voice_transcript:
        if prompt_text:
            model_prompt = f"{prompt_text}\n[Voice message transcript: {voice_transcript}]{doc_context}"
            clean_user_turn = extract_clean_query(f"{prompt_text} {voice_transcript}")
        else:
            model_prompt = voice_transcript + doc_context
            clean_user_turn = extract_clean_query(voice_transcript)
    else:
        model_prompt = (prompt_text or display_text) + doc_context
        clean_user_turn = extract_clean_query(prompt_text or display_text)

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

    conversation_contents = []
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
                if message.get("audio_bytes") and not voice_transcript:
                    parts.append(
                        types.Part.from_bytes(
                            data=message["audio_bytes"],
                            mime_type=message.get("audio_mime", "audio/wav"),
                        )
                    )
            if msg_text:
                parts.append(types.Part(text=msg_text))
            if parts:
                conversation_contents.append(types.Content(role=role, parts=parts))
        else:
            conversation_contents.append({"role": role, "content": msg_text})

    tools = []
    if st.session_state.use_search and HAS_GEMINI:
        tools.append(types.Tool(google_search=types.GoogleSearch()))

    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        response_placeholder.markdown('<div class="thinking-shimmer">Thinking…</div>', unsafe_allow_html=True)

        full_response = ""
        collected_sources: list[dict] = []
        seen_uris: set[str] = set()

        use_free_mode = st.session_state.offline_mode_toggle or not HAS_GEMINI or not API_KEYS
        has_audio_only = bool(audio_bytes and not prompt_text and not voice_transcript)
        extracted_history = [
            ("assistant" if m["role"] == "assistant" else "user", m.get("model_content") or m.get("content") or "")
            for m in st.session_state.messages
        ]
        annamary_active = is_annamary_context(clean_user_turn, extracted_history)
        effective_use_search = False if annamary_active else st.session_state.use_search
        effective_tools = [] if annamary_active else tools
        effective_system_instruction = (
            f"{SYSTEM_INSTRUCTION}\n\n{ANNAMARY_PERSONA_CONTEXT}" if annamary_active else SYSTEM_INSTRUCTION
        )

        if annamary_active and is_initial_annamary_intro(clean_user_turn, extracted_history):
            response_stream = _stream_plain_text(ANNAMARY_RESPONSE)
        elif use_free_mode:
            response_stream, collected_sources = get_free_grounded_response(
                conversation_contents,
                use_search=effective_use_search,
                direct_fact_only=st.session_state.offline_mode_toggle,
                images=uploaded_images,
                has_audio_only=has_audio_only,
            )
        else:
            try:
                response_stream = get_cloud_response_stream(
                    contents=conversation_contents,
                    tools=effective_tools,
                    system_instruction=effective_system_instruction,
                )
            except Exception:
                response_stream, collected_sources = get_free_grounded_response(
                    conversation_contents,
                    use_search=effective_use_search,
                    direct_fact_only=st.session_state.offline_mode_toggle,
                    images=uploaded_images,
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
                fallback_stream, collected_sources = get_free_grounded_response(
                    conversation_contents,
                    use_search=effective_use_search,
                    direct_fact_only=st.session_state.offline_mode_toggle,
                    images=uploaded_images,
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

    if annamary_active:
        collected_sources = []

    assistant_entry = {"role": "assistant", "content": full_response}
    if collected_sources:
        assistant_entry["sources"] = collected_sources

    st.session_state.messages.append(assistant_entry)
    st.rerun()
