import streamlit as st
from google import genai
from google.genai import types
import json
import requests
from gtts import gTTS
import os
import time
import random
import tempfile
import urllib.parse

# =========================================================
# PHASE 1: THE DIRECTOR'S CUT (UI & Configuration)
# =========================================================

st.set_page_config(page_title="Multi-Modal Visual Novel", page_icon="📖", layout="wide")
st.title("📖 Multi-Modal Visual Novel")
st.caption("An AI-powered Choose Your Own Adventure engine")

# --- Sidebar: Story Settings ---
st.sidebar.header("Story Settings")

genre = st.sidebar.selectbox(
    "Story Genre",
    ["Fantasy", "Sci-Fi", "Horror", "Mystery", "Cyberpunk", "Adventure"]
)

protagonist_name = st.sidebar.text_input(
    "👤 Your Character's Name",
    value="",
    placeholder="Leave blank for a surprise name"
)

art_style = st.sidebar.selectbox(
    "Art Style",
    ["Anime", "Realistic", "Watercolor", "Comic Book", "Oil Painting"]
)

narrator_voice = st.sidebar.selectbox(
    "🎙️ Narrator Voice",
    ["Standard (US)", "British", "Australian", "Indian"]
)
VOICE_TLD_MAP = {
    "Standard (US)": "com",
    "British": "co.uk",
    "Australian": "com.au",
    "Indian": "co.in"
}

narration_speed = st.sidebar.select_slider(
    "Narration Speed",
    options=["Slow", "Normal"],
    value="Normal"
)

text_size = st.sidebar.select_slider(
    "🔤 Text Size",
    options=["Small", "Medium", "Large"],
    value="Medium"
)
TEXT_SIZE_PX = {"Small": "16px", "Medium": "19px", "Large": "23px"}

st.markdown(f"""
    <style>
    .story-text {{ font-size: {TEXT_SIZE_PX[text_size]}; line-height: 1.6; }}
    </style>
""", unsafe_allow_html=True)

# --- API Key Input ---
api_key = st.sidebar.text_input("Gemini API Key", type="password", help="Get one at aistudio.google.com/apikey")

st.sidebar.divider()
if st.sidebar.button("🔄 Restart Story"):
    for key in ["chat", "history", "current_scene", "messages", "story_ended", "choice_log"]:
        if key in st.session_state:
            del st.session_state[key]
    st.rerun()

# --- Live Story Stats ---
if "history" in st.session_state and st.session_state.history:
    st.sidebar.divider()
    st.sidebar.subheader("📊 Story Stats")
    st.sidebar.metric("Chapters Played", len(st.session_state.history))
    st.sidebar.metric("Choices Made", len(st.session_state.get("choice_log", [])))


# --- Cached Gemini Client ---
SYSTEM_INSTRUCTION = (
    "You are the narrator engine for an interactive visual novel. "
    "You must ALWAYS respond with ONLY a valid JSON object — no markdown, "
    "no code fences, no extra commentary. The JSON object must have exactly "
    "these four keys:\n"
    '1. "story_text": a short narrative paragraph (3-5 sentences) continuing the story.\n'
    '2. "image_prompt": a highly descriptive, detailed prompt suitable for an AI image '
    "generator, matching the current scene and the chosen art style.\n"
    '3. "options": a list of 2 to 3 short, distinct strings representing the choices '
    "the reader can make next. If the story has concluded, this must be an empty list.\n"
    '4. "is_ending": a boolean. Set to true only when the story has reached a natural, '
    "satisfying conclusion (after roughly 6-10 chapters, or sooner if the narrative "
    "logically resolves). Otherwise false.\n"
    "Never break character. Never include text outside the JSON object."
)


@st.cache_resource
def get_gemini_client(key):
    """Securely cache the configured Gemini client so we don't reconfigure on every rerun."""
    return genai.Client(api_key=key)


# --- Session State Initialization ---
if "history" not in st.session_state:
    st.session_state.history = []  # list of parsed scene dicts

if "chat" not in st.session_state:
    st.session_state.chat = None

if "current_scene" not in st.session_state:
    st.session_state.current_scene = None

if "choice_log" not in st.session_state:
    st.session_state.choice_log = []

if "story_ended" not in st.session_state:
    st.session_state.story_ended = False


