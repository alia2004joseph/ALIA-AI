import os
import streamlit as st
import streamlit.components.v1 as components
from google import genai
from google.genai import types
from PIL import Image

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
# 2. CHATGPT-STYLE CUSTOM CSS MATCHING EXACT SCREENSHOT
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

/* HIDE DEFAULT STREAMLIT TOP BAR (Share, Star, Edit, GitHub, Deploy) */
header[data-testid="stHeader"],
[data-testid="stHeader"],
.stAppHeader {
    display: none !important;
    visibility: hidden !important;
    height: 0 !important;
    margin: 0 !important;
    padding: 0 !important;
}

/* HIDE STREAMLIT CLOUD BADGE & OVERLAYS */
[data-testid="manage-app-button"],
.viewerBadge_container__1QSob,
[class*="viewerBadge"],
[data-testid="stStatusWidget"],
#manage-app-button,
footer {
    display: none !important;
    visibility: hidden !important;
    opacity: 0 !important;
    pointer-events: none !important;
}

/* HIDE DEFAULT COLLAPSE CONTROL (REPLACED BY OUR HEADER BUTTON) */
[data-testid="stSidebarCollapsedControl"] {
    display: none !important;
}

.block-container {
    max-width: 760px;
    padding-top: 0.25rem;
    padding-bottom: 6rem;
}

[data-testid="stMain"] p,
[data-testid="stMain"] li,
[data-testid="stMain"] h1,
[data-testid="stMain"] h2,
[data-testid="stMain"] h3 {
    color: #FFFFFF !important;
}

/* =========================================================
   TOP NAV BAR (IDENTICAL TO REFERENCE SCREENSHOT)
   Left: [ ≡ ]  ALIA AI          Right: [ 💬 ]
   ========================================================= */

.top-nav-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 6px 4px 10px 4px;
    background-color: #000000 !important;
    width: 100%;
}

.top-nav-left {
    display: flex;
    align-items: center;
    gap: 12px;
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
    transition: background-color 0.15s ease, color 0.15s ease;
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

[data-testid="stSidebar"] .stButton button:hover {
    background-color: rgba(255, 255, 255, 0.1) !important;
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

[data-testid="stChatMessage"] pre {
    background-color: #121316 !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 12px !important;
    padding: 14px !important;
    font-family: 'JetBrains Mono', monospace !important;
}

[data-testid="stChatMessage"] code {
    font-family: 'JetBrains Mono', monospace !important;
    color: #E2E8F0 !important;
}

/* =========================================================
   VERTICAL ACTION SUGGESTIONS (EXACT REFERENCE SCREENSHOT)
   NO BORDER, NO WHITE BOXES — PURE TRANSPARENT TEXT ROWS
   ========================================================= */

.action-list {
    margin-top: 36vh;
    display: flex;
    flex-direction: column;
    gap: 2px;
    margin-bottom: 12px;
}

.action-list div[data-testid="stButton"] {
    margin: 0 !important;
    padding: 0 !important;
}

.action-list button,
.action-list [data-testid="baseButton-secondary"],
.action-list [data-testid="stBaseButton-secondary"],
.action-list button[kind="secondary"],
div.action-list .stButton > button {
    background: transparent !important;
    background-color: transparent !important;
    border: none !important;
    border-width: 0 !important;
    outline: none !important;
    box-shadow: none !important;
    color: #FFFFFF !important;
    text-align: left !important;
    justify-content: flex-start !important;
    padding: 10px 12px !important;
    border-radius: 12px !important;
    width: 100% !important;
    min-height: 44px !important;
    transition: background-color 0.15s ease !important;
}

.action-list button:hover {
    background: rgba(255, 255, 255, 0.06) !important;
    background-color: rgba(255, 255, 255, 0.06) !important;
}

.action-list button p,
.action-list button span {
    color: rgba(255, 255, 255, 0.92) !important;
    font-size: 15px !important;
    font-weight: 500 !important;
    margin: 0 !important;
    text-align: left !important;
}

/* =========================================================
   FLOATING CAPSULE PILL COMPOSER (EXACT REFERENCE SCREENSHOT)
   [+] [Ask ALIA AI] [🎙️] [ıll]
   NEVER ENLARGES, NEVER STACKS, FLOATS 14PX ABOVE BOTTOM
   ========================================================= */

.st-key-bottom_bar {
    position: fixed !important;
    bottom: 14px !important;
    left: 0 !important;
    right: 0 !important;
    z-index: 9999 !important;
    background: transparent !important;
    padding: 0 12px !important;
    margin-bottom: env(safe-area-inset-bottom, 8px) !important;
    pointer-events: none !important;
}

/* Outer Capsule Pill: #212328 with rounded full */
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
    padding: 4px 6px !important;
    box-sizing: border-box !important;
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.75) !important;
}

