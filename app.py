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
    from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline
    HAS_TRANSFORMERS = True
except Exception:
    HAS_TRANSFORMERS = False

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
# 2. CHATGPT-STYLE CUSTOM CSS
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
    padding-top: 4.8rem !important;
    padding-bottom: 7.5rem !important;
}

[data-testid="stMain"] p,
[data-testid="stMain"] li,
[data-testid="stMain"] h1,
[data-testid="stMain"] h2,
[data-testid="stMain"] h3 {
    color: #FFFFFF !important;
}

/* =========================================================
   FIXED TOP NAV BAR
   ========================================================= */

.top-nav-bar {
    position: fixed !important;
    top: 0 !important;
    left: 0 !important;
    right: 0 !important;
    z-index: 999999 !important;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 10px 16px !important;
    background-color: #000000 !important;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08) !important;
    width: 100%;
    box-sizing: border-box !important;
}

.top-nav-left {
    display: flex;
    align-items: center;
    gap: 12px;
}

.top-nav-right {
    display: flex;
    align-items: center;
    gap: 10px;
}

.top-nav-title {
    font-size: 19px;
    font-weight: 700;
    color: #FFFFFF !important;
    letter-spacing: -0.02em;
    user-select: none;
}

.nav-circle-btn {
    width: 38px;
    height: 38px;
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

/* =========================================================
   ACTION SUGGESTIONS AS CLEAN BORDERLESS TEXT ROWS
   ========================================================= */

.whatsapp-action-list {
    margin-top: 24vh;
    display: flex;
    flex-direction: column;
    gap: 6px;
    padding: 0 4px;
}

.whatsapp-action-list .stButton > button {
    background: transparent !important;
    background-color: transparent !important;
    border: none !important;
    box-shadow: none !important;
    color: #FFFFFF !important;
    text-align: left !important;
    justify-content: flex-start !important;
    padding: 12px 14px !important;
    font-size: 16px !important;
    font-weight: 400 !important;
    width: 100% !important;
    border-radius: 12px !important;
    transition: background-color 0.15s ease !important;
}

.whatsapp-action-list .stButton > button:hover {
    background-color: rgba(255, 255, 255, 0.06) !important;
}

/* SIDEBAR DRAWER */
[data-testid="stSidebar"] {
    background-color: #121316 !important;
    border-right: 1px solid rgba(255, 255, 255, 0.05) !important;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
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
   SIGNATURE CHATGPT CAPSULE PILL INPUT (WITH + & MIC INLINE)
   ========================================================= */

[data-testid="stChatInput"] {
    background-color: transparent !important;
    border: none !important;
    padding: 0 8px 14px 8px !important;
}

[data-testid="stChatInputContainer"] {
    background-color: #212328 !important;
    border: 1px solid rgba(255, 255, 255, 0.12) !important;
    border-radius: 30px !important;
    padding: 4px 8px 4px 10px !important;
    display: flex !important;
    align-items: center !important;
    gap: 6px !important;
    box-shadow: 0 10px 35px rgba(0, 0, 0, 0.85) !important;
    transition: border-color 0.15s ease !important;
}

[data-testid="stChatInputContainer"]:focus-within {
    border-color: rgba(255, 255, 255, 0.25) !important;
}

[data-testid="stChatInputContainer"] [data-baseweb="textarea"] {
    background-color: transparent !important;
    border: none !important;
    box-shadow: none !important;
    flex: 1 1 auto !important;
}

[data-testid="stChatInputContainer"] textarea {
    background-color: transparent !important;
    color: #FFFFFF !important;
    font-size: 15.5px !important;
    padding: 6px 4px !important;
    border: none !important;
    outline: none !important;
}

[data-testid="stChatInputContainer"] textarea::placeholder {
    color: rgba(255, 255, 255, 0.45) !important;
}

[data-testid="stChatInputSubmitButton"] {
    background-color: #2563EB !important;
    color: #FFFFFF !important;
    border-radius: 50% !important;
    width: 38px !important;
    height: 38px !important;
    min-width: 38px !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    margin: 0 !important;
    padding: 0 !important;
    transition: background-color 0.15s ease !important;
    cursor: pointer !important;
}

[data-testid="stChatInputSubmitButton"]:hover {
    background-color: #3B82F6 !important;
}

/* Attachment Badge */
.pending-image-badge {
    display: inline-flex;
    align-items: center;
    background-color: #212328;
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 20px;
    padding: 6px 14px;
    font-size: 13px;
    color: rgba(255, 255, 255, 0.85) !important;
    margin-bottom: 8px;
    gap: 8px;
}

/* MODERN THINKING PULSE */
@keyframes modern-pulse {
    0%, 100% { transform: scale(0.8); opacity: 0.4; }
    50% { transform: scale(1.2); opacity: 1; }
}

.modern-thinking {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 6px 0;
}

.modern-thinking span {
    display: inline-block;
    width: 7px;
    height: 7px;
    background-color: #60A5FA;
    border-radius: 50%;
    animation: modern-pulse 1.4s infinite ease-in-out both;
}

.modern-thinking span:nth-child(2) {
    animation-delay: 0.2s;
}

.modern-thinking span:nth-child(3) {
    animation-delay: 0.4s;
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

if "pending_file_context" not in st.session_state:
    st.session_state.pending_file_context = None

if "use_search" not in st.session_state:
    st.session_state.use_search = True

if "starter_selected" not in st.session_state:
    st.session_state.starter_selected = None

if "offline_mode_toggle" not in st.session_state:
    st.session_state.offline_mode_toggle = False

# =========================================================
# 5. SYSTEM INSTRUCTION & PROFESSIONAL OFFLINE LLM
# =========================================================

SYSTEM_INSTRUCTION = """
You are ALIA AI.

You are a professional, intelligent and helpful AI assistant.

Your name is ALIA AI.

You help users with programming, engineering, learning, research, writing, explanations, problem solving, and general questions.
Always identify yourself as ALIA AI. Be professional, clear, and conversational.
"""

MODEL_NAME = "gemini-2.5-flash"


@st.cache_resource
def load_offline_model():
    if not HAS_TRANSFORMERS:
        raise ImportError("Transformers library is not available.")
    model_id = "HuggingFaceTB/SmolLM2-135M-Instruct"
    tokenizer = AutoTokenizer.from_pretrained(model_id)
    model = AutoModelForCausalLM.from_pretrained(model_id)
    return pipeline("text-generation", model=model, tokenizer=tokenizer, max_new_tokens=256)


def get_offline_response(conversation):
    try:
        last_user_msg = ""
        for msg in reversed(conversation):
            parts = getattr(msg, "parts", None) or (msg.get("parts") if isinstance(msg, dict) else None)
            if parts:
                for p in parts:
                    txt = getattr(p, "text", None) or (p.get("text") if isinstance(p, dict) else None)
                    if txt:
                        last_user_msg = txt.strip().lower()
                        break
            elif isinstance(msg, dict) and msg.get("content"):
                last_user_msg = msg.get("content").strip().lower()
                break
            if last_user_msg:
                break

        if last_user_msg in ["hi", "hello", "hey", "greetings"]:
            response = "Hello! I am ALIA AI, your intelligent assistant. How can I help you with your coding, research, or questions today?"
        else:
            generator = load_offline_model()
            prompt = "You are ALIA AI, a professional intelligent assistant.\n"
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
                    prompt += f"User: {text}\n"
                elif role in ("model", "assistant"):
                    prompt += f"ALIA AI: {text}\n"
            prompt += "ALIA AI: "

            outputs = generator(prompt, do_sample=True, temperature=0.7)
            generated_text = outputs[0]["generated_text"]
            response = generated_text[len(prompt):].strip()

            if not response or len(response) < 3:
                response = f"I am ALIA AI. Regarding \"{last_user_msg}\", I am here to help you step by step. What specific details would you like to explore?"

        for word in response.split(" "):
            chunk_text = word + " "
            if HAS_GEMINI:
                yield types.GenerateContentResponse(
                    candidates=[
                        types.Candidate(
                            content=types.Content(
                                parts=[types.Part(text=chunk_text)], role="model"
                            )
                        )
                    ]
                )
            else:
                yield {"text": chunk_text}
    except Exception as e:
        err_msg = "Hello! I am ALIA AI. How can I assist you today?"
        if HAS_GEMINI:
            yield types.GenerateContentResponse(
                candidates=[
                    types.Candidate(
                        content=types.Content(
                            parts=[types.Part(text=err_msg)], role="model"
                        )
                    )
                ]
            )
        else:
            yield {"text": err_msg}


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
# 6. FIXED TOP BAR & CUSTOM SLIDE-OUT DRAWER
# =========================================================

is_offline_active = st.session_state.offline_mode_toggle

st.markdown(
    f"""
    <div class="top-nav-bar">
        <div class="top-nav-left">
            <button id="custom-drawer-btn" class="nav-circle-btn" title="Open menu">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <line x1="3" y1="12" x2="21" y2="12"></line>
                    <line x1="3" y1="6" x2="21" y2="6"></line>
                    <line x1="3" y1="18" x2="21" y2="18"></line>
                </svg>
            </button>
            <span class="top-nav-title">ALIA AI</span>
        </div>
        <div class="top-nav-right">
            <button id="offline-switch-btn" class="nav-circle-btn" title="Toggle Mode" style="background-color: {'#2563EB' if is_offline_active else '#1F2024'}; color: {'#FFFFFF' if is_offline_active else '#94A3B8'}; font-size: 13px; font-weight: 600; width: auto; padding: 0 12px; border-radius: 20px;">
                {'🔌 Offline' if is_offline_active else '⚡ Online'}
            </button>
            <button id="new-chat-top-btn" class="nav-circle-btn" title="New chat">
                <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path>
                </svg>
            </button>
        </div>
    </div>

    <!-- CUSTOM SLIDE-OUT DRAWER OVERLAY -->
    <div id="custom-drawer-overlay" style="display:none;position:fixed;inset:0;z-index:9999999;background:rgba(0,0,0,0.7);backdrop-filter:blur(4px);">
        <div id="custom-drawer-panel" style="position:absolute;top:0;left:0;bottom:0;width:280px;background:#121316;border-right:1px solid rgba(255,255,255,0.08);padding:20px;box-sizing:border-box;display:flex;flex-direction:column;gap:16px;">
            <div style="display:flex;align-items:center;justify-content:space-between;">
                <span style="font-size:18px;font-weight:700;color:#FFFFFF;">ALIA AI Menu</span>
                <button id="close-drawer-btn" style="background:transparent;border:none;color:#94A3B8;font-size:22px;cursor:pointer;margin-left:auto;">✕</button>
            </div>
            <hr style="border:none;border-top:1px solid rgba(255,255,255,0.08);margin:0;">
            <button id="drawer-new-chat" style="background:rgba(255,255,255,0.06);color:#FFFFFF;border:1px solid rgba(255,255,255,0.1);border-radius:24px;padding:12px;font-size:14px;font-weight:600;cursor:pointer;text-align:left;display:flex;align-items:center;gap:10px;">
                <span>＋</span> New Chat
            </button>
            <div style="margin-top:auto;font-size:12px;color:rgba(255,255,255,0.4);line-height:1.5;">
                <p style="font-weight:600;color:rgba(255,255,255,0.7);margin-bottom:4px;">ALIA AI Assistant</p>
                <p>Powered by Gemini &amp; SmolLM2.</p>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# =========================================================
# 7. HIDDEN FILE UPLOADER (ACTIVATED BY "+" PILL BUTTON)
# =========================================================

st.markdown('<div id="alia-hidden-file-uploader" style="display:none !important;">', unsafe_allow_html=True)
uploaded_file = st.file_uploader(
    "Upload",
    type=["png", "jpg", "jpeg", "pdf", "txt", "csv"],
    key="chat_file_uploader",
    label_visibility="collapsed",
)
st.markdown('</div>', unsafe_allow_html=True)

if uploaded_file is not None:
    if uploaded_file.type.startswith("image/"):
        st.session_state.pending_image = Image.open(uploaded_file)
    else:
        file_text = uploaded_file.read().decode("utf-8", errors="ignore")[:3000]
        st.session_state.pending_file_context = f"\n\n[Uploaded File: {uploaded_file.name}]\n{file_text}"

# Display attached item badge above the input if exists
if st.session_state.pending_image is not None or st.session_state.pending_file_context:
    badge_col, remove_col = st.columns([0.82, 0.18])
    with badge_col:
        item_name = "Image" if st.session_state.pending_image is not None else "Document"
        st.markdown(f'<div class="pending-image-badge">📎 {item_name} attached — will send with message</div>', unsafe_allow_html=True)
    with remove_col:
        if st.button("✕ Remove", key="remove_attachment"):
            st.session_state.pending_image = None
            st.session_state.pending_file_context = None
            st.rerun()

# =========================================================
# 8. WELCOME ZERO-STATE (WORKING BORDERLESS TEXT ROWS)
# =========================================================

if len(st.session_state.messages) == 0:
    st.markdown('<div class="whatsapp-action-list">', unsafe_allow_html=True)
    if st.button("🖼️  Create an image or sticker", key="sug_img", use_container_width=True):
        st.session_state.starter_selected = "Create a vivid, creative visual concept description for an artistic sticker design."
        st.rerun()
    if st.button("✏️  Write or edit", key="sug_write", use_container_width=True):
        st.session_state.starter_selected = "Help me write and refine a crisp, engaging introduction for a technology article."
        st.rerun()
    if st.button("⟨ ⟩  Code review or debug", key="sug_code", use_container_width=True):
        st.session_state.starter_selected = "What are best practices for building real-time streaming APIs with clean error handling?"
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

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
# 10. JAVASCRIPT: MOUNT "+" & "🎙️" DIRECTLY INSIDE THE INPUT PILL
# =========================================================

components.html(
    """
    <script>
    function setupChatGPTInputDecorations() {
        try {
            const parentDoc = window.parent.document;
            if (!parentDoc) return;

            const container = parentDoc.querySelector('[data-testid="stChatInputContainer"]');
            const submitBtn = parentDoc.querySelector('[data-testid="stChatInputSubmitButton"]');
            const textareaWrap = parentDoc.querySelector('[data-testid="stChatInputContainer"] [data-baseweb="textarea"]');
            const textarea = parentDoc.querySelector('textarea[data-testid="stChatInputTextArea"]');

            if (container && textareaWrap && submitBtn) {
                // 1. INJECT "+" PLUS BUTTON ON THE LEFT SIDE OF INPUT
                let plusBtn = parentDoc.getElementById('alia-chat-plus-btn');
                if (!plusBtn) {
                    plusBtn = parentDoc.createElement('button');
                    plusBtn.id = 'alia-chat-plus-btn';
                    plusBtn.type = 'button';
                    plusBtn.innerHTML = `
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                            <line x1="12" y1="5" x2="12" y2="19"></line>
                            <line x1="5" y1="12" x2="19" y2="12"></line>
                        </svg>
                    `;
                    plusBtn.title = "Add photos or files";
                    plusBtn.style.cssText = `
                        background: transparent;
                        border: none;
                        color: #94A3B8;
                        width: 36px;
                        height: 36px;
                        border-radius: 50%;
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        cursor: pointer;
                        flex-shrink: 0;
                        transition: color 0.15s, background-color 0.15s;
                        margin-right: 2px;
                    `;
                    plusBtn.onmouseenter = () => { plusBtn.style.color = '#FFFFFF'; plusBtn.style.backgroundColor = 'rgba(255,255,255,0.08)'; };
                    plusBtn.onmouseleave = () => { plusBtn.style.color = '#94A3B8'; plusBtn.style.backgroundColor = 'transparent'; };

                    plusBtn.onclick = (e) => {
                        e.preventDefault();
                        e.stopPropagation();
                        const fileInput = parentDoc.querySelector('#alia-hidden-file-uploader input[type="file"]');
                        if (fileInput) fileInput.click();
                    };

                    container.insertBefore(plusBtn, textareaWrap);
                }

                // 2. INJECT "🎙️" VOICE MIC BUTTON ON THE RIGHT (BEFORE SUBMIT BUTTON)
                let micBtn = parentDoc.getElementById('alia-chat-mic-btn');
                if (!micBtn) {
                    micBtn = parentDoc.createElement('button');
                    micBtn.id = 'alia-chat-mic-btn';
                    micBtn.type = 'button';
                    micBtn.innerHTML = `
                        <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                            <path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"></path>
                            <path d="M19 10v2a7 7 0 0 1-14 0v-2"></path>
                            <line x1="12" y1="19" x2="12" y2="23"></line>
                            <line x1="8" y1="23" x2="16" y2="23"></line>
                        </svg>
                    `;
                    micBtn.title = "Voice dictation";
                    micBtn.style.cssText = `
                        background: transparent;
                        border: none;
                        color: #94A3B8;
                        width: 36px;
                        height: 36px;
                        border-radius: 50%;
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        cursor: pointer;
                        flex-shrink: 0;
                        transition: color 0.15s, background-color 0.15s, transform 0.15s;
                        margin-right: 4px;
                    `;

                    let recognition = null;
                    let isListening = false;

                    micBtn.onmouseenter = () => { if (!isListening) { micBtn.style.color = '#FFFFFF'; micBtn.style.backgroundColor = 'rgba(255,255,255,0.08)'; } };
                    micBtn.onmouseleave = () => { if (!isListening) { micBtn.style.color = '#94A3B8'; micBtn.style.backgroundColor = 'transparent'; } };

                    micBtn.onclick = (e) => {
                        e.preventDefault();
                        e.stopPropagation();

                        const SpeechRec = window.parent.SpeechRecognition || window.parent.webkitSpeechRecognition;
                        if (!SpeechRec) {
                            alert('Voice dictation is supported in Chrome, Edge, and Safari with microphone permissions enabled.');
                            return;
                        }

                        if (isListening) {
                            if (recognition) recognition.stop();
                            isListening = false;
                            micBtn.style.color = '#94A3B8';
                            micBtn.style.backgroundColor = 'transparent';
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
                            micBtn.style.backgroundColor = 'rgba(96, 165, 250, 0.15)';
                            micBtn.style.transform = 'scale(1.15)';
                        };

                        recognition.onresult = (ev) => {
                            let transcript = '';
                            for (let i = ev.resultIndex; i < ev.results.length; ++i) {
                                transcript += ev.results[i][0].transcript;
                            }
                            if (transcript && textarea) {
                                textarea.value = (textarea.value ? textarea.value + ' ' + transcript : transcript).trim();
                                textarea.dispatchEvent(new Event('input', { bubbles: true }));
                                textarea.dispatchEvent(new Event('change', { bubbles: true }));
                            }
                        };

                        recognition.onend = () => {
                            isListening = false;
                            micBtn.style.color = '#94A3B8';
                            micBtn.style.backgroundColor = 'transparent';
                            micBtn.style.transform = 'scale(1)';
                        };

                        recognition.onerror = () => {
                            isListening = false;
                            micBtn.style.color = '#94A3B8';
                            micBtn.style.backgroundColor = 'transparent';
                            micBtn.style.transform = 'scale(1)';
                        };

                        recognition.start();
                    };

                    container.insertBefore(micBtn, submitBtn);
                }
            }

            // Top drawer button logic
            const drawerBtn = parentDoc.getElementById('custom-drawer-btn');
            const drawerOverlay = parentDoc.getElementById('custom-drawer-overlay');
            const closeDrawerBtn = parentDoc.getElementById('close-drawer-btn');
            const drawerNewChat = parentDoc.getElementById('drawer-new-chat');

            if (drawerBtn && drawerOverlay && !drawerBtn._wired) {
                drawerBtn._wired = true;
                drawerBtn.onclick = (e) => {
                    e.preventDefault();
                    drawerOverlay.style.display = 'block';
                };
            }

            if (closeDrawerBtn && drawerOverlay && !closeDrawerBtn._wired) {
                closeDrawerBtn._wired = true;
                closeDrawerBtn.onclick = (e) => {
                    e.preventDefault();
                    drawerOverlay.style.display = 'none';
                };
            }

            if (drawerOverlay && !drawerOverlay._clickWired) {
                drawerOverlay._clickWired = true;
                drawerOverlay.onclick = (e) => {
                    if (e.target === drawerOverlay) drawerOverlay.style.display = 'none';
                };
            }

            if (drawerNewChat && !drawerNewChat._wired) {
                drawerNewChat._wired = true;
                drawerNewChat.onclick = (e) => {
                    e.preventDefault();
                    window.parent.location.reload();
                };
            }

            const offlineSwitchBtn = parentDoc.getElementById('offline-switch-btn');
            if (offlineSwitchBtn && !offlineSwitchBtn._wired) {
                offlineSwitchBtn._wired = true;
                offlineSwitchBtn.onclick = (e) => {
                    e.preventDefault();
                    window.parent.location.reload();
                };
            }

            const newChatTopBtn = parentDoc.getElementById('new-chat-top-btn');
            if (newChatTopBtn && !newChatTopBtn._wired) {
                newChatTopBtn._wired = true;
                newChatTopBtn.onclick = (e) => {
                    e.preventDefault();
                    window.parent.location.reload();
                };
            }
        } catch (err) {}
    }

    setTimeout(setupChatGPTInputDecorations, 200);
    setInterval(setupChatGPTInputDecorations, 400);
    </script>
    """,
    height=0,
)

# =========================================================
# 11. STREAMLIT NATIVE ST.CHAT_INPUT WITH CHATGPT CAPSULE
# =========================================================

prompt_text = st.chat_input("Ask ALIA AI...")

final_prompt = None
if prompt_text and prompt_text.strip():
    final_prompt = prompt_text.strip()
elif st.session_state.starter_selected:
    final_prompt = st.session_state.starter_selected
    st.session_state.starter_selected = None

if final_prompt:
    image_to_show = st.session_state.pending_image

    if st.session_state.pending_file_context:
        final_prompt += st.session_state.pending_file_context
        st.session_state.pending_file_context = None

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
        
        # MODERN THINKING PULSE LOADER
        response_placeholder.markdown('<div class="modern-thinking"><span></span><span></span><span></span></div>', unsafe_allow_html=True)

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
                    st.toast("⚡ Switching to Offline SmolLM2 Mode...")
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
                full_response = "I am ALIA AI. How can I assist you?"
                response_placeholder.markdown(full_response)

        except Exception as error:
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
                full_response = "I am ALIA AI. How can I assist you?"
                response_placeholder.markdown(full_response)

    st.session_state.messages.append({"role": "assistant", "content": full_response})
    st.rerun()
