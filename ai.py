import streamlit as st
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
    initial_sidebar_state="collapsed"
)


# =========================================================
# 2. CUSTOM CSS
# =========================================================

st.markdown("""
<style>

.stApp {
    background-color: #212121;
}

.block-container {
    max-width: 950px;
    padding-top: 2rem;
    padding-bottom: 1rem;
}

[data-testid="stMain"] p,
[data-testid="stMain"] li,
[data-testid="stMain"] h1,
[data-testid="stMain"] h2,
[data-testid="stMain"] h3 {
    color: #f5f5f5 !important;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background-color: #171717;
}

[data-testid="stSidebar"] * {
    color: #f5f5f5;
}

.sidebar-logo {
    font-size: 24px;
    font-weight: 700;
    margin-bottom: 4px;
}

.sidebar-subtitle {
    font-size: 13px;
    color: #9b9b9b !important;
    margin-bottom: 25px;
}

[data-testid="stSidebar"] .stButton button {
    background-color: #2f2f2f !important;
    color: #ffffff !important;
    border: 1px solid #444444 !important;
    border-radius: 10px !important;
    font-weight: 500 !important;
    min-height: 42px;
}

[data-testid="stSidebar"] .stButton button p {
    color: #ffffff !important;
}

[data-testid="stSidebar"] .stButton button:hover {
    background-color: #3a3a3a !important;
    border-color: #666666 !important;
}

/* WELCOME AREA */

.alia-title {
    text-align: center;
    font-size: 40px;
    font-weight: 700;
    color: #ffffff !important;
    margin-top: 90px;
}

.alia-subtitle {
    text-align: center;
    color: #b4b4b4 !important;
    font-size: 18px;
    margin-top: 10px;
    margin-bottom: 40px;
}

/* CHAT MESSAGES */

[data-testid="stChatMessage"] {
    background: transparent;
}

[data-testid="stChatMessage"] p {
    color: #f5f5f5 !important;
    font-size: 16px;
    line-height: 1.7;
}

[data-testid="stChatMessage"] li {
    color: #f5f5f5 !important;
}

[data-testid="stChatMessage"] pre {
    background-color: #111111 !important;
    border-radius: 10px;
    padding: 15px;
}

[data-testid="stChatMessage"] code {
    color: #f5f5f5 !important;
}

/* =========================================================
   CUSTOM BOTTOM BAR
   ========================================================= */

.st-key-bottom_bar {
    position: sticky;
    bottom: 0;
    z-index: 999;
    background-color: #212121;
    padding: 10px 0 18px 0;
}

/* "+" attach popover trigger */

.st-key-attach_menu button {
    background-color: #2f2f2f !important;
    color: #ffffff !important;
    border: 1px solid #4a4a4a !important;
    border-radius: 22px !important;
    padding: 8px 14px !important;
    font-size: 18px !important;
}

.st-key-attach_menu button:hover {
    background-color: #3a3a3a !important;
}

.st-key-attach_menu svg {
    opacity: 0.6;
}

.attach-menu-item {
    font-size: 15px;
    font-weight: 500;
    color: #f5f5f5 !important;
    margin-bottom: 0px;
}

.attach-menu-subtext {
    font-size: 12px;
    color: #9b9b9b !important;
    margin-bottom: 10px;
}

/* Text input inside the bottom bar */

.st-key-bottom_bar [data-testid="stTextInput"] input {
    background-color: #2f2f2f !important;
    color: #ffffff !important;
    border: 1px solid #4a4a4a !important;
    border-radius: 22px !important;
    padding: 10px 16px !important;
    font-size: 15px !important;
}

.st-key-bottom_bar [data-testid="stTextInput"] input::placeholder {
    color: #9b9b9b !important;
}

/* Send button */

.st-key-bottom_bar button[kind="formSubmit"] {
    background-color: #ffffff !important;
    color: #1f1f1f !important;
    border: none !important;
    border-radius: 50% !important;
    width: 42px !important;
    height: 42px !important;
    min-width: 42px !important;
    padding: 0 !important;
    font-size: 18px !important;
}

.st-key-bottom_bar button[kind="formSubmit"]:hover {
    background-color: #e6e6e6 !important;
}

/* Pending image badge */

.pending-image-badge {
    display: inline-block;
    background-color: #2f2f2f;
    border: 1px solid #4a4a4a;
    border-radius: 10px;
    padding: 4px 10px;
    font-size: 13px;
    color: #d6d6d6 !important;
    margin-bottom: 8px;
}

/* HIDE STREAMLIT BRANDING */

#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
header { background: transparent !important; }

/* =========================================================
   MOBILE RESPONSIVE FIXES
   ========================================================= */

@media (max-width: 600px) {

    html, body, .stApp {
        overflow-x: hidden !important;
    }

    .block-container {
        padding-left: 0.5rem !important;
        padding-right: 0.5rem !important;
        padding-top: 3.2rem !important;
        max-width: 100vw !important;
        overflow-x: hidden !important;
    }

    [data-testid="stHeader"] {
        background: transparent !important;
        height: 2.5rem !important;
    }

    [data-testid="collapsedControl"] {
        z-index: 1000 !important;
    }

    .st-key-bottom_bar {
        width: 100% !important;
        max-width: 100% !important;
        overflow-x: hidden !important;
        padding-left: 0 !important;
        padding-right: 0 !important;
    }

    .st-key-bottom_bar [data-testid="stHorizontalBlock"] {
        display: flex !important;
        flex-wrap: nowrap !important;
        align-items: center !important;
        gap: 4px !important;
        width: 100% !important;
        max-width: 100% !important;
        margin-left: 0 !important;
        margin-right: 0 !important;
    }

    .st-key-bottom_bar [data-testid="column"] {
        min-width: 0 !important;
        width: auto !important;
        flex: 0 0 auto !important;
        padding: 0 !important;
        margin: 0 !important;
    }

    .st-key-bottom_bar [data-testid="column"]:nth-of-type(2) {
        flex: 1 1 auto !important;
        min-width: 0 !important;
    }

    .st-key-attach_menu button {
        padding: 6px 8px !important;
        font-size: 15px !important;
    }

    .st-key-bottom_bar [data-testid="stTextInput"] {
        width: 100% !important;
    }

    .st-key-bottom_bar [data-testid="stTextInput"] input {
        padding: 8px 10px !important;
        font-size: 14px !important;
        width: 100% !important;
        box-sizing: border-box !important;
    }

    .st-key-bottom_bar button[kind="formSubmit"] {
        width: 36px !important;
        height: 36px !important;
        min-width: 36px !important;
        font-size: 15px !important;
    }

    .alia-title {
        font-size: 26px !important;
        margin-top: 20px !important;
    }

    .alia-subtitle {
        font-size: 14px !important;
        margin-bottom: 20px !important;
    }
}

/* ALIA RESPONSIVE PATCH — preserves the original custom composer */
@media (max-width: 640px) {
    .block-container {
        width: 100% !important;
        max-width: 100% !important;
        padding-left: 0.65rem !important;
        padding-right: 0.65rem !important;
        box-sizing: border-box !important;
    }

    /* Avoid forcing three columns to retain desktop-sized minimum widths. */
    .st-key-bottom_bar [data-testid="stHorizontalBlock"] {
        display: flex !important;
        flex-wrap: nowrap !important;
        align-items: center !important;
        gap: 0.35rem !important;
        width: 100% !important;
        min-width: 0 !important;
    }

    .st-key-bottom_bar [data-testid="column"] {
        min-width: 0 !important;
        padding-left: 0 !important;
        padding-right: 0 !important;
    }

    .st-key-bottom_bar [data-testid="column"]:nth-of-type(1),
    .st-key-bottom_bar [data-testid="column"]:nth-of-type(3) {
        flex: 0 0 auto !important;
    }

    .st-key-bottom_bar [data-testid="column"]:nth-of-type(2) {
        flex: 1 1 0% !important;
        width: 1% !important;
        min-width: 0 !important;
    }

    .st-key-bottom_bar [data-testid="stTextInput"],
    .st-key-bottom_bar [data-testid="stTextInput"] > div,
    .st-key-bottom_bar [data-testid="stTextInput"] input {
        width: 100% !important;
        min-width: 0 !important;
        max-width: 100% !important;
        box-sizing: border-box !important;
    }

    .st-key-bottom_bar button[kind="formSubmit"] {
        flex: 0 0 36px !important;
        width: 36px !important;
        min-width: 36px !important;
        height: 36px !important;
    }

    [data-testid="stChatMessage"] img,
    [data-testid="stImage"] img {
        max-width: 100% !important;
        height: auto !important;
        object-fit: contain !important;
    }

    .alia-title {
        font-size: clamp(1.6rem, 7vw, 2rem) !important;
        margin-top: 1.25rem !important;
    }

    .alia-subtitle {
        font-size: 0.9rem !important;
        padding: 0 0.5rem !important;
    }

    .st-key-bottom_bar {
        width: 100% !important;
        max-width: 100% !important;
        box-sizing: border-box !important;
    }
}

@media (max-width: 360px) {
    .st-key-attach_menu button {
        padding-left: 5px !important;
        padding-right: 5px !important;
    }

    .st-key-bottom_bar [data-testid="stTextInput"] input {
        font-size: 13px !important;
        padding-left: 8px !important;
        padding-right: 8px !important;
    }
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# 3. LOAD API KEYS
# =========================================================

API_KEYS = [
    st.secrets["GEMINI_KEY_1"],
    st.secrets["GEMINI_KEY_2"],
    st.secrets["GEMINI_KEY_3"],
    st.secrets["GEMINI_KEY_4"],
    st.secrets["GEMINI_KEY_5"],
]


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
# 6. GEMINI KEY ROTATION (TEXT)
# =========================================================

def get_text_response(conversation, tools):

    total_keys = len(API_KEYS)
    start_index = st.session_state.current_key_index
    last_error = None

    for attempt in range(total_keys):

        key_index = (start_index + attempt) % total_keys
        api_key = API_KEYS[key_index]

        try:
            client = genai.Client(api_key=api_key)

            response_stream = client.models.generate_content_stream(
                model="gemini-3.5-flash",
                contents=conversation,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION,
                    tools=tools
                )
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
# 7. GEMINI KEY ROTATION (IMAGE)
# =========================================================

def get_image_response(prompt, image, tools):

    total_keys = len(API_KEYS)
    start_index = st.session_state.current_key_index
    last_error = None

    for attempt in range(total_keys):

        key_index = (start_index + attempt) % total_keys
        api_key = API_KEYS[key_index]

        try:
            client = genai.Client(api_key=api_key)

            response_stream = client.models.generate_content_stream(
                model="gemini-3.5-flash",
                contents=[prompt, image],
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION,
                    tools=tools
                )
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
# 8. SIDEBAR
# =========================================================

with st.sidebar:

    st.markdown('<div class="sidebar-logo">ALIA AI</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-subtitle">Intelligent Assistant</div>', unsafe_allow_html=True)

    if st.button("＋ New Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.pending_image = None
        st.rerun()

    st.divider()

    st.caption("ALIA AI")
    st.caption("AI can make mistakes. Verify important information.")


# =========================================================
# 9. WELCOME SCREEN
# =========================================================

if len(st.session_state.messages) == 0:
    st.markdown('<div class="alia-title">ALIA AI</div>', unsafe_allow_html=True)
    st.markdown('<div class="alia-subtitle">How can I help you today?</div>', unsafe_allow_html=True)


# =========================================================
# 10. DISPLAY CHAT HISTORY
# =========================================================

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        if message.get("image") is not None:
            st.image(message["image"], use_container_width=True)
        st.markdown(message["content"])


# =========================================================
# 11. CUSTOM BOTTOM BAR
#     Attach button, text input, and send button all live
#     as columns INSIDE the same st.form, so they stay on
#     one row and the submit button is correctly recognized
#     as being inside the form.
# =========================================================

bottom_bar = st.container(key="bottom_bar")

with bottom_bar:

    if st.session_state.pending_image is not None:
        badge_col, remove_col = st.columns([0.9, 0.1])
        with badge_col:
            st.markdown(
                '<div class="pending-image-badge">🖼️ Image attached — will be sent with your next message</div>',
                unsafe_allow_html=True,
            )
        with remove_col:
            if st.button("Remove", key="remove_pending_image"):
                st.session_state.pending_image = None
                st.rerun()

    with st.form(key="chat_form", clear_on_submit=True, border=False):

        attach_col, input_col, send_col = st.columns([0.09, 0.81, 0.10])

        with attach_col:
            with st.popover("➕", key="attach_menu"):
                st.markdown('<div class="attach-menu-item">📎 Add photos &amp; files</div>', unsafe_allow_html=True)
                st.markdown('<div class="attach-menu-subtext">Upload from computer</div>', unsafe_allow_html=True)

                popover_file = st.file_uploader(
                    "Upload files",
                    type=["png", "jpg", "jpeg"],
                    label_visibility="collapsed",
                    key="popover_uploader",
                )

                if popover_file is not None:
                    st.session_state.pending_image = Image.open(popover_file)

                st.divider()

                st.markdown('<div class="attach-menu-item">🌐 Web search</div>', unsafe_allow_html=True)
                st.markdown('<div class="attach-menu-subtext">Let ALIA AI look up current info</div>', unsafe_allow_html=True)
                # The widget key owns its value; do not also pass `value=`.
                st.toggle(
                    "Enable web search",
                    key="use_search",
                    label_visibility="collapsed",
                )

        with input_col:
            prompt_text = st.text_input(
                "Message ALIA AI",
                placeholder="Message ALIA AI...",
                label_visibility="collapsed",
            )
        with send_col:
            submitted = st.form_submit_button(label="➤", use_container_width=True)


# =========================================================
# 12. HANDLE SUBMISSION
# =========================================================

if submitted and prompt_text and prompt_text.strip():

    prompt = prompt_text.strip()
    image_to_show = st.session_state.pending_image

    # -----------------------------------------------------
    # Save + show user message
    # -----------------------------------------------------

    user_message = {"role": "user", "content": prompt}
    if image_to_show is not None:
        user_message["image"] = image_to_show

    st.session_state.messages.append(user_message)

    # Clear the pending image now that it's attached to this message
    st.session_state.pending_image = None

    with st.chat_message("user"):
        if image_to_show is not None:
            st.image(image_to_show, use_container_width=True)
        st.markdown(prompt)

    # =====================================================
    # 13. BUILD CONVERSATION HISTORY
    # =====================================================

    conversation = []

    for message in st.session_state.messages:
        role = "model" if message["role"] == "assistant" else message["role"]
        conversation.append(
            types.Content(
                role=role,
                parts=[types.Part(text=message["content"])]
            )
        )

    # =====================================================
    # 14. TOOLS
    # =====================================================

    tools = []
    if st.session_state.use_search:
        tools.append(types.Tool(google_search=types.GoogleSearch()))

    # =====================================================
    # 15. GET ALIA AI RESPONSE
    # =====================================================

    with st.chat_message("assistant"):

        response_placeholder = st.empty()
        full_response = ""

        try:
            if image_to_show is not None:
                response_stream = get_image_response(
                    prompt=prompt, image=image_to_show, tools=tools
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
                full_response = "ALIA AI is temporarily experiencing high demand.\n\nPlease wait a moment and try again."
            elif "429" in error_text or "resource_exhausted" in error_text or "quota" in error_text:
                full_response = "ALIA AI is temporarily busy.\n\nPlease try again shortly."
            elif "network" in error_text or "connection" in error_text:
                full_response = "ALIA AI couldn't connect to the service.\n\nPlease check your internet connection and try again."
            else:
                full_response = "ALIA AI couldn't complete that request right now.\n\nPlease try again."

            response_placeholder.markdown(full_response)
            # Keep the friendly message, but expose the real failure locally
            # so API/model/configuration problems can be diagnosed.
            with st.expander("Technical details (for troubleshooting)"):
                st.code(f"{type(error).__name__}: {error}")

    # =====================================================
    # 16. SAVE AI RESPONSE
    # =====================================================

    st.session_state.messages.append({"role": "assistant", "content": full_response})

    st.rerun()