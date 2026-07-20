# 📖 Multi-Modal Visual Novel

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9%2B-blue?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Streamlit-App-FF4B4B?logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/Gemini-API-4285F4?logo=google&logoColor=white" alt="Gemini">
  <img src="https://img.shields.io/badge/Status-Active-brightgreen" alt="Status">
</p>

<p align="center">
  An AI-powered <b>"Choose Your Own Adventure"</b> engine — combining stateful text generation, structured JSON parsing, dynamic UI, AI-generated visuals, and text-to-speech narration into one interactive Streamlit app.
</p>

<p align="center">
  Built as the Capstone Project for the <b>MirAI School of Technology Virtual Summer Internship 2026 — "AI Builder" Track</b>
</p>

---

## 🎥 Demo

**Watch the full playthrough here:** [▶️ Demo Video](https://drive.google.com/file/d/1_Kcrzgw0FEshu5WxObfYPdaxa-UbhCsI/view?usp=sharing)

*(The video shows the AI generating story text, images, and narration in real time, along with dynamically generated choice buttons that change every scene.)*

### Screenshots

<p align="center">
  <img src="screenshots/frontpage.png" width="45%" alt="App front page">
  <img src="screenshots/the_end.png" width="45%" alt="Story ending screen">
</p>

<p align="center">
  <i>Left: the story engine in action with live narration and dynamic choices. Right: the AI-detected ending screen with transcript export.</i>
</p>

---

## 📋 Table of Contents

- [Features](#-features)
- [Architecture](#-architecture)
- [Tech Stack](#️-tech-stack)
- [Getting Started](#-getting-started)
- [Project Structure](#-project-structure)
- [Engineering Highlights](#-engineering-highlights)
- [Acknowledgements](#-acknowledgements)

---

## ✨ Features

| Category | Feature | Description |
|---|---|---|
| 🎭 Core Engine | Structured JSON generation | Gemini returns story text, an image prompt, and choices as strict JSON on every turn |
| 🎭 Core Engine | Dynamic UI | Choice buttons are generated on the fly from the AI's own output — never hardcoded |
| 🎭 Core Engine | Stateful chat | Full conversation history persists via `session_state`, maintaining narrative continuity |
| 🖼️ Visuals | AI-generated scene art | Every chapter's `image_prompt` is rendered through Pollinations AI |
| 🖼️ Visuals | Style customization | Genre, art style, and character name all shape the story and visuals |
| 🔊 Audio | Text-to-speech narration | Story text is converted to spoken narration via gTTS |
| 🔊 Audio | Voice & speed control | Choose narrator accent (US/British/Australian/Indian) and reading speed |
| 🎬 Story Arc | Ending detection | The AI signals when the story reaches a natural conclusion, triggering a dedicated end screen |
| 🎬 Story Arc | Transcript export | Download the complete playthrough as a text file once the story ends |
| 🛡️ Reliability | Graceful failure handling | Every API call (text, image, audio) is wrapped in error handling with user-friendly fallbacks |
| 🛡️ Reliability | JSON auto-repair | Truncated or malformed AI responses are automatically repaired before falling back |
| 📊 UX Polish | Live stats, typewriter effect, reading-time estimate, adjustable text size | Small touches that make the experience feel like a real interactive book |

---

## 🏗️ Architecture

```
User Choice (dynamic button)
        │
        ▼
Gemini Chat Session (stateful, cached client)
        │  ── system instruction enforces strict JSON schema
        ▼
JSON Parser  ──▶  auto-repair on truncation  ──▶  safe fallback on failure
        │
        ├──▶ story_text  ──▶ typewriter render + gTTS narration ──▶ st.audio()
        ├──▶ image_prompt ──▶ Pollinations AI ──▶ st.image()
        └──▶ options[]    ──▶ dynamically generated st.button() loop
```

---

## 🛠️ Tech Stack

- **[Streamlit](https://streamlit.io/)** — UI framework
- **[Google Gemini API](https://ai.google.dev/)** (`google-genai` SDK, `gemini-3.5-flash`) — stateful story generation
- **[Pollinations AI](https://pollinations.ai/)** — text-to-image generation
- **[gTTS](https://pypi.org/project/gTTS/)** — text-to-speech narration
- Python standard libraries — `json`, `urllib.parse`, `tempfile`, `random`

---

## 🚀 Getting Started

### Prerequisites
- Python 3.9+
- A free [Gemini API key](https://aistudio.google.com/apikey)

### Installation

```bash
git clone https://github.com/your-username/multi-modal-visual-novel.git
cd multi-modal-visual-novel

python -m venv venv
source venv/bin/activate     # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

Open the local URL shown in your terminal, paste your Gemini API key into the sidebar, and start your story.

---

## 📁 Project Structure

```
multi-modal-visual-novel/
├── app.py              # Main Streamlit application
├── requirements.txt    # Python dependencies
├── .gitignore
└── README.md
```

---

## 🔍 Engineering Highlights

This project required independently researching and implementing three concepts not covered in live sessions:

**1. Structured JSON Parsing**
The AI is instructed via a system prompt to return only a JSON object with `story_text`, `image_prompt`, `options`, and `is_ending`. Responses are parsed with Python's `json` module, with a defensive auto-repair step that closes unterminated brackets/strings if a response is cut off mid-generation (a real issue encountered with Gemini's internal "thinking" tokens consuming the output budget — solved by explicitly disabling `thinking_budget`).

**2. Dynamic UI Generation**
Because the number and content of choices is decided entirely by the AI, `st.chat_input()` cannot be used. Instead, a `for` loop iterates over the parsed `options` list and generates a fresh `st.button()` for each one, wired to send that exact choice back to Gemini.

**3. Audio Integration (TTS)**
Each scene's narrative text is converted to speech using `gTTS`, saved to a cross-platform temp directory, and played back with `st.audio()` — with configurable narrator accent and speaking speed.

**Graceful degradation:** every external call (Gemini, Pollinations, gTTS) is wrapped in `try/except`. If an API is slow or unavailable, the app shows a toast notification and continues the story instead of crashing.

---

## 🙏 Acknowledgements

Built as the Capstone Project for the **MirAI School of Technology** Virtual Summer Internship 2026 — *AI Builder Track*.

Powered by Google Gemini and Pollinations AI.
