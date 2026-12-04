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
# 2. CUSTOM CSS — MODERN SLATE & COBALT DESIGN SYSTEM
# =========================================================

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
}

.stApp {
    background-color: #0F1115;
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
    background-color: #0B0D11;
    border-right: 1px solid #242934;
}

[data-testid="stSidebar"] * {
    color: #F1F5F9;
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
    color: #60A5FA;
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
    color: #60A5FA;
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

/* STARTER PROMPTS GRID */
div[data-testid="stVerticalBlock"]:has(> div.starter-marker) .stButton button {
    background-color: #161920 !important;
    border: 1px solid #242934 !important;
    border-radius: 12px !important;
    text-align: left !important;
    padding: 12px 14px !important;
    min-height: 72px !important;
    height: 100% !important;
    display: flex !important;
    flex-direction: column !important;
    align-items: flex-start !important;
    justify-content: center !important;
    transition: all 0.15s ease !important;
}

div[data-testid="stVerticalBlock"]:has(> div.starter-marker) .stButton button:hover {
    background-color: #1B202A !important;
    border-color: #3B82F6 !important;
}

div[data-testid="stVerticalBlock"]:has(> div.starter-marker) .stButton button p {
    text-align: left !important;
    white-space: pre-line !important;
    line-height: 1.35 !important;
    font-size: 13.5px !important;
    color: #E2E8F0 !important;
}

/* CHAT MESSAGES */
[data-testid="stChatMessage"] {
    background: #161920;
    border: 1px solid #242934;
    border-radius: 12px;
    padding: 1rem 1.25rem;
    margin-bottom: 1rem;
}

[data-testid="stChatMessage"] p {
    color: #F1F5F9 !important;
    font-size: 15.5px;
    line-height: 1.7;
}

[data-testid="stChatMessage"] pre {
    background-color: #090B0E !important;
    border: 1px solid #242934 !important;
    border-radius: 10px;
    padding: 14px;
    font-family: 'JetBrains Mono', monospace !important;
}

[data-testid="stChatMessage"] code {
    font-family: 'JetBrains Mono', monospace !important;
    color: #E2E8F0 !important;
}

/* =========================================================
   STICKY BOTTOM COMPOSER DOCK
   ========================================================= */

.st-key-bottom_bar {
    position: sticky;
    bottom: 0;
    z-index: 999;
    background-color: rgba(15, 17, 21, 0.96);
    backdrop-filter: blur(10px);
    padding: 10px 0 16px 0;
}

/* Unified Composer Outer Box */
.st-key-bottom_bar [data-testid="stForm"] {
    border: 1px solid #2B3240 !important;
    background-color: #181C24 !important;
    border-radius: 16px !important;
    padding: 6px 10px !important;
    transition: border-color 0.15s ease;
}

.st-key-bottom_bar [data-testid="stForm"]:focus-within {
    border-color: #3B82F6 !important;
}

.st-key-bottom_bar [data-testid="stHorizontalBlock"] {
    align-items: center !important;
    gap: 8px !important;
}

/* Attach menu popover */
.st-key-attach_menu button {
    background-color: #1F2430 !important;
    color: #E2E8F0 !important;
    border: 1px solid #2B3240 !important;
    border-radius: 12px !important;
    padding: 0 !important;
    width: 38px !important;
    height: 38px !important;
    min-width: 38px !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
}

.st-key-attach_menu button:hover {
    background-color: #272D3B !important;
    border-color: #3A4252 !important;
}

.st-key-attach_menu button svg {
    display: none !important;
}

.st-key-attach_menu button::after {
    content: "➕";
    font-size: 14px;
}

/* Text Input Inside Composer */
.st-key-bottom_bar [data-testid="stTextInput"] {
    background: transparent !important;
}

.st-key-bottom_bar [data-testid="stTextInput"] > div {
    background: transparent !important;
    border: none !important;
}

.st-key-bottom_bar [data-testid="stTextInput"] input {
    background-color: transparent !important;
    color: #F1F5F9 !important;
    border: none !important;
    padding: 8px 6px !important;
    font-size: 15px !important;
}

.st-key-bottom_bar [data-testid="stTextInput"] input::placeholder {
    color: #64748B !important;
}

.st-key-bottom_bar [data-testid="stTextInput"] input:focus {
    outline: none !important;
    box-shadow: none !important;
}

/* Cobalt Send Button (Replaces Plain White Box) */
.st-key-bottom_bar button[kind="formSubmit"] {
    background-color: #2563EB !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 12px !important;
    width: 38px !important;
    height: 38px !important;
    min-width: 38px !important;
    padding: 0 !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    transition: background-color 0.15s ease !important;
    cursor: pointer !important;
}

.st-key-bottom_bar button[kind="formSubmit"]:hover {
    background-color: #3B82F6 !important;
}

.st-key-bottom_bar button[kind="formSubmit"] p {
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
# 8. WELCOME SCREEN WITH INTERACTIVE STARTER PROMPTS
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

    # Marker for custom CSS selector
    st.markdown('<div class="starter-marker"></div>', unsafe_allow_html=True)

    grid_col1, grid_col2 = st.columns(2)
    with grid_col1:
        if st.button(
            "💡 Explain complex concepts\nBreak down neural networks in simple terms",
            key="btn_starter_1",
            use_container_width=True,
        ):
            st.session_state.starter_selected = (
                "Explain how neural networks learn in simple, clear terms with intuitive examples."
            )
            st.rerun()

        if st.button(
            "⚡ System design & databases\nCompare SQL and NoSQL trade-offs",
            key="btn_starter_2",
            use_container_width=True,
        ):
            st.session_state.starter_selected = (
                "What are the architectural trade-offs between PostgreSQL and NoSQL document stores for real-time collaborative apps?"
            )
            st.rerun()

    with grid_col2:
        if st.button(
            "🛠️ Code review & optimization\nAnalyze bottlenecks and suggest fixes",
            key="btn_starter_3",
            use_container_width=True,
        ):
            st.session_state.starter_selected = (
                "Review best practices for structuring a high-throughput Node.js streaming API."
            )
            st.rerun()

        if st.button(
            "📋 Draft executive summary\nTurn notes into a 1-page proposal",
            key="btn_starter_4",
            use_container_width=True,
        ):
            st.session_state.starter_selected = (
                "Help me draft a concise 1-page executive project proposal outlining problem, scope, architecture, and timeline."
            )
            st.rerun()

# =========================================================
# 9. DISPLAY CHAT HISTORY & READ-ALOUD CONTROLS
# =========================================================

for idx, message in enumerate(st.session_state.messages):
    with st.chat_message(message["role"]):
        if message.get("image") is not None:
            st.image(message["image"], use_container_width=True)
        st.markdown(message["content"])

        # For assistant responses: Add read aloud audio player
        if message["role"] == "assistant" and message["content"]:
            # Clean text for speech synthesis
            clean_speech = (
                message["content"]
                .replace("```", " ")
                .replace("`", "")
                .replace("#", "")
                .replace("*", "")
                .replace("\n", " ")
            )
            # Safe single-line escape for JS
            escaped_speech = clean_speech.replace("'", "\\'").replace('"', '\\"')[:500]

            components.html(
                f"""
                <div style="display:flex;align-items:center;gap:8px;padding-top:4px;">
                    <button id="speak_btn_{idx}" onclick="speakText_{idx}()" style="background:#1F2430;border:1px solid #2B3240;color:#94A3B8;border-radius:6px;padding:4px 10px;font-size:12px;cursor:pointer;display:inline-flex;align-items:center;gap:6px;">
                        🔊 Read aloud
                    </button>
                </div>
                <script>
                let isSpeaking_{idx} = false;
                function speakText_{idx}() {{
                    const btn = document.getElementById('speak_btn_{idx}');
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
                    const utterance = new SpeechSynthesisUtterance('{escaped_speech}');
                    utterance.onend = () => {{
                        isSpeaking_{idx} = false;
                        btn.innerHTML = '🔊 Read aloud';
                        btn.style.color = '#94A3B8';
                        btn.style.borderColor = '#2B3240';
                    }};
                    utterance.onerror = () => {{
                        isSpeaking_{idx} = false;
                        btn.innerHTML = '🔊 Read aloud';
                        btn.style.color = '#94A3B8';
                        btn.style.borderColor = '#2B3240';
                    }};
                    window.speechSynthesis.speak(utterance);
                    isSpeaking_{idx} = true;
                    btn.innerHTML = '⏹️ Stop';
                    btn.style.color = '#60A5FA';
                    btn.style.borderColor = '#3B82F6';
                }}
                </script>
                """,
                height=32,
            )

# =========================================================
# 10. CUSTOM STICKY BOTTOM BAR WITH VOICE DICTATION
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

    # Client-side microphone dictation helper
    components.html(
        """
        <div style="display:flex;align-items:center;justify-content:flex-end;padding-bottom:4px;">
            <button id="dictate_btn" onclick="toggleDictate()" style="background:#181C24;border:1px solid #2B3240;color:#94A3B8;border-radius:8px;padding:3px 10px;font-size:12px;cursor:pointer;display:inline-flex;align-items:center;gap:6px;">
                🎙️ Voice Dictate (Tap & Speak)
            </button>
            <span id="dictate_status" style="margin-left:8px;font-size:11px;color:#60A5FA;"></span>
        </div>
        <script>
        let recognition = null;
        let isRecording = false;

        function toggleDictate() {
            const btn = document.getElementById('dictate_btn');
            const status = document.getElementById('dictate_status');
            const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
            if (!SpeechRec) {
                alert('Speech recognition is not supported in this browser. Please use Chrome or Edge.');
                return;
            }

            if (isRecording) {
                recognition.stop();
                isRecording = false;
                btn.innerHTML = '🎙️ Voice Dictate (Tap & Speak)';
                btn.style.borderColor = '#2B3240';
                btn.style.color = '#94A3B8';
                status.innerText = '';
                return;
            }

            recognition = new SpeechRec();
            recognition.continuous = false;
            recognition.interimResults = false;
            recognition.lang = 'en-US';

            recognition.onstart = () => {
                isRecording = true;
                btn.innerHTML = '🔴 Listening... (Tap to finish)';
                btn.style.borderColor = '#2563EB';
                btn.style.color = '#60A5FA';
                status.innerText = 'Listening...';
            };

            recognition.onresult = (e) => {
                const text = e.results[0][0].transcript;
                status.innerText = 'Copied to clipboard!';
                navigator.clipboard.writeText(text);
                // Try to find parent text input
                const inputs = window.parent.document.querySelectorAll('input[type="text"]');
                if (inputs.length > 0) {
                    const lastInput = inputs[inputs.length - 1];
                    lastInput.value = (lastInput.value ? lastInput.value + ' ' + text : text);
                    lastInput.dispatchEvent(new Event('input', { bubbles: true }));
                }
            };

            recognition.onerror = () => {
                isRecording = false;
                btn.innerHTML = '🎙️ Voice Dictate (Tap & Speak)';
                btn.style.borderColor = '#2B3240';
                btn.style.color = '#94A3B8';
                status.innerText = '';
            };

            recognition.onend = () => {
                isRecording = false;
                btn.innerHTML = '🎙️ Voice Dictate (Tap & Speak)';
                btn.style.borderColor = '#2B3240';
                btn.style.color = '#94A3B8';
            };

            recognition.start();
        }
        </script>
        """,
        height=32,
    )

    with st.form(key="chat_form", clear_on_submit=True, border=False):
        attach_col, input_col, send_col = st.columns([0.07, 0.85, 0.08])

        with attach_col:
            with st.popover("➕", key="attach_menu"):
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
                placeholder="Message ALIA AI or tap Voice Dictate...",
                label_visibility="collapsed",
            )
        with send_col:
            submitted = st.form_submit_button(label="➤", use_container_width=True)

# =========================================================
# 11. HANDLE SUBMISSION (USER INPUT OR STARTER CARD)
# =========================================================

final_prompt = None

# If user clicked a starter card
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
