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
# 2. CHATGPT-STYLE CUSTOM CSS WITH BULLETPROOF MOBILE FIXES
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

.block-container {
    max-width: 760px;
    padding-top: 0.5rem;
    padding-bottom: 5.5rem;
}

[data-testid="stMain"] p,
[data-testid="stMain"] li,
[data-testid="stMain"] h1,
[data-testid="stMain"] h2,
[data-testid="stMain"] h3 {
    color: #FFFFFF !important;
}

/* TOP LEFT BRANDING (ALIA AI) */
.top-header {
    display: flex;
    align-items: center;
    padding-left: 2.75rem;
    padding-top: 0.25rem;
    padding-bottom: 0.5rem;
}

.top-brand {
    font-size: 20px;
    font-weight: 700;
    color: #FFFFFF !important;
    letter-spacing: -0.02em;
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
   NO WHITE RECTANGLES — PURE TRANSPARENT TEXT ROWS
   ========================================================= */

.action-list {
    margin-top: 42vh;
    display: flex;
    flex-direction: column;
    gap: 4px;
    margin-bottom: 12px;
}

.action-list .stButton,
.action-list div[data-testid="stVerticalBlock"] > div {
    background: transparent !important;
}

.action-list .stButton button,
.action-list button[kind="secondary"],
.action-list button[data-testid="baseButton-secondary"],
.action-list button[data-testid="stBaseButton-secondary"] {
    background-color: transparent !important;
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    color: #FFFFFF !important;
    text-align: left !important;
    padding: 8px 12px !important;
    min-height: 38px !important;
    height: auto !important;
    display: flex !important;
    align-items: center !important;
    justify-content: flex-start !important;
    transition: background 0.15s ease !important;
}

.action-list .stButton button:hover,
.action-list button[kind="secondary"]:hover {
    background-color: rgba(255, 255, 255, 0.08) !important;
    background: rgba(255, 255, 255, 0.08) !important;
}

.action-list button p,
.action-list button span {
    color: rgba(255, 255, 255, 0.9) !important;
    font-size: 15px !important;
    font-weight: 500 !important;
    margin: 0 !important;
    text-align: left !important;
}

/* =========================================================
   SIGNATURE CHATGPT CAPSULE PILL COMPOSER (MOBILE-LOCKED)
   NEVER ENLARGES OR VERTICALLY STACKS ON PHONES
   ========================================================= */

.st-key-bottom_bar {
    position: fixed !important;
    bottom: 0 !important;
    left: 0 !important;
    right: 0 !important;
    z-index: 999 !important;
    background: linear-gradient(180deg, transparent 0%, rgba(0,0,0,0.85) 30%, #000000 100%) !important;
    padding: 8px 16px 18px 16px !important;
}

/* Outer Capsule Pill: #212328 with rounded-[32px] */
.st-key-bottom_bar [data-testid="stForm"] {
    display: flex !important;
    flex-direction: row !important;
    align-items: center !important;
    max-width: 760px !important;
    width: 100% !important;
    margin: 0 auto !important;
    background-color: #212328 !important;
    background: #212328 !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 32px !important;
    padding: 4px 8px !important;
    box-sizing: border-box !important;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.7) !important;
}

/* Force horizontal row on ALL screens, preventing mobile column stacking */
.st-key-bottom_bar [data-testid="stHorizontalBlock"],
.st-key-bottom_bar [data-testid="stForm"] [data-testid="stHorizontalBlock"] {
    display: flex !important;
    flex-direction: row !important;
    flex-wrap: nowrap !important;
    align-items: center !important;
    justify-content: space-between !important;
    width: 100% !important;
    max-width: 100% !important;
    gap: 4px !important;
    margin: 0 !important;
    padding: 0 !important;
}

/* Column 1: "+" Attach popover */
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
    background-color: transparent !important;
    background: transparent !important;
    color: rgba(255, 255, 255, 0.75) !important;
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
}

.st-key-attach_menu button:hover {
    background-color: rgba(255, 255, 255, 0.1) !important;
}

.st-key-attach_menu button svg {
    display: none !important;
}

.st-key-attach_menu button p {
    font-size: 20px !important;
    line-height: 1 !important;
    margin: 0 !important;
    color: rgba(255, 255, 255, 0.85) !important;
}

/* Column 2: Text input (fills horizontal space) */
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
    background-color: transparent !important;
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0 !important;
}

.st-key-bottom_bar input[type="text"] {
    background-color: transparent !important;
    background: transparent !important;
    color: #FFFFFF !important;
    border: none !important;
    font-size: 15px !important;
    padding: 8px 6px !important;
}

.st-key-bottom_bar input[type="text"]::placeholder {
    color: rgba(255, 255, 255, 0.45) !important;
}

/* Column 3: Blue circular soundwave button */
.st-key-bottom_bar [data-testid="column"]:nth-of-type(3) {
    flex: 0 0 36px !important;
    width: 36px !important;
    min-width: 36px !important;
    max-width: 36px !important;
    padding: 0 !important;
    margin: 0 !important;
}

.st-key-bottom_bar button[kind="formSubmit"],
.st-key-bottom_bar button[data-testid="baseButton-secondaryFormSubmit"],
.st-key-bottom_bar button[data-testid="stBaseButton-secondaryFormSubmit"] {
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
}

.st-key-bottom_bar button[kind="formSubmit"]:hover {
    background-color: #3B82F6 !important;
}

.st-key-bottom_bar button[kind="formSubmit"] p {
    color: #FFFFFF !important;
    font-size: 14px !important;
    font-weight: 700 !important;
    margin: 0 !important;
    line-height: 1 !important;
}

/* CRITICAL: FORCE NO-WRAP ACROSS ALL MOBILE BREAKPOINTS */
@media (max-width: 900px), (max-width: 640px), (max-width: 480px) {
    .st-key-bottom_bar {
        padding-left: 8px !important;
        padding-right: 8px !important;
        padding-bottom: 12px !important;
    }
    .st-key-bottom_bar [data-testid="stForm"] {
        padding: 3px 6px !important;
        border-radius: 28px !important;
    }
    .st-key-bottom_bar [data-testid="stHorizontalBlock"] {
        display: flex !important;
        flex-direction: row !important;
        flex-wrap: nowrap !important;
        align-items: center !important;
    }
    .st-key-bottom_bar [data-testid="column"]:nth-of-type(1) {
        flex: 0 0 34px !important;
        width: 34px !important;
        min-width: 34px !important;
    }
    .st-key-bottom_bar [data-testid="column"]:nth-of-type(2) {
        flex: 1 1 auto !important;
        width: 1% !important;
        min-width: 0 !important;
    }
    .st-key-bottom_bar [data-testid="column"]:nth-of-type(3) {
        flex: 0 0 34px !important;
        width: 34px !important;
        min-width: 34px !important;
    }
    .st-key-attach_menu button {
        width: 34px !important;
        height: 34px !important;
        min-width: 34px !important;
    }
    .st-key-bottom_bar button[kind="formSubmit"] {
        width: 34px !important;
        height: 34px !important;
        min-width: 34px !important;
    }
}

/* Pending image badge */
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

#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
header { background: transparent !important; }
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
# 6. SIDEBAR
# =========================================================

with st.sidebar:
    st.markdown('<div class="top-brand">ALIA AI</div>', unsafe_allow_html=True)
    st.caption("Intelligent Assistant")

    if st.button("＋ New Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.pending_image = None
        st.session_state.starter_selected = None
        st.rerun()

    st.divider()
    st.caption("ALIA AI • Powered by Gemini")
    st.caption("AI can make mistakes. Verify important information.")

# =========================================================
# 7. TOP BAR: "ALIA AI" IN TOP LEFT CORNER
# =========================================================

st.markdown(
    """
    <div class="top-header">
        <div class="top-brand">ALIA AI</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# =========================================================
# 8. WELCOME ZERO-STATE: EXACT CHATGPT VERTICAL SUGGESTIONS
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
# 10. FLOATING CHATGPT CAPSULE PILL COMPOSER (MOBILE-LOCKED)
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

    # Capsule Pill Form: [+] [Ask ALIA AI] [ıll]
    with st.form(key="chat_form", clear_on_submit=True, border=False):
        attach_col, input_col, send_col = st.columns([0.08, 0.84, 0.08])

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
            )

        with send_col:
            # Blue circular soundwave button
            submitted = st.form_submit_button(label="ıll", use_container_width=True)

    # Mount inline microphone directly inside the input pill without taking layout space
    components.html(
        """
        <script>
        function mountInlineMic() {
            try {
                const parentDoc = window.parent.document;
                const inputWrap = parentDoc.querySelector('.st-key-bottom_bar [data-baseweb="input"]');
                if (!inputWrap || inputWrap.querySelector('#alia-pill-mic')) return;

                const micBtn = parentDoc.createElement('button');
                micBtn.id = 'alia-pill-mic';
                micBtn.type = 'button';
                micBtn.innerHTML = '🎙️';
                micBtn.title = 'Voice dictation';
                micBtn.style.cssText = 'background:transparent;border:none;cursor:pointer;padding:2px 8px;font-size:15px;color:rgba(255,255,255,0.7);display:flex;align-items:center;justify-content:center;outline:none;flex-shrink:0;';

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
                        micBtn.style.color = 'rgba(255,255,255,0.7)';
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
                        micBtn.style.transform = 'scale(1.2)';
                    };

                    recognition.onresult = (ev) => {
                        let transcript = '';
                        for (let i = ev.resultIndex; i < ev.results.length; ++i) {
                            transcript += ev.results[i][0].transcript;
                        }
                        const inputEl = inputWrap.querySelector('input');
                        if (inputEl && transcript) {
                            inputEl.value = (inputEl.value ? inputEl.value + ' ' + transcript : transcript).trim();
                            inputEl.dispatchEvent(new Event('input', { bubbles: true }));
                            inputEl.dispatchEvent(new Event('change', { bubbles: true }));
                        }
                    };

                    recognition.onend = () => {
                        isListening = false;
                        micBtn.style.color = 'rgba(255,255,255,0.7)';
                        micBtn.style.transform = 'scale(1)';
                    };

                    recognition.onerror = () => {
                        isListening = false;
                        micBtn.style.color = 'rgba(255,255,255,0.7)';
                        micBtn.style.transform = 'scale(1)';
                    };

                    recognition.start();
                };

                inputWrap.appendChild(micBtn);
            } catch(e) {}
        }
        setTimeout(mountInlineMic, 200);
        setInterval(mountInlineMic, 800);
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