# =========================================================
# PHASE 2: THE STRUCTURED JSON ENGINE
# =========================================================

def parse_gemini_json(raw_text):
    """
    Gemini sometimes wraps JSON in ```json ... ``` fences even when told not to.
    Strip those defensively, then parse with the json module.
    """
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("```")[1]
        if cleaned.startswith("json"):
            cleaned = cleaned[4:]
    cleaned = cleaned.strip()

    try:
        data = json.loads(cleaned)
        data.setdefault("is_ending", False)
        return data
    except json.JSONDecodeError as e:
        # PHASE 5: Auto-repair attempt — if the response was cut off mid-generation
        # (truncated JSON), try closing any open brackets/braces before giving up.
        try:
            repaired = cleaned
            open_braces = repaired.count("{") - repaired.count("}")
            open_brackets = repaired.count("[") - repaired.count("]")
            # If we're inside an unterminated string, close it first
            if repaired.count('"') % 2 != 0:
                repaired += '"'
            repaired += "]" * max(open_brackets, 0)
            repaired += "}" * max(open_braces, 0)
            data = json.loads(repaired)
            data.setdefault("options", ["Continue"])
            data.setdefault("is_ending", False)
            print("\n\n===== JSON AUTO-REPAIRED SUCCESSFULLY =====\n\n")
            return data
        except json.JSONDecodeError:
            pass

        # Fallback so the app never crashes on a malformed response
        print(f"\n\n===== JSON PARSE ERROR =====\n{repr(e)}\n--- RAW RESPONSE TEXT ---\n{raw_text}\n=============================\n\n")
        return {
            "story_text": "The narrator pauses, gathering their thoughts...",
            "image_prompt": f"a mysterious {genre.lower()} scene, {art_style.lower()} style",
            "options": ["Continue"],
            "is_ending": False
        }


def request_next_scene(user_action, log_choice=True):
    """Send the user's chosen action to Gemini and parse the structured response."""
    with st.spinner("The story unfolds..."):
        try:
            response = st.session_state.chat.send_message(user_action)
            raw_text = response.text or ""
            print(f"\n\n===== RAW GEMINI RESPONSE =====\n{raw_text}\n================================\n\n")
            scene = parse_gemini_json(raw_text)
        except Exception as e:
            print(f"\n\n===== GEMINI ERROR =====\n{repr(e)}\n=========================\n\n")
            st.toast(f"⚠️ Story engine hiccup: {e}")
            scene = {
                "story_text": "Something disrupted the narrator's connection. Try again.",
                "image_prompt": f"a glitchy {genre.lower()} scene",
                "options": ["Retry"],
                "is_ending": False
            }

    if log_choice:
        st.session_state.choice_log.append(user_action)

    st.session_state.current_scene = scene
    st.session_state.history.append(scene)
    st.session_state.story_ended = scene.get("is_ending", False)


# =========================================================
# PHASE 4 (part): IMAGE + AUDIO GENERATION HELPERS
# =========================================================

def generate_scene_image(image_prompt, retry_seed=None):
    """Fetch an image from Pollinations AI. Returns bytes or None on failure."""
    try:
        full_prompt_text = f"{image_prompt}, {art_style} style"
        encoded_prompt = urllib.parse.quote(full_prompt_text)
        seed_param = f"&seed={retry_seed}" if retry_seed else ""
        url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=768&height=512{seed_param}"
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        return response.content
    except Exception as e:
        # PHASE 5: Graceful failure — never crash, just notify and continue
        print(f"\n\n===== IMAGE ERROR =====\n{repr(e)}\n========================\n\n")
        st.toast("🖼️ Image server is busy, skipping visual...")
        return None


def generate_narration_audio(story_text):
    """Convert story_text to speech using gTTS, honoring the chosen voice accent and speed."""
    try:
        tld = VOICE_TLD_MAP.get(narrator_voice, "com")
        slow = narration_speed == "Slow"
        tts = gTTS(text=story_text, lang="en", tld=tld, slow=slow)
        filename = f"narration_{int(time.time())}.mp3"
        filepath = os.path.join(tempfile.gettempdir(), filename)
        tts.save(filepath)
        return filepath
    except Exception as e:
        # PHASE 5: Graceful failure — audio is optional, story continues
        print(f"\n\n===== AUDIO ERROR =====\n{repr(e)}\n========================\n\n")
        st.toast("🔇 Narration engine is busy, continuing without audio...")
        return None