/* Prevent internal blocks from overflowing or wrapping */
.st-key-bottom_bar [data-testid="stVerticalBlock"],
.st-key-bottom_bar [data-testid="stForm"] > div {
    width: 100% !important;
    padding: 0 !important;
    margin: 0 !important;
    gap: 0 !important;
}

.st-key-bottom_bar [data-testid="stHorizontalBlock"] {
    display: flex !important;
    flex-direction: row !important;
    flex-wrap: nowrap !important;
    align-items: center !important;
    justify-content: space-between !important;
    width: 100% !important;
    gap: 2px !important;
    margin: 0 !important;
    padding: 0 !important;
}

/* SLOT 1: Far Left "+" attach button */
.st-key-bottom_bar [data-testid="column"]:nth-of-type(1) {
    flex: 0 0 36px !important;
    width: 36px !important;
    min-width: 36px !important;
    max-width: 36px !important;
    padding: 0 !important;
    margin: 0 !important;
}

.st-key-attach_menu button,
.st-key-attach_menu [data-testid="baseButton-secondary"],
.st-key-attach_menu [data-testid="stBaseButton-secondary"] {
    background: transparent !important;
    background-color: transparent !important;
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
    box-shadow: none !important;
    font-size: 21px !important;
    font-weight: 300 !important;
    line-height: 1 !important;
}

.st-key-attach_menu button:hover {
    background-color: rgba(255, 255, 255, 0.08) !important;
    color: #FFFFFF !important;
}

/* HIDE POPOVER CHEVRON DOWN SVG ("+ v" -> "+") */
.st-key-attach_menu button svg,
[data-testid="stPopover"] button svg,
[data-testid="stPopoverButton"] svg {
    display: none !important;
}

/* SLOT 2: Center Text Input (flexible) */
.st-key-bottom_bar [data-testid="column"]:nth-of-type(2) {
    flex: 1 1 auto !important;
    width: 1% !important;
    min-width: 0 !important;
    padding: 0 4px !important;
    margin: 0 !important;
}

.st-key-bottom_bar [data-testid="stTextInput"],
.st-key-bottom_bar [data-testid="stTextInput"] > div,
.st-key-bottom_bar [data-testid="stTextInputRootElement"],
.st-key-bottom_bar [data-baseweb="base-input"],
.st-key-bottom_bar [data-baseweb="input"] {
    background: transparent !important;
    background-color: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0 !important;
    width: 100% !important;
    min-width: 0 !important;
}

.st-key-bottom_bar input[type="text"] {
    background: transparent !important;
    background-color: transparent !important;
    color: #FFFFFF !important;
    border: none !important;
    font-size: 15px !important;
    padding: 6px 4px !important;
    width: 100% !important;
    min-width: 0 !important;
    outline: none !important;
}

.st-key-bottom_bar input[type="text"]::placeholder {
    color: #6B7280 !important;
}

/* SLOT 3: Microphone Button */
.st-key-bottom_bar [data-testid="column"]:nth-of-type(3) {
    flex: 0 0 34px !important;
    width: 34px !important;
    min-width: 34px !important;
    max-width: 34px !important;
    padding: 0 !important;
    margin: 0 !important;
}

.st-key-btn_mic button,
.st-key-btn_mic [data-testid="baseButton-secondaryFormSubmit"],
.st-key-btn_mic [data-testid="stBaseButton-secondaryFormSubmit"] {
    background: transparent !important;
    background-color: transparent !important;
    color: #94A3B8 !important;
    border: none !important;
    border-radius: 50% !important;
    width: 34px !important;
    height: 34px !important;
    min-width: 34px !important;
    padding: 0 !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    cursor: pointer !important;
    box-shadow: none !important;
    font-size: 16px !important;
    transition: transform 0.15s ease, color 0.15s ease !important;
}

.st-key-btn_mic button:hover {
    background-color: rgba(255, 255, 255, 0.08) !important;
    color: #FFFFFF !important;
}

/* SLOT 4: Blue Circular Soundwave Button */
.st-key-bottom_bar [data-testid="column"]:nth-of-type(4) {
    flex: 0 0 36px !important;
    width: 36px !important;
    min-width: 36px !important;
    max-width: 36px !important;
    padding: 0 !important;
    margin: 0 !important;
}

.st-key-btn_send button,
.st-key-btn_send [data-testid="baseButton-secondaryFormSubmit"],
.st-key-btn_send [data-testid="stBaseButton-secondaryFormSubmit"] {
    background-color: #2563EB !important;
    background: #2563EB !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 50% !important;
    width: 36px !important;
    height: 36px !important;
    min-width: 36px !important;
    padding: 0 !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    cursor: pointer !important;
    box-shadow: none !important;
    transition: background-color 0.15s ease !important;
}

.st-key-btn_send button:hover {
    background-color: #3B82F6 !important;
    background: #3B82F6 !important;
}

.st-key-btn_send button p,
.st-key-btn_send button span {
    color: #FFFFFF !important;
    font-size: 14px !important;
    font-weight: 700 !important;
    margin: 0 !important;
    line-height: 1 !important;
}

/* UNIVERSAL MOBILE LOCK: NON-STACKING COMPACT ROW */
@media (max-width: 900px), (max-width: 640px), (max-width: 480px), (max-width: 380px) {
    .st-key-bottom_bar {
        padding-left: 8px !important;
        padding-right: 8px !important;
        bottom: 12px !important;
    }
    .st-key-bottom_bar [data-testid="stForm"] {
        padding: 3px 6px !important;
        border-radius: 9999px !important;
    }
    .st-key-bottom_bar [data-testid="stHorizontalBlock"] {
        display: flex !important;
        flex-direction: row !important;
        flex-wrap: nowrap !important;
        align-items: center !important;
        justify-content: space-between !important;
        gap: 2px !important;
    }
    .st-key-bottom_bar [data-testid="column"]:nth-of-type(1) {
        flex: 0 0 32px !important;
        width: 32px !important;
        min-width: 32px !important;
    }
    .st-key-bottom_bar [data-testid="column"]:nth-of-type(2) {
        flex: 1 1 auto !important;
        width: 1% !important;
        min-width: 0 !important;
    }
    .st-key-bottom_bar [data-testid="column"]:nth-of-type(3) {
        flex: 0 0 32px !important;
        width: 32px !important;
        min-width: 32px !important;
    }
    .st-key-bottom_bar [data-testid="column"]:nth-of-type(4) {
        flex: 0 0 34px !important;
        width: 34px !important;
        min-width: 34px !important;
    }
    .st-key-attach_menu button {
        width: 32px !important;
        height: 32px !important;
        min-width: 32px !important;
    }
    .st-key-btn_mic button {
        width: 32px !important;
        height: 32px !important;
        min-width: 32px !important;
    }
    .st-key-btn_send button {
        width: 34px !important;
        height: 34px !important;
        min-width: 34px !important;
    }
}

/* Attached Image Badge */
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

# =========================================================
# 5. SYSTEM INSTRUCTION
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


def get_text_response(conversation, tools):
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
    st.caption("ALIA AI • Powered by Gemini")
    st.caption("AI can make mistakes. Verify important information.")

# =========================================================
# 7. TOP BAR: [ ≡ ]  ALIA AI                      [ 💬 ]
# EXACT REPLICA OF THE CHATGPT MOBILE INTERFACE IN IMAGE 2
# =========================================================

st.markdown(
    """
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
# 8. WELCOME ZERO-STATE: 3 EXACT VERTICAL ACTION SUGGESTIONS
# NO BORDERS, NO BOXES — EXACT REPLICA OF IMAGE 2
# =========================================================

if len(st.session_state.messages) == 0:
    st.markdown('<div class="action-list">', unsafe_allow_html=True)

    if st.button(
        "🖼️  Create an image or sticker",
        key="btn_img_action",
        use_container_width=True,
    ):
        st.session_state.starter_selected = (
            "Create a vivid, creative visual concept description for an artistic sticker design."
        )
        st.rerun()

    if st.button(
        "✏️  Write or edit",
        key="btn_write_action",
        use_container_width=True,
    ):
        st.session_state.starter_selected = (
            "Help me write and refine a crisp, engaging introduction for a technology article."
        )
        st.rerun()

    if st.button(
        "⟨ ⟩  Code review or debug",
        key="btn_code_action",
        use_container_width=True,
    ):
        st.session_state.starter_selected = (
            "What are best practices for building real-time streaming APIs with clean error handling?"
        )
        st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)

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
# 10. FLOATING CHATGPT CAPSULE PILL COMPOSER (EXACT IMAGE 2)
# [+] [Ask ALIA AI] [🎙️] [ıll]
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

    # Capsule Pill Form: [+] [Ask ALIA AI] [🎙️] [ıll]
    with st.form(key="chat_form", clear_on_submit=True, border=False):
        attach_col, input_col, mic_col, send_col = st.columns([0.08, 0.74, 0.08, 0.10])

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

        with mic_col:
            mic_clicked = st.form_submit_button(
                "🎙️",
                key="btn_mic",
                help="Voice dictation",
                use_container_width=True,
            )

        with send_col:
            # Blue circular soundwave button
            send_clicked = st.form_submit_button(
                "ıll",
                key="btn_send",
                help="Send message",
                use_container_width=True,
            )

    # JavaScript Interactivity: Wire top buttons & live microphone dictation
    components.html(
        """
        <script>
        function initAliaInteractivity() {
            try {
                const parentDoc = window.parent.document;
                if (!parentDoc) return;

                // Wire hamburger button to Streamlit's sidebar collapse toggle
                const hamburgerBtn = parentDoc.getElementById('hamburger-menu-btn');
                if (hamburgerBtn && !hamburgerBtn._wired) {
                    hamburgerBtn._wired = true;
                    hamburgerBtn.onclick = (e) => {
                        e.preventDefault();
                        const collapseBtn = parentDoc.querySelector('[data-testid="stSidebarCollapsedControl"] button') ||
                                            parentDoc.querySelector('[data-testid="stSidebarCollapseButton"]') ||
                                            parentDoc.querySelector('button[kind="header"]');
                        if (collapseBtn) collapseBtn.click();
                    };
                }

                // Wire New Chat top button to sidebar's New Chat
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

                // Wire Mic Button to Web Speech API
                const micSubmitBtn = parentDoc.querySelector('.st-key-btn_mic button');
                const inputEl = parentDoc.querySelector('.st-key-bottom_bar input[type="text"]');
                if (micSubmitBtn && inputEl && !micSubmitBtn._dictateWired) {
                    micSubmitBtn._dictateWired = true;
                    let recognition = null;
                    let isListening = false;

                    micSubmitBtn.onclick = (e) => {
                        // Intercept submit to perform speech dictation into input field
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
# 11. HANDLE SUBMISSION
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
            types.Content(role=role, parts=[types.Part(text=message["content"])])
        )

    tools = []
    if st.session_state.use_search:
        tools.append(types.Tool(google_search=types.GoogleSearch()))

    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        full_response = ""

        try:
            if not API_KEYS:
                full_response = (
                    "⚠️ No Gemini API key found. Please configure `GEMINI_API_KEY` "
                    "or `GEMINI_KEY_1` in your Streamlit Secrets (`secrets.toml`)."
                )
                response_placeholder.markdown(full_response)
            else:
                if image_to_show is not None:
                    response_stream = get_image_response(
                        prompt=final_prompt, image=image_to_show, tools=tools
                    )
                else:
                    response_stream = get_text_response(
                        conversation=conversation, tools=tools
                    )

                for chunk in response_stream:
                    if chunk.text:
                        full_response += chunk.text
                        response_placeholder.markdown(full_response + "▌")

                response_placeholder.markdown(full_response)

        except Exception as error:
            error_text = str(error).lower()
            if "all_gemini_keys_exhausted" in error_text:
                full_response = "ALIA AI is temporarily experiencing high demand. Please try again shortly."
            elif (
                "429" in error_text
                or "resource_exhausted" in error_text
                or "quota" in error_text
            ):
                full_response = "ALIA AI is temporarily busy. Please try again shortly."
            else:
                full_response = "ALIA AI couldn't complete that request right now. Please try again."

            response_placeholder.markdown(full_response)
            with st.expander("Technical details"):
                st.code(f"{type(error).__name__}: {error}")

    st.session_state.messages.append({"role": "assistant", "content": full_response})
    st.rerun()
