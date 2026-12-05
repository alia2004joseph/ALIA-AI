import inspect
import io
import os
import re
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

/* Hide non-essential Streamlit chrome without touching sidebar toggle */
[data-testid="stStatusWidget"],
footer,
[data-testid="stDecoration"],
[data-testid="stToolbar"] {
    display: none !important;
    visibility: hidden !important;
}

/* Native top header bar with hamburger + ALIA AI branding */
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
}

/* Native sidebar expand/collapse hamburger button (44x44 touch target) */
[data-testid="stExpandSidebarButton"],
[data-testid="collapsedControl"] {
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    visibility: visible !important;
    margin-left: 8px !important;
}

[data-testid="stExpandSidebarButton"] button,
[data-testid="collapsedControl"] button,
[data-testid="stSidebarCollapseButton"] button {
    width: 44px !important;
    height: 44px !important;
    min-width: 44px !important;
    min-height: 44px !important;
    border-radius: 50% !important;
    background-color: #1F2024 !important;
    color: #FFFFFF !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    transition: background-color 0.15s ease !important;
}

[data-testid="stExpandSidebarButton"] button:hover,
[data-testid="collapsedControl"] button:hover,
[data-testid="stSidebarCollapseButton"] button:hover {
    background-color: #2A2B30 !important;
}