# =========================================================
# MAIN APP FLOW
# =========================================================

if not api_key:
    st.info("👈 Enter your Gemini API key in the sidebar to begin your story.")
    st.stop()

# Initialize the Gemini chat session on first run
if st.session_state.chat is None:
    client = get_gemini_client(api_key)
    st.session_state.chat = client.chats.create(
        model="gemini-3.5-flash",
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            response_mime_type="application/json",
            max_output_tokens=2048,
            thinking_config=types.ThinkingConfig(thinking_budget=0)
        )
    )

    name_instruction = (
        f"Name the protagonist '{protagonist_name}'. "
        if protagonist_name.strip()
        else "Give the protagonist a fitting name of your choice. "
    )
    opening_prompt = (
        f"Start a new {genre} story. {name_instruction}"
        f"Set the scene and introduce the protagonist. "
        f"Remember: respond ONLY with the required JSON object."
    )
    request_next_scene(opening_prompt)

# --- Render the current scene ---
scene = st.session_state.current_scene

if scene:
    col1, col2 = st.columns([1, 1])

    with col1:
        retry_key = f"retry_seed_{len(st.session_state.history)}"
        retry_seed = st.session_state.get(retry_key)
        img_bytes = generate_scene_image(scene["image_prompt"], retry_seed=retry_seed)
        if img_bytes:
            st.image(img_bytes, width='stretch')
            if st.button("🔁 Regenerate Image", key=f"retry_img_{len(st.session_state.history)}"):
                st.session_state[retry_key] = random.randint(1, 99999)
                st.rerun()
        else:
            st.warning("No visual available for this scene.")

    with col2:
        st.subheader("📜 The Story So Far")

        word_count = len(scene["story_text"].split())
        reading_seconds = max(5, round(word_count / 200 * 60))  # ~200 wpm average
        st.caption(f"📖 ~{reading_seconds}s read · {word_count} words")

        # Typewriter effect — only animate the newest scene, not on every rerun
        newest_key = f"typed_{len(st.session_state.history)}"
        if newest_key not in st.session_state:
            placeholder = st.empty()
            typed_text = ""
            for char in scene["story_text"]:
                typed_text += char
                placeholder.markdown(f'<p class="story-text">{typed_text}</p>', unsafe_allow_html=True)
                time.sleep(0.012)
            st.session_state[newest_key] = True
        else:
            st.markdown(f'<p class="story-text">{scene["story_text"]}</p>', unsafe_allow_html=True)

        audio_path = generate_narration_audio(scene["story_text"])
        if audio_path:
            st.audio(audio_path)

    st.divider()

    if st.session_state.story_ended:
        # --- ENDING SCREEN ---
        st.success("🎬 **THE END**")
        st.balloons()

        transcript_lines = [f"MULTI-MODAL VISUAL NOVEL — {genre} ({art_style})\n" + "=" * 50 + "\n"]
        for idx, past_scene in enumerate(st.session_state.history):
            transcript_lines.append(f"Chapter {idx + 1}:\n{past_scene['story_text']}\n")
        transcript = "\n".join(transcript_lines)

        st.download_button(
            "📥 Download Full Story Transcript",
            data=transcript,
            file_name="my_visual_novel_story.txt",
            mime="text/plain"
        )

        st.info(f"You completed this story in **{len(st.session_state.history)} chapters** "
                f"with **{len(st.session_state.choice_log)} choices** made.")

    else:
        st.subheader("What do you do?")

        # =========================================================
        # PHASE 3: DYNAMIC UI GENERATION
        # =========================================================
        option_cols = st.columns(len(scene["options"]))
        for i, option in enumerate(scene["options"]):
            if option_cols[i].button(option, width='stretch', key=f"opt_{len(st.session_state.history)}_{i}"):
                request_next_scene(option)
                st.rerun()

# --- Story log (collapsible) ---
if len(st.session_state.history) > 1:
    with st.expander("📖 Story Log"):
        for idx, past_scene in enumerate(st.session_state.history[:-1]):
            st.write(f"**Chapter {idx + 1}:** {past_scene['story_text']}")