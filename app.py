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
    initial_sidebar_state="expanded",
)

# =========================================================
# 2. BULLETPROOF CUSTOM CSS — SLATE & COBALT THEME
# =========================================================

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

html, body, [class*="css"], .stApp {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
    background-color: #0F1115 !important;
    color: #F1F5F9 !important;
}

.block-container {
    max-width: 950px;
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}

[data-testid="stMain"] p,
[data-testid="stMain"] li,
[data-testid="stMain"] h1,
[data-testid="stMain"] h2,
[data-testid="stMain"] h3 {
    color: #F1F5F9 !important;
}

/* SIDEBAR */
[data-testid="stSidebar"] {
    background-color: #0B0D11 !important;
    border-right: 1px solid #242934 !important;
}

[data-testid="stSidebar"] * {
    color: #F1F5F9 !important;
}

.sidebar-logo-lockup {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 4px;
}

.sidebar-logo-badge {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 28px;
    height: 28px;
    border-radius: 8px;
    background: rgba(37, 99, 235, 0.15);
    border: 1px solid rgba(37, 99, 235, 0.35);
    color: #60A5FA !important;
    font-weight: 700;
    font-size: 13px;
}

.sidebar-logo {
    font-size: 20px;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: #F8FAFC !important;
}

.sidebar-subtitle {
    font-size: 13px;
    color: #94A3B8 !important;
    margin-bottom: 24px;
}

[data-testid="stSidebar"] .stButton button {
    background-color: #161920 !important;
    color: #F1F5F9 !important;
    border: 1px solid #2A303C !important;
    border-radius: 10px !important;
    font-weight: 500 !important;
    min-height: 42px;
    transition: all 0.15s ease;
}

[data-testid="stSidebar"] .stButton button:hover {
    background-color: #1E232E !important;
    border-color: #3A4252 !important;
}

/* WELCOME SCREEN */
.welcome-badge {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 48px;
    height: 48px;
    border-radius: 12px;
    background: rgba(37, 99, 235, 0.15);
    border: 1px solid rgba(37, 99, 235, 0.35);
    color: #60A5FA !important;
    font-weight: 700;
    font-size: 20px;
    margin: 40px auto 16px auto;
}

.alia-title {
    text-align: center;
    font-size: 38px;
    font-weight: 700;
    letter-spacing: -0.025em;
    color: #F8FAFC !important;
    margin-top: 0px;
}

.alia-subtitle {
    text-align: center;
    color: #94A3B8 !important;
    font-size: 17px;
    margin-top: 8px;
    margin-bottom: 28px;
}

/* =========================================================
   STARTER PROMPTS — DARK CARDS WITH NO TRUNCATION
   ========================================================= */

.starter-container [data-testid="column"] button,
.starter-container button[kind="secondary"],
.starter-container button[data-testid="baseButton-secondary"],
.starter-container button[data-testid="stBaseButton-secondary"] {
    background-color: #161920 !important;
    background: #161920 !important;
    color: #F1F5F9 !important;
    border: 1px solid #242934 !important;
    border-radius: 12px !important;
    text-align: left !important;
    padding: 14px 16px !important;
    min-height: 74px !important;
    height: auto !important;
    width: 100% !important;
    display: flex !important;
    flex-direction: column !important;
    align-items: flex-start !important;
    justify-content: center !important;
    white-space: normal !important;
    overflow: visible !important;
    text-overflow: clip !important;
    transition: all 0.15s ease !important;
    box-shadow: none !important;
}

.starter-container [data-testid="column"] button:hover,
.starter-container button[kind="secondary"]:hover,
.starter-container button[data-testid="baseButton-secondary"]:hover,
.starter-container button[data-testid="stBaseButton-secondary"]:hover {
    background-color: #1B202A !important;
    background: #1B202A !important;
    border-color: #3B82F6 !important;
}

.starter-container button p {
    color: #F1F5F9 !important;
    text-align: left !important;
    white-space: normal !important;
    line-height: 1.4 !important;
    font-size: 13.5px !important;
    font-weight: 500 !important;
    margin: 0 !important;
}

/* CHAT MESSAGES */
[data-testid="stChatMessage"] {
    background-color: #161920 !important;
    border: 1px solid #242934 !important;
    border-radius: 12px !important;
    padding: 1rem 1.25rem !important;
    margin-bottom: 1rem !important;
}

[data-testid="stChatMessage"] p {
    color: #F1F5F9 !important;
    font-size: 15.5px !important;
    line-height: 1.7 !important;
}

[data-testid="stChatMessage"] pre {
    background-color: #090B0E !important;
    border: 1px solid #242934 !important;
    border-radius: 10px !important;
    padding: 14px !important;
    font-family: 'JetBrains Mono', monospace !important;
}

[data-testid="stChatMessage"] code {
    font-family: 'JetBrains Mono', monospace !important;
    color: #E2E8F0 !important;
}

/* =========================================================
   CLEAN COMPOSER DOCK (FIXES WHITE BOXES & OVERLAPPING)
   ========================================================= */

.st-key-bottom_bar {
    position: sticky;
    bottom: 0;
    z-index: 999;
    background-color: rgba(15, 17, 21, 0.96) !important;
    backdrop-filter: blur(12px) !important;
    padding: 8px 0 16px 0 !important;
}

/* Ensure horizontal columns align nicely */
.st-key-bottom_bar [data-testid="stHorizontalBlock"] {
    align-items: center !important;
    gap: 8px !important;
}

/* 1. ATTACH POPOVER BUTTON */
.st-key-attach_menu button,
.st-key-attach_menu [data-testid="baseButton-secondary"],
.st-key-attach_menu [data-testid="stBaseButton-secondary"] {
    background-color: #1F2430 !important;
    background: #1F2430 !important;
    color: #E2E8F0 !important;
    border: 1px solid #2B3240 !important;
    border-radius: 12px !important;
    width: 42px !important;
    height: 42px !important;
    min-width: 42px !important;
    padding: 0 !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    box-shadow: none !important;
    transition: all 0.15s ease !important;
}

.st-key-attach_menu button:hover {
    background-color: #272D3B !important;
    border-color: #3A4252 !important;
}

/* Hide Streamlit default dropdown chevron */
.st-key-attach_menu button svg {
    display: none !important;
}

.st-key-attach_menu button p {
    font-size: 16px !important;
    color: #E2E8F0 !important;
    margin: 0 !important;
    line-height: 1 !important;
}

/* 2. TEXT INPUT CONTAINER (REMOVES STARK WHITE BACKGROUND) */
.st-key-bottom_bar [data-testid="stTextInput"],
.st-key-bottom_bar [data-testid="stTextInput"] > div,
.st-key-bottom_bar [data-testid="stTextInputRootElement"],
.st-key-bottom_bar [data-baseweb="base-input"],
.st-key-bottom_bar [data-baseweb="input"],
.st-key-bottom_bar div[class*="stTextInput"] {
    background-color: #181C24 !important;
    background: #181C24 !important;
    border: 1px solid #2B3240 !important;
    border-radius: 14px !important;
    box-shadow: none !important;
    padding-right: 6px !important;
}

.st-key-bottom_bar [data-baseweb="input"]:focus-within {
    border-color: #3B82F6 !important;
}

.st-key-bottom_bar input[type="text"] {
    background-color: transparent !important;
    background: transparent !important;
    color: #F1F5F9 !important;
    border: none !important;
    font-size: 14.5px !important;
    padding: 9px 12px !important;
}

.st-key-bottom_bar input[type="text"]::placeholder {
    color: #64748B !important;
}

/* 3. SEND BUTTON (COBALT WITH WHITE ARROW) */
.st-key-bottom_bar button[kind="formSubmit"],
.st-key-bottom_bar button[kind="secondaryFormSubmit"],
.st-key-bottom_bar button[kind="primaryFormSubmit"],
.st-key-bottom_bar button[data-testid="baseButton-secondaryFormSubmit"],
.st-key-bottom_bar button[data-testid="stBaseButton-secondaryFormSubmit"] {
    background-color: #2563EB !important;
    background: #2563EB !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 12px !important;
    width: 42px !important;
    height: 42px !important;
    min-width: 42px !important;
    padding: 0 !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    cursor: pointer !important;
    box-shadow: none !important;
    transition: background-color 0.15s ease !important;
}