[data-testid="stExpandSidebarButton"] svg,
[data-testid="collapsedControl"] svg,
[data-testid="stSidebarCollapseButton"] svg {
    fill: #FFFFFF !important;
    color: #FFFFFF !important;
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
   ZERO-STATE ACTION SUGGESTIONS (BORDERLESS THUMB ROWS)
   ========================================================= */

.alia-starter-list {
    margin-top: 22vh;
    display: flex;
    flex-direction: column;
    gap: 6px;
    padding: 0 4px;
}

.alia-starter-list .stButton > button {
    background: transparent !important;
    background-color: transparent !important;
    border: none !important;
    box-shadow: none !important;
    color: #FFFFFF !important;
    text-align: left !important;
    justify-content: flex-start !important;
    min-height: 48px !important;
    padding: 12px 14px !important;
    font-size: 15.5px !important;
    font-weight: 400 !important;
    width: 100% !important;
    border-radius: 12px !important;
    transition: background-color 0.15s ease !important;
}

.alia-starter-list .stButton > button:hover {
    background-color: rgba(255, 255, 255, 0.06) !important;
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
   SINGLE-BORDER CHATGPT CAPSULE PILL COMPOSER
   ========================================================= */

[data-testid="stBottom"],
[data-testid="stBottom"] > div,
[data-testid="stBottomBlockContainer"] {
    background: linear-gradient(to top, #000000 72%, rgba(0, 0, 0, 0)) !important;
    border: none !important;
    box-shadow: none !important;
}

[data-testid="stChatInput"] {
    background: transparent !important;
    background-color: transparent !important;
    border: none !important;
    box-shadow: none !important;
    outline: none !important;
    padding: 0 8px 16px 8px !important;
}

[data-testid="stChatInput"] > div:not([data-testid="stChatInputContainer"]) {
    background: transparent !important;
    background-color: transparent !important;
    border: none !important;
    box-shadow: none !important;
    outline: none !important;
}

[data-testid="stChatInputContainer"] {
    background-color: #212328 !important;
    border: 1px solid rgba(255, 255, 255, 0.14) !important;
    border-radius: 28px !important;
    padding: 6px 10px !important;
    min-height: 52px !important;
    box-shadow: 0 8px 28px rgba(0, 0, 0, 0.75) !important;
    transition: border-color 0.15s ease !important;
}

[data-testid="stChatInputContainer"]:focus-within {
    border-color: rgba(255, 255, 255, 0.28) !important;
    box-shadow: 0 8px 28px rgba(0, 0, 0, 0.85) !important;
}

/* Flatten all nested BaseWeb input/textarea wrappers so only one border exists */
[data-testid="stChatInputContainer"] > div,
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

[data-testid="stChatInputContainer"] textarea {
    color: #FFFFFF !important;
    font-size: 15.5px !important;
    line-height: 1.45 !important;
    padding: 8px 4px !important;
}

[data-testid="stChatInputContainer"] textarea::placeholder {
    color: rgba(255, 255, 255, 0.48) !important;
}

/* Composer action buttons (+ upload, mic, send) */
[data-testid="stChatInputContainer"] button:not([data-testid="stChatInputSubmitButton"]) {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    color: #94A3B8 !important;
    min-width: 40px !important;
    min-height: 40px !important;
    border-radius: 50% !important;
    transition: color 0.15s ease, background-color 0.15s ease !important;
}

[data-testid="stChatInputContainer"] button:not([data-testid="stChatInputSubmitButton"]):hover {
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
    background-color: rgba(255, 255, 255, 0.12) !important;
    color: rgba(255, 255, 255, 0.4) !important;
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

if "starter_selected" not in st.session_state:
    st.session_state.starter_selected = None

if "offline_mode_toggle" not in st.session_state:
    st.session_state.offline_mode_toggle = False


def reset_conversation():
    st.session_state.messages = []
    st.session_state.starter_selected = None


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
        help="Ground answers using live Google Search or DuckDuckGo.",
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
        st.markdown(f"<div style='font-size:13px;color:#CBD5E1;padding:6px 10px;background:rgba(255,255,255,0.05);border-radius:10px;'>{preview}</div>", unsafe_allow_html=True)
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
# 5. SYSTEM INSTRUCTIONS, WEB GROUNDING & SMOLLM2-360M (CHATML)
# =========================================================

SYSTEM_INSTRUCTION = (
    "You are ALIA AI, a helpful, accurate, and conversational AI assistant. "
    "Your name is ALIA AI. You help users with programming, engineering, research, writing, "
    "explanations, problem solving, and general questions. "
    "Always identify yourself as ALIA AI when asked. If a question requires current facts, "
    "use the search results provided and never fabricate unverified data."
)

LOCAL_SYSTEM_INSTRUCTION = (
    "You are ALIA AI, a helpful, accurate, and concise AI assistant. "
    "Your name is ALIA AI. You are an artificial intelligence assistant, never a human, politician, or historical figure. "
    "Answer questions directly, factually, and clearly in plain English. "
    "If Web Search Results are provided below, base your answer strictly on those verified results and do not invent extra facts. "
    "If you cannot verify live information or do not know a fact, say so honestly instead of guessing."
)

MODEL_NAME = "gemini-2.5-flash"
LOCAL_MODEL_ID = "HuggingFaceTB/SmolLM2-360M-Instruct"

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


def search_web_ddg(query: str, max_results: int = 5) -> list[dict]:
    if not HAS_DDGS:
        return []
    clean_query = extract_clean_query(query)
    if not clean_query:
        return []
    try:
        results = []
        with DDGS(timeout=4) as ddgs:
            raw = ddgs.text(clean_query, region="wt-wt", safesearch="moderate", max_results=max_results)
            if raw:
                for item in raw:
                    title = (item.get("title") or "").strip()
                    body = (item.get("body") or item.get("snippet") or "").strip()
                    href = (item.get("href") or item.get("link") or "").strip()
                    if title or body:
                        results.append({"title": title, "body": body, "href": href})
        return results
    except Exception:
        return []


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
        intro = "I am ALIA AI, your intelligent assistant for coding, research, writing, and everyday questions. How can I help?"
        return _stream_plain_text(intro), sources

    search_results = []
    if should_search_web(last_user_msg, use_search):
        search_results = search_web_ddg(clean_query, max_results=5)
        sources = [
            {"title": r["title"] or r["href"], "uri": r["href"]}
            for r in search_results
            if r.get("href")
        ]

    if not search_results and needs_live_facts(clean_query):
        offline_notice = (
            "I couldn't reach live web search right now to verify current information for that question. "
            "Please check your connection or ensure Web Search Grounding is enabled and try again."
        )
        return _stream_plain_text(offline_notice), sources

    try:
        tokenizer, model = load_offline_model()

        system_prompt = LOCAL_SYSTEM_INSTRUCTION
        if search_results:
            snippet_lines = []
            for idx, r in enumerate(search_results, start=1):
                body = r["body"][:280]
                snippet_lines.append(f"[{idx}] {r['title']}: {body}")
            joined_snippets = "\n".join(snippet_lines)[:1600]
            system_prompt += (
                "\n\nWeb Search Results (use ONLY these verified facts for current information):\n"
                f"{joined_snippets}"
            )

        chat_messages = [{"role": "system", "content": system_prompt}]
        recent_turns = extracted_history[-6:]
        for role, content in recent_turns:
            chat_messages.append({"role": role, "content": content[:1400]})

        prompt_str = tokenizer.apply_chat_template(
            chat_messages,
            tokenize=False,
            add_generation_prompt=True,
        )
        encoded = tokenizer(prompt_str, return_tensors="pt")
        input_ids = encoded["input_ids"].to(model.device)
        attention_mask = encoded["attention_mask"].to(model.device)

        if HAS_TORCH:
            with torch.inference_mode():
                outputs = model.generate(
                    input_ids=input_ids,
                    attention_mask=attention_mask,
                    max_new_tokens=220,
                    do_sample=True,
                    temperature=0.2,
                    top_p=0.9,
                    repetition_penalty=1.15,
                    pad_token_id=tokenizer.eos_token_id,
                )
        else:
            outputs = model.generate(
                input_ids=input_ids,
                attention_mask=attention_mask,
                max_new_tokens=220,
                do_sample=True,
                temperature=0.2,
                top_p=0.9,
                repetition_penalty=1.15,
                pad_token_id=tokenizer.eos_token_id,
            )

        new_tokens = outputs[0][input_ids.shape[-1]:]
        decoded = tokenizer.decode(new_tokens, skip_special_tokens=True)
        response_text = _sanitize_local_output(decoded)

        if not response_text or len(response_text) < 3:
            if search_results:
                response_text = search_results[0]["body"] or "Here is what I found from web search."
            else:
                response_text = "I am ALIA AI. Could you share a bit more detail so I can help you accurately?"

        return _stream_plain_text(response_text), sources

    except Exception:
        if search_results:
            summary_lines = [f"- **{r['title']}**: {r['body']}" for r in search_results[:3] if r.get("body")]
            if summary_lines:
                fallback_text = "Here is what I found from web search:\n\n" + "\n".join(summary_lines)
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
# 7. FILE & AUDIO EXTRACTION HELPERS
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
# 8. ZERO-STATE STARTER SUGGESTIONS
# =========================================================

if len(st.session_state.messages) == 0:
    st.markdown('<div class="alia-starter-list">', unsafe_allow_html=True)
    if st.button("Create an image or sticker concept", key="sug_img", use_container_width=True):
        st.session_state.starter_selected = "Create a vivid, creative visual concept description for an artistic sticker design."
        st.rerun()
    if st.button("Write or edit an introduction", key="sug_write", use_container_width=True):
        st.session_state.starter_selected = "Help me write and refine a crisp, engaging introduction for a technology article."
        st.rerun()
    if st.button("Code review or debugging tips", key="sug_code", use_container_width=True):
        st.session_state.starter_selected = "What are best practices for building real-time streaming APIs with clean error handling?"
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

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

if not prompt_text and not attached_files and recorded_audio is None and st.session_state.starter_selected:
    prompt_text = st.session_state.starter_selected
    st.session_state.starter_selected = None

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

    # Build Gemini & fallback conversation payloads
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
                st.toast("Switching to SmolLM2-360M local mode with web grounding...")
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
