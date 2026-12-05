import os
import streamlit as st
import streamlit.components.v1 as components
from PIL import Image

try:
    from google import genai
    from google.genai import types
    HAS_GEMINI = True
except Exception:
    HAS_GEMINI = False

try:
    from huggingface_hub import hf_hub_download
    from llama_cpp import Llama
    HAS_LLAMA = True
except Exception:
    HAS_LLAMA = False

# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="ALIA AI",
    page_icon="A",
    layout="wide",
    initial_sidebar_state="auto",
)

# =========================================================
# 2. CHATGPT-STYLE CUSTOM CSS (UNCLIPPED INPUT & TOP CONTROLS)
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

[data-testid="stStatusWidget"],
footer,
[data-testid="manage-app-button"] {
    display: none !important;
    visibility: hidden !important;
}

.block-container {
    max-width: 760px;
    padding-top: 0.5rem;
    padding-bottom: 9.5rem !important;
}

[data-testid="stMain"] p,
[data-testid="stMain"] li,
[data-testid="stMain"] h1,
[data-testid="stMain"] h2,
[data-testid="stMain"] h3 {
    color: #FFFFFF !important;
}

/* =========================================================
   TOP NAV BAR (LEFT: HAMBURGER + ALIA AI, RIGHT: OFFLINE TOGGLE + CHAT)
   ========================================================= */

.top-nav-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 8px 4px 12px 4px;
    background-color: #000000 !important;
    width: 100%;
}

.top-nav-left {
    display: flex;
    align-items: center;
    gap: 12px;
}

.top-nav-right {
    display: flex;
    align-items: center;
    gap: 8px;
}

.top-nav-title {
    font-size: 19px;
    font-weight: 700;
    color: #FFFFFF !important;
    letter-spacing: -0.02em;
    user-select: none;
}

.nav-circle-btn {
    width: 40px;
    height: 40px;
    border-radius: 50%;
    background-color: #1F2024;
    border: none;
    color: rgba(255, 255, 255, 0.85);
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    transition: background-color 0.15s ease;
}

.nav-circle-btn:hover {
    background-color: #2A2B30;
    color: #FFFFFF;
}

/* SIDEBAR DRAWER */
[data-testid="stSidebar"] {
    background-color: #121316 !important;
    border-right: 1px solid rgba(255, 255, 255, 0.05) !important;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
}

[data-testid="stSidebar"] .stButton button {
    background-color: rgba(255, 255, 255, 0.05) !important;
    color: #FFFFFF !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 24px !important;
    font-weight: 500 !important;
    min-height: 42px;
}

/* CHAT MESSAGES */
[data-testid="stChatMessage"] {
    background-color: transparent !important;
    border: none !important;
    padding: 0.6rem 0 !important;
    margin-bottom: 0.5rem !important;
}

[data-testid="stChatMessage"] p {
    color: #FFFFFF !important;
    font-size: 15.5px !important;
    line-height: 1.7 !important;
}

/* =========================================================
   ZERO-STATE ACTION SUGGESTIONS
   ========================================================= */

.whatsapp-action-list {
    margin-top: 38vh;
    display: flex;
    flex-direction: column;
    gap: 12px;
    padding: 0 4px;
}

/* =========================================================
   FLOATING CAPSULE PILL COMPOSER (UNCLIPPED 3-COLUMN LAYOUT)
   ========================================================= */

.st-key-bottom_bar {
    position: fixed !important;
    bottom: 0 !important;
    left: 0 !important;
    right: 0 !important;
    z-index: 9999 !important;
    background: linear-gradient(180deg, transparent 0%, rgba(0,0,0,0.92) 25%, #000000 100%) !important;
    padding: 12px 14px 22px 14px !important;
    margin-bottom: env(safe-area-inset-bottom, 8px) !important;
    pointer-events: none !important;
}

.st-key-bottom_bar [data-testid="stForm"] {
    pointer-events: auto !important;
    display: flex !important;
    flex-direction: row !important;
    align-items: center !important;
    max-width: 760px !important;
    width: 100% !important;
    margin: 0 auto !important;
    background-color: #212328 !important;
    background: #212328 !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 9999px !important;
    padding: 6px 12px !important;
    box-sizing: border-box !important;
    box-shadow: 0 10px 35px rgba(0, 0, 0, 0.9) !important;
}

.st-key-bottom_bar [data-testid="stVerticalBlock"],
.st-key-bottom_bar [data-testid="stForm"] > div {
    width: 100% !important;
    padding: 0 !important;
    margin: 0 !important;
}

.st-key-bottom_bar [data-testid="stHorizontalBlock"] {
    display: flex !important;
    flex-direction: row !important;
    flex-wrap: nowrap !important;
    align-items: center !important;
    justify-content: space-between !important;
    width: 100% !important;
    gap: 8px !important;
    margin: 0 !important;
    padding: 0 !important;
}

/* Column 1: Plus Attachment Button */
.st-key-bottom_bar [data-testid="column"]:nth-of-type(1) {
    flex: 0 0 36px !important;
    width: 36px !important;
    min-width: 36px !important;
    max-width: 36px !important;
    padding: 0 !important;
}

.st-key-attach_menu button {
    background: transparent !important;
    color: #94A3B8 !important;
    border: none !important;
    border-radius: 50% !important;
    width: 36px !important;
    height: 36px !important;
    min-width: 36px !important;
    padding: 0 !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    font-size: 22px !important;
    font-weight: 300 !important;
}

.st-key-attach_menu button svg {
    display: none !important;
}

/* Column 2: Text Input (Expansive width so no clipping occurs) */
.st-key-bottom_bar [data-testid="column"]:nth-of-type(2) {
    flex: 1 1 auto !important;
    width: 1% !important;
    min-width: 0 !important;
    padding: 0 6px !important;
}

.st-key-bottom_bar [data-testid="stTextInput"],
.st-key-bottom_bar [data-baseweb="input"] {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0 !important;
    width: 100% !important;
}

.st-key-bottom_bar input[type="text"] {
    background: transparent !important;
    color: #FFFFFF !important;
    border: none !important;
    font-size: 15.5px !important;
    padding: 6px 4px !important;
    width: 100% !important;
    outline: none !important;
}

.st-key-bottom_bar input[type="text"]::placeholder {
    color: rgba(255, 255, 255, 0.45) !important;
}

/* Column 3: Actions Group (Mic + Send combined to prevent right-side clipping) */
.st-key-bottom_bar [data-testid="column"]:nth-of-type(3) {
    flex: 0 0 80px !important;
    width: 80px !important;
    min-width: 80px !important;
    max-width: 80px !important;
    padding: 0 !important;
}

.st-key-bottom_bar [data-testid="column"]:nth-of-type(3) [data-testid="stHorizontalBlock"] {
    display: flex !important;
    flex-direction: row !important;
    align-items: center !important;
    justify-content: flex-end !important;
    gap: 6px !important;
}

.st-key-btn_mic button {
    background: transparent !important;
    color: #94A3B8 !important;
    border: none !important;
    border-radius: 50% !important;
    width: 36px !important;
    height: 36px !important;
    min-width: 36px !important;
    padding: 0 !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    font-size: 16px !important;
    cursor: pointer !important;
}

.st-key-btn_mic button:hover {
    color: #FFFFFF !important;
}

.st-key-btn_send button {
    background-color: #2563EB !important;
    background: #2563EB !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 50% !important;
    width: 38px !important;
    height: 38px !important;
    min-width: 38px !important;
    padding: 0 !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    cursor: pointer !important;
}

.st-key-btn_send button:hover {
    background-color: #3B82F6 !important;
}

.st-key-btn_send button p,
.st-key-btn_send button span {
    color: #FFFFFF !important;
    font-size: 14px !important;
    font-weight: 700 !important;
    margin: 0 !important;
}

@media (max-width: 640px) {
    .st-key-bottom_bar {
        padding-left: 8px !important;
        padding-right: 8px !important;
    }
}

.pending-image-badge {
    display: inline-flex;
    align-items: center;
    background-color: #212328;
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 20px;
    padding: 4px 12px;
    font-size: 12px;
    color: rgba(255, 255, 255, 0.8) !important;
    margin-bottom: 6px;
}
</style>
""",
    unsafe_allow_html=True,
)

# =========================================================
# 3. RESILIENT GEMINI API KEY DETECTION
# =========================================================


def load_api_keys() -> list[str]:
    keys = []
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

# =========================================================
# 4. SESSION STATE
# =========================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "current_key_index" not in st.session_state:
    st.session_state.current_key_index = 0

if "pending_image" not in st.session_state:
    st.session_state.pending_image = None

if "use_search" not in st.session_state:
    st.session_state.use_search = True

if "starter_selected" not in st.session_state:
    st.session_state.starter_selected = None

if "offline_mode_toggle" not in st.session_state:
    st.session_state.offline_mode_toggle = False

# =========================================================
# 5. SYSTEM INSTRUCTION & OFFLINE LLM LOADER
# =========================================================

SYSTEM_INSTRUCTION = """
You are ALIA AI.

You are a professional, intelligent and helpful AI assistant.

Your name is ALIA AI.

You help users with:
- programming
- engineering
- learning
- research
- writing
- explanations
- problem solving
- general questions

When the user appears to be a beginner,
explain concepts clearly and step by step.

When writing code:
- use readable code
- use proper formatting
- avoid unnecessary complexity
- explain important parts when useful

If a question requires current information,
use the available web search tool when possible.

Never pretend information is current if you have not verified it.

Be professional, clear and conversational.
"""

MODEL_NAME = "gemini-2.5-flash"


@st.cache_resource
def load_offline_model():
    if not HAS_LLAMA:
        raise ImportError("llama-cpp-python or huggingface_hub is not installed.")
    model_path = hf_hub_download(
        repo_id="HuggingFaceTB/SmolLM2-135M-Instruct-GGUF",
        filename="smollm2-135m-instruct-q4_k_m.gguf",
    )
    return Llama(model_path=model_path, n_ctx=2048, n_threads=2, verbose=False)


def get_offline_response(conversation):
    try:
        if not HAS_LLAMA:
            raise ImportError("Offline package dependencies (llama-cpp-python) are not available.")
        llm = load_offline_model()
        prompt = ""
        for msg in conversation:
            role = (
                msg.role
                if hasattr(msg, "role")
                else msg.get("role", "user")
            )
            parts = (
                msg.parts
                if hasattr(msg, "parts")
                else msg.get("parts", [types.Part(text=msg.get("content", ""))]) if HAS_GEMINI else [{"text": msg.get("content", "")}]
            )
            text = ""
            for p in parts:
                if hasattr(p, "text") and p.text:
                    text += p.text
                elif isinstance(p, dict) and p.get("text"):
                    text += p.get("text")
            if role == "user":
                prompt += f"<|im_start|>user\n{text}<|im_end|>\n"
            elif role in ("model", "assistant"):
                prompt += f"<|im_start|>assistant\n{text}<|im_end|>\n"
        prompt += "<|im_start|>assistant\n"

        output = llm(
            prompt,
            max_tokens=512,
            stop=["<|im_end|>"],
            echo=False,
            stream=True,
        )
        for chunk in output:
            text_chunk = chunk["choices"][0]["text"]
            if text_chunk:
                yield types.GenerateContentResponse(
                    candidates=[
                        types.Candidate(
                            content=types.Content(
                                parts=[types.Part(text=text_chunk)], role="model"
                            )
                        )
                    ]
                ) if HAS_GEMINI else {"text": text_chunk}
    except Exception as e:
        fallback_msg = f"🔌 Offline Mode (SmolLM2): {e}"
        if HAS_GEMINI:
            yield types.GenerateContentResponse(
                candidates=[
                    types.Candidate(
                        content=types.Content(
                            parts=[types.Part(text=fallback_msg)], role="model"
                        )
                    )
                ]
            )
        else:
            yield {"text": fallback_msg}


def get_text_response(conversation, tools):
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
                contents=conversation,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION, tools=tools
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


def get_image_response(prompt, image, tools):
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
                contents=[prompt, image],
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION, tools=tools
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
# 6. SIDEBAR DRAWER
# =========================================================

with st.sidebar:
    st.markdown('<div class="top-brand">ALIA AI</div>', unsafe_allow_html=True)
    st.caption("Intelligent Assistant")

    if st.button("＋ New Chat", use_container_width=True, key="sidebar_new_chat"):
        st.session_state.messages = []
        st.session_state.pending_image = None
        st.session_state.starter_selected = None
        st.rerun()

    st.divider()
    st.subheader("⚙️ Settings")
    st.session_state.offline_mode_toggle = st.toggle(
        "🔌 Offline Mode (SmolLM2)",
        value=st.session_state.offline_mode_toggle,
        help="Use local quantized LLM (SmolLM2-135M) when offline or API quotas run out.",
        key="offline_mode_toggle_input",
    )

    st.divider()
    st.caption("ALIA AI • Powered by Gemini & SmolLM2")
    st.caption("AI can make mistakes. Verify important information.")

# Sync toggle state
st.session_state.offline_mode_toggle = st.session_state.get("offline_mode_toggle_input", st.session_state.offline_mode_toggle)

# =========================================================
# 7. TOP BAR: [ ≡ ]  ALIA AI   [ 🔌 Offline Switch ] [ 💬 ]
# =========================================================

is_offline_active = st.session_state.offline_mode_toggle

st.markdown(
    f"""
    <div class="top-nav-bar">
        <div class="top-nav-left">
            <button id="hamburger-menu-btn" class="nav-circle-btn" title="Open sidebar">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <line x1="3" y1="12" x2="21" y2="12"></line>
                    <line x1="3" y1="6" x2="21" y2="6"></line>
                    <line x1="3" y1="18" x2="21" y2="18"></line>
                </svg>
            </button>
            <span class="top-nav-title">ALIA AI</span>
        </div>
        <div class="top-nav-right">
            <button id="offline-switch-btn" class="nav-circle-btn" title="Toggle Offline Mode" style="background-color: {'#2563EB' if is_offline_active else '#1F2024'}; color: {'#FFFFFF' if is_offline_active else '#94A3B8'}; font-size: 13px; font-weight: 600; width: auto; padding: 0 12px; border-radius: 20px;">
                {'🔌 Offline' if is_offline_active else '⚡ Online'}
            </button>
            <button id="new-chat-top-btn" class="nav-circle-btn" title="New chat">
                <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path>
                </svg>
            </button>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# =========================================================
# 8. WELCOME ZERO-STATE: PURE TEXT ROWS
# =========================================================

if len(st.session_state.messages) == 0:
    components.html(
        """
        <div style="font-family:'Plus Jakarta Sans',sans-serif;background:transparent;padding:0 4px;margin-top:34vh;">
            <div onclick="selectPrompt('Create a vivid, creative visual concept description for an artistic sticker design.')" style="display:flex;align-items:center;gap:14px;padding:12px 4px;cursor:pointer;">
                <span style="font-size:20px;width:28px;text-align:center;">🖼️</span>
                <span style="font-size:16px;color:#FFFFFF;font-weight:400;letter-spacing:-0.01em;">Create an image or sticker</span>
            </div>
            <div onclick="selectPrompt('Help me write and refine a crisp, engaging introduction for a technology article.')" style="display:flex;align-items:center;gap:14px;padding:12px 4px;cursor:pointer;">
                <span style="font-size:20px;width:28px;text-align:center;">✏️</span>
                <span style="font-size:16px;color:#FFFFFF;font-weight:400;letter-spacing:-0.01em;">Write or edit</span>
            </div>
            <div onclick="selectPrompt('What are best practices for building real-time streaming APIs with clean error handling?')" style="display:flex;align-items:center;gap:14px;padding:12px 4px;cursor:pointer;">
                <span style="font-size:20px;width:28px;text-align:center;">⟨ ⟩</span>
                <span style="font-size:16px;color:#FFFFFF;font-weight:400;letter-spacing:-0.01em;">Code review or debug</span>
            </div>
        </div>
        <script>
        function selectPrompt(text) {
            try {
                const parentDoc = window.parent.document;
                const inputEl = parentDoc.querySelector('.st-key-bottom_bar input[type="text"]');
                if (inputEl) {
                    inputEl.value = text;
                    inputEl.dispatchEvent(new Event('input', { bubbles: true }));
                    inputEl.dispatchEvent(new Event('change', { bubbles: true }));
                    const sendBtn = parentDoc.querySelector('.st-key-btn_send button');
                    if (sendBtn) sendBtn.click();
                }
            } catch(e) {}
        }
        </script>
        """,
        height=180,
    )

# =========================================================
# 9. DISPLAY CHAT HISTORY & READ-ALOUD CONTROLS
# =========================================================

for idx, message in enumerate(st.session_state.messages):
    with st.chat_message(message["role"]):
        if message.get("image") is not None:
            st.image(message["image"], use_container_width=True)
        st.markdown(message["content"])

        if message["role"] == "assistant" and message["content"]:
            clean_speech = (
                message["content"]
                .replace("```", " ")
                .replace("`", "")
                .replace("#", "")
                .replace("*", "")
                .replace("\n", " ")
            )
            escaped_speech = clean_speech.replace("'", "\\'").replace('"', '\\"')[:500]

            components.html(
                f"""
                <div style="display:flex;align-items:center;gap:8px;padding-top:2px;">
                    <button id="spk_{idx}" onclick="playAudio_{idx}()" style="background:#212328;border:none;color:#94A3B8;border-radius:6px;padding:3px 8px;font-size:11px;cursor:pointer;display:inline-flex;align-items:center;gap:4px;">
                        🔊 Read aloud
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
                        btn.innerHTML = '🔊 Read aloud';
                        btn.style.color = '#94A3B8';
                        return;
                    }}
                    window.speechSynthesis.cancel();
                    const u = new SpeechSynthesisUtterance('{escaped_speech}');
                    u.onend = () => {{ isPlaying_{idx} = false; btn.innerHTML = '🔊 Read aloud'; btn.style.color = '#94A3B8'; }};
                    u.onerror = () => {{ isPlaying_{idx} = false; btn.innerHTML = '🔊 Read aloud'; btn.style.color = '#94A3B8'; }};
                    window.speechSynthesis.speak(u);
                    isPlaying_{idx} = true;
                    btn.innerHTML = '⏹️ Stop';
                    btn.style.color = '#60A5FA';
                }}
                </script>
                """,
                height=26,
            )

# =========================================================
# 10. FLOATING CAPSULE PILL COMPOSER (3-COLUMN LAYOUT)
# =========================================================

bottom_bar = st.container(key="bottom_bar")

with bottom_bar:
    if st.session_state.pending_image is not None:
        badge_col, remove_col = st.columns([0.88, 0.12])
        with badge_col:
            st.markdown(
                '<div class="pending-image-badge">🖼️ Image attached</div>',
                unsafe_allow_html=True,
            )
        with remove_col:
            if st.button("Remove", key="remove_pending_image"):
                st.session_state.pending_image = None
                st.rerun()

    with st.form(key="chat_form", clear_on_submit=True, border=False):
        attach_col, input_col, actions_col = st.columns([0.08, 0.78, 0.14])

        with attach_col:
            with st.popover("+", key="attach_menu"):
                st.markdown("**Add photos & files**")
                popover_file = st.file_uploader(
                    "Upload files",
                    type=["png", "jpg", "jpeg"],
                    label_visibility="collapsed",
                    key="popover_uploader",
                )
                if popover_file is not None:
                    st.session_state.pending_image = Image.open(popover_file)

                st.divider()
                st.markdown("**Web search**")
                st.toggle(
                    "Enable search",
                    key="use_search",
                    label_visibility="collapsed",
                )

        with input_col:
            prompt_text = st.text_input(
                "Ask ALIA AI",
                placeholder="Ask ALIA AI",
                label_visibility="collapsed",
                key="chat_user_input",
            )

        with actions_col:
            mic_col, send_col = st.columns(2)
            with mic_col:
                mic_clicked = st.form_submit_button(
                    "🎙️",
                    key="btn_mic",
                    help="Voice dictation",
                    use_container_width=True,
                )
            with send_col:
                send_clicked = st.form_submit_button(
                    "ıll",
                    key="btn_send",
                    help="Send message",
                    use_container_width=True,
                )

    # JavaScript Interactivity: Wire top buttons, offline toggle sync, voice dictation
    components.html(
        """
        <script>
        function initAliaInteractivity() {
            try {
                const parentDoc = window.parent.document;
                if (!parentDoc) return;

                const hamburgerBtn = parentDoc.getElementById('hamburger-menu-btn');
                if (hamburgerBtn && !hamburgerBtn._wired) {
                    hamburgerBtn._wired = true;
                    hamburgerBtn.onclick = (e) => {
                        e.preventDefault();
                        const collapseBtn = parentDoc.querySelector('[data-testid="stSidebarCollapsedControl"] button') ||
                                            parentDoc.querySelector('[data-testid="stSidebarCollapseButton"]') ||
                                            parentDoc.querySelector('button[kind="header"]');
                        if (collapseBtn) {
                            collapseBtn.click();
                        } else {
                            const sidebar = parentDoc.querySelector('[data-testid="stSidebar"]');
                            if (sidebar) {
                                const currentTransform = window.getComputedStyle(sidebar).transform;
                                sidebar.style.transform = (currentTransform && currentTransform !== 'none') ? 'none' : 'translateX(-100%)';
                            }
                        }
                    };
                }

                const offlineSwitchBtn = parentDoc.getElementById('offline-switch-btn');
                if (offlineSwitchBtn && !offlineSwitchBtn._wired) {
                    offlineSwitchBtn._wired = true;
                    offlineSwitchBtn.onclick = (e) => {
                        e.preventDefault();
                        // Find the sidebar toggle checkbox and click it
                        const sidebarToggle = parentDoc.querySelector('[data-testid="stSidebar"] input[type="checkbox"]') ||
                                                parentDoc.querySelector('input[aria-label*="Offline"]');
                        if (sidebarToggle) {
                            sidebarToggle.click();
                            setTimeout(() => window.parent.location.reload(), 300);
                        } else {
                            // Toggle via cookie or rerun
                            window.parent.location.reload();
                        }
                    };
                }

                const newChatTopBtn = parentDoc.getElementById('new-chat-top-btn');
                if (newChatTopBtn && !newChatTopBtn._wired) {
                    newChatTopBtn._wired = true;
                    newChatTopBtn.onclick = (e) => {
                        e.preventDefault();
                        const newChatSidebar = parentDoc.querySelector('.st-key-sidebar_new_chat button') ||
                                                parentDoc.querySelector('[data-testid="stSidebar"] button');
                        if (newChatSidebar) {
                            newChatSidebar.click();
                        } else {
                            window.parent.location.reload();
                        }
                    };
                }

                const micSubmitBtn = parentDoc.querySelector('.st-key-btn_mic button');
                const inputEl = parentDoc.querySelector('.st-key-bottom_bar input[type="text"]');
                if (micSubmitBtn && inputEl && !micSubmitBtn._dictateWired) {
                    micSubmitBtn._dictateWired = true;
                    let recognition = null;
                    let isListening = false;

                    micSubmitBtn.onclick = (e) => {
                        e.preventDefault();
                        e.stopPropagation();

                        const SpeechRec = window.parent.SpeechRecognition || window.parent.webkitSpeechRecognition;
                        if (!SpeechRec) {
                            alert('Voice dictation is supported in Chrome, Edge, and Safari.');
                            return;
                        }

                        if (isListening) {
                            if (recognition) recognition.stop();
                            isListening = false;
                            micSubmitBtn.style.color = '#94A3B8';
                            micSubmitBtn.style.transform = 'scale(1)';
                            return;
                        }

                        recognition = new SpeechRec();
                        recognition.continuous = false;
                        recognition.interimResults = true;
                        recognition.lang = 'en-US';

                        recognition.onstart = () => {
                            isListening = true;
                            micSubmitBtn.style.color = '#60A5FA';
                            micSubmitBtn.style.transform = 'scale(1.2)';
                        };

                        recognition.onresult = (ev) => {
                            let transcript = '';
                            for (let i = ev.resultIndex; i < ev.results.length; ++i) {
                                transcript += ev.results[i][0].transcript;
                            }
                            if (transcript) {
                                inputEl.value = (inputEl.value ? inputEl.value + ' ' + transcript : transcript).trim();
                                inputEl.dispatchEvent(new Event('input', { bubbles: true }));
                                inputEl.dispatchEvent(new Event('change', { bubbles: true }));
                            }
                        };

                        recognition.onend = () => {
                            isListening = false;
                            micSubmitBtn.style.color = '#94A3B8';
                            micSubmitBtn.style.transform = 'scale(1)';
                        };

                        recognition.onerror = () => {
                            isListening = false;
                            micSubmitBtn.style.color = '#94A3B8';
                            micSubmitBtn.style.transform = 'scale(1)';
                        };

                        recognition.start();
                    };
                }
            } catch (err) {}
        }

        setTimeout(initAliaInteractivity, 200);
        setInterval(initAliaInteractivity, 700);
        </script>
        """,
        height=0,
    )

# =========================================================
# 11. HANDLE SUBMISSION WITH AUTO-FALLBACK TO OFFLINE MODE
# =========================================================

final_prompt = None

if st.session_state.starter_selected:
    final_prompt = st.session_state.starter_selected
    st.session_state.starter_selected = None
elif (send_clicked or mic_clicked) and prompt_text and prompt_text.strip():
    final_prompt = prompt_text.strip()

if final_prompt:
    image_to_show = st.session_state.pending_image

    user_message = {"role": "user", "content": final_prompt}
    if image_to_show is not None:
        user_message["image"] = image_to_show

    st.session_state.messages.append(user_message)
    st.session_state.pending_image = None

    with st.chat_message("user"):
        if image_to_show is not None:
            st.image(image_to_show, use_container_width=True)
        st.markdown(final_prompt)

    conversation = []
    for message in st.session_state.messages:
        role = "model" if message["role"] == "assistant" else message["role"]
        conversation.append(
            types.Content(role=role, parts=[types.Part(text=message["content"])]) if HAS_GEMINI else {"role": role, "content": message["content"]}
        )

    tools = []
    if st.session_state.use_search and HAS_GEMINI:
        tools.append(types.Tool(google_search=types.GoogleSearch()))

    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        full_response = ""

        try:
            is_offline = st.session_state.offline_mode_toggle or not HAS_GEMINI or not API_KEYS

            if is_offline:
                response_stream = get_offline_response(conversation)
            else:
                try:
                    if image_to_show is not None:
                        response_stream = get_image_response(
                            prompt=final_prompt, image=image_to_show, tools=tools
                        )
                    else:
                        response_stream = get_text_response(
                            conversation=conversation, tools=tools
                        )
                except Exception as api_err:
                    # AUTO-SWITCH TO OFFLINE MODE ON GEMINI FAILURE/QUOTA/MISSING PACKAGE
                    st.toast("⚡ Switching to Offline Mode (SmolLM2)...")
                    response_stream = get_offline_response(conversation)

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
                if chunk_text:
                    full_response += chunk_text
                    response_placeholder.markdown(full_response + "▌")

            if full_response:
                response_placeholder.markdown(full_response)
            else:
                full_response = "ALIA AI generated an empty response. Please try again."
                response_placeholder.markdown(full_response)

        except Exception as error:
            # Fallback to offline mode automatically on any error
            try:
                response_stream = get_offline_response(conversation)
                for chunk in response_stream:
                    chunk_text = ""
                    if hasattr(chunk, "text") and chunk.text:
                        chunk_text = chunk.text
                    elif isinstance(chunk, dict) and chunk.get("text"):
                        chunk_text = chunk.get("text")
                    if chunk_text:
                        full_response += chunk_text
                        response_placeholder.markdown(full_response + "▌")
                if full_response:
                    response_placeholder.markdown(full_response)
            except Exception:
                full_response = "ALIA AI encountered an error. Please try again."
                response_placeholder.markdown(full_response)

    st.session_state.messages.append({"role": "assistant", "content": full_response})
    st.rerun()