.st-key-bottom_bar button[kind="formSubmit"]:hover,
.st-key-bottom_bar button[kind="secondaryFormSubmit"]:hover,
.st-key-bottom_bar button[data-testid="baseButton-secondaryFormSubmit"]:hover,
.st-key-bottom_bar button[data-testid="stBaseButton-secondaryFormSubmit"]:hover {
    background-color: #3B82F6 !important;
    background: #3B82F6 !important;
}

.st-key-bottom_bar button[kind="formSubmit"] p,
.st-key-bottom_bar button[kind="secondaryFormSubmit"] p,
.st-key-bottom_bar button[data-testid="baseButton-secondaryFormSubmit"] p,
.st-key-bottom_bar button[data-testid="stBaseButton-secondaryFormSubmit"] p {
    color: #FFFFFF !important;
    font-size: 18px !important;
    font-weight: 700 !important;
    margin: 0 !important;
    line-height: 1 !important;
}

/* Pending image badge */
.pending-image-badge {
    display: inline-flex;
    align-items: center;
    background-color: #181C24;
    border: 1px solid #2B3240;
    border-radius: 10px;
    padding: 6px 12px;
    font-size: 13px;
    color: #CBD5E1 !important;
    margin-bottom: 8px;
}

#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
header { background: transparent !important; }

@media (max-width: 600px) {
    .block-container {
        padding-left: 0.65rem !important;
        padding-right: 0.65rem !important;
    }
    .welcome-badge {
        margin-top: 20px !important;
    }
    .alia-title {
        font-size: 26px !important;
    }
    .alia-subtitle {
        font-size: 14px !important;
        margin-bottom: 20px !important;
    }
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
    # Check single-key names
    for name in ["GEMINI_API_KEY", "GEMINI_KEY"]:
        val = os.environ.get(name) or (
            st.secrets.get(name) if hasattr(st, "secrets") else None
        )
        if val and str(val).strip():
            keys.append(str(val).strip())

    # Check multi-key rotation names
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

# =========================================================
# 6. GEMINI CALL HANDLERS WITH KEY ROTATION
# =========================================================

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
# 7. SIDEBAR
# =========================================================

with st.sidebar:
    st.markdown(
        """
        <div class="sidebar-logo-lockup">
            <span class="sidebar-logo-badge">A</span>
            <span class="sidebar-logo">ALIA AI</span>
        </div>
        <div class="sidebar-subtitle">Intelligent Assistant</div>
        """,
        unsafe_allow_html=True,
    )

    if st.button("＋ New Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.pending_image = None
        st.session_state.starter_selected = None
        st.rerun()

    st.divider()

    st.caption("ALIA AI")
    st.caption("AI can make mistakes. Verify important information.")

# =========================================================
# 8. WELCOME SCREEN WITH PROMPT STARTERS
# =========================================================

if len(st.session_state.messages) == 0:
    st.markdown(
        """
        <div class="welcome-badge">A</div>
        <div class="alia-title">ALIA AI</div>
        <div class="alia-subtitle">How can I help you today?</div>
        """,
        unsafe_allow_html=True,
    )

    # 4 Structured Starter Prompt Cards in a 2x2 Grid
    st.markdown('<div class="starter-container">', unsafe_allow_html=True)
    grid_col1, grid_col2 = st.columns(2)
    with grid_col1:
        if st.button(
            "💡 Explain complex concepts\nBreak down neural networks in simple terms",
            key="starter_card_1",
            use_container_width=True,
        ):
            st.session_state.starter_selected = (
                "Explain how neural networks learn in simple, clear terms with intuitive examples."
            )
            st.rerun()

        if st.button(
            "⚡ System design & databases\nCompare SQL and NoSQL trade-offs",
            key="starter_card_2",
            use_container_width=True,
        ):
            st.session_state.starter_selected = (
                "What are the architectural trade-offs between PostgreSQL and NoSQL document stores for real-time collaborative apps?"
            )
            st.rerun()

    with grid_col2:
        if st.button(
            "🛠️ Code review & optimization\nAnalyze bottlenecks and suggest fixes",
            key="starter_card_3",
            use_container_width=True,
        ):
            st.session_state.starter_selected = (
                "Review best practices for structuring a high-throughput streaming API."
            )
            st.rerun()

        if st.button(
            "📋 Draft executive summary\nTurn notes into a 1-page proposal",
            key="starter_card_4",
            use_container_width=True,
        ):
            st.session_state.starter_selected = (
                "Help me draft a concise 1-page executive project proposal outlining problem, scope, architecture, and timeline."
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

        # Assistant audio read aloud button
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
                    <button id="speak_{idx}" onclick="toggleSpeak_{idx}()" style="background:#1F2430;border:1px solid #2B3240;color:#94A3B8;border-radius:6px;padding:3px 9px;font-size:11.5px;cursor:pointer;display:inline-flex;align-items:center;gap:5px;font-family:sans-serif;">
                        🔊 Read aloud
                    </button>
                </div>
                <script>
                let isSpeaking_{idx} = false;
                function toggleSpeak_{idx}() {{
                    const btn = document.getElementById('speak_{idx}');
                    if (!window.speechSynthesis) return;
                    if (isSpeaking_{idx}) {{
                        window.speechSynthesis.cancel();
                        isSpeaking_{idx} = false;
                        btn.innerHTML = '🔊 Read aloud';
                        btn.style.color = '#94A3B8';
                        btn.style.borderColor = '#2B3240';
                        return;
                    }}
                    window.speechSynthesis.cancel();
                    const u = new SpeechSynthesisUtterance('{escaped_speech}');
                    u.onend = () => {{
                        isSpeaking_{idx} = false;
                        btn.innerHTML = '🔊 Read aloud';
                        btn.style.color = '#94A3B8';
                        btn.style.borderColor = '#2B3240';
                    }};
                    u.onerror = () => {{
                        isSpeaking_{idx} = false;
                        btn.innerHTML = '🔊 Read aloud';
                        btn.style.color = '#94A3B8';
                        btn.style.borderColor = '#2B3240';
                    }};
                    window.speechSynthesis.speak(u);
                    isSpeaking_{idx} = true;
                    btn.innerHTML = '⏹️ Stop';
                    btn.style.color = '#60A5FA';
                    btn.style.borderColor = '#3B82F6';
                }}
                </script>
                """,
                height=28,
            )

# =========================================================
# 10. CLEAN COMPOSER WITH INTEGRATED MICROPHONE
# =========================================================

bottom_bar = st.container(key="bottom_bar")

with bottom_bar:
    if st.session_state.pending_image is not None:
        badge_col, remove_col = st.columns([0.88, 0.12])
        with badge_col:
            st.markdown(
                '<div class="pending-image-badge">🖼️ Image attached — will be sent with your next message</div>',
                unsafe_allow_html=True,
            )
        with remove_col:
            if st.button("Remove", key="remove_pending_image"):
                st.session_state.pending_image = None
                st.rerun()

    # Form with clean 3-zone layout: [➕ Attach] [Input box with mic inside] [➤ Send]
    with st.form(key="chat_form", clear_on_submit=True, border=False):
        attach_col, input_col, send_col = st.columns([0.08, 0.84, 0.08])

        with attach_col:
            with st.popover("＋", key="attach_menu"):
                st.markdown(
                    "**📎 Add photos & files**\n\nUpload PNG, JPG, or JPEG from computer"
                )
                popover_file = st.file_uploader(
                    "Upload files",
                    type=["png", "jpg", "jpeg"],
                    label_visibility="collapsed",
                    key="popover_uploader",
                )
                if popover_file is not None:
                    st.session_state.pending_image = Image.open(popover_file)

                st.divider()

                st.markdown(
                    "**🌐 Web search**\n\nLet ALIA AI look up current info"
                )
                st.toggle(
                    "Enable web search",
                    key="use_search",
                    label_visibility="collapsed",
                )

        with input_col:
            prompt_text = st.text_input(
                "Message ALIA AI",
                placeholder="Message ALIA AI or tap mic inside box...",
                label_visibility="collapsed",
            )

        with send_col:
            submitted = st.form_submit_button(label="➤", use_container_width=True)

    # Seamless client-side script that injects the 🎙️ mic button directly inside the input box
    components.html(
        """
        <script>
        function mountMicrophone() {
            try {
                const parentDoc = window.parent.document;
                const inputContainer = parentDoc.querySelector('.st-key-bottom_bar [data-baseweb="input"]');
                if (!inputContainer) return;

                if (inputContainer.querySelector('#alia-inline-mic')) return;

                const micBtn = parentDoc.createElement('button');
                micBtn.id = 'alia-inline-mic';
                micBtn.type = 'button';
                micBtn.innerHTML = '🎙️';
                micBtn.title = 'Tap to speak voice dictation';
                micBtn.style.cssText = 'background:transparent;border:none;cursor:pointer;padding:4px 6px;font-size:15px;color:#94A3B8;display:inline-flex;align-items:center;justify-content:center;transition:all 0.15s ease;margin-right:2px;outline:none;';

                let recognition = null;
                let isListening = false;

                micBtn.onclick = (e) => {
                    e.preventDefault();
                    e.stopPropagation();

                    const SpeechRec = window.parent.SpeechRecognition || window.parent.webkitSpeechRecognition;
                    if (!SpeechRec) {
                        alert('Voice dictation is supported in Chrome, Edge, and Safari.');
                        return;
                    }

                    if (isListening) {
                        recognition.stop();
                        isListening = false;
                        micBtn.style.color = '#94A3B8';
                        micBtn.style.transform = 'scale(1)';
                        return;
                    }

                    recognition = new SpeechRec();
                    recognition.continuous = false;
                    recognition.interimResults = true;
                    recognition.lang = 'en-US';

                    recognition.onstart = () => {
                        isListening = true;
                        micBtn.style.color = '#60A5FA';
                        micBtn.style.transform = 'scale(1.25)';
                    };

                    recognition.onresult = (ev) => {
                        let transcript = '';
                        for (let i = ev.resultIndex; i < ev.results.length; ++i) {
                            transcript += ev.results[i][0].transcript;
                        }
                        const inputEl = inputContainer.querySelector('input');
                        if (inputEl && transcript) {
                            inputEl.value = (inputEl.value ? inputEl.value + ' ' + transcript : transcript).trim();
                            inputEl.dispatchEvent(new Event('input', { bubbles: true }));
                            inputEl.dispatchEvent(new Event('change', { bubbles: true }));
                        }
                    };

                    recognition.onend = () => {
                        isListening = false;
                        micBtn.style.color = '#94A3B8';
                        micBtn.style.transform = 'scale(1)';
                    };

                    recognition.onerror = () => {
                        isListening = false;
                        micBtn.style.color = '#94A3B8';
                        micBtn.style.transform = 'scale(1)';
                    };

                    recognition.start();
                };

                inputContainer.appendChild(micBtn);
            } catch (err) {
                // Ignore cross-frame restrictions if any
            }
        }

        setTimeout(mountMicrophone, 200);
        setInterval(mountMicrophone, 800);
        </script>
        """,
        height=0,
    )

# =========================================================
# 11. HANDLE SUBMISSION (USER INPUT OR STARTER CARD)
# =========================================================

final_prompt = None

if st.session_state.starter_selected:
    final_prompt = st.session_state.starter_selected
    st.session_state.starter_selected = None
elif submitted and prompt_text and prompt_text.strip():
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
                full_response = (
                    "ALIA AI is temporarily experiencing high demand.\n\n"
                    "Please wait a moment and try again."
                )
            elif (
                "429" in error_text
                or "resource_exhausted" in error_text
                or "quota" in error_text
            ):
                full_response = "ALIA AI is temporarily busy.\n\nPlease try again shortly."
            elif "network" in error_text or "connection" in error_text:
                full_response = (
                    "ALIA AI couldn't connect to the service.\n\n"
                    "Please check your internet connection and try again."
                )
            else:
                full_response = (
                    "ALIA AI couldn't complete that request right now.\n\nPlease try again."
                )

            response_placeholder.markdown(full_response)
            with st.expander("Technical details (for troubleshooting)"):
                st.code(f"{type(error).__name__}: {error}")

    st.session_state.messages.append({"role": "assistant", "content": full_response})
    st.rerun()
