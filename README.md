<div align="center">

# 📖 Multi-Modal Visual Novel

### An AI-Powered "Choose Your Own Adventure" Engine

<img src="https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white" alt="Python">
<img src="https://img.shields.io/badge/Streamlit-App-FF4B4B?logo=streamlit&logoColor=white" alt="Streamlit">
<img src="https://img.shields.io/badge/Google_Gemini-3.5_Flash-4285F4?logo=google&logoColor=white" alt="Gemini">
<img src="https://img.shields.io/badge/Status-Active-brightgreen" alt="Status">
<img src="https://img.shields.io/badge/License-MIT-lightgrey" alt="License">

*Every scene, every choice, every voice — generated live by AI.*

**[▶️ Watch Demo Video](https://drive.google.com/file/d/1_Kcrzgw0FEshu5WxObfYPdaxa-UbhCsI/view?usp=sharing)** &nbsp;|&nbsp; **[🚀 Quick Start](#-getting-started)** &nbsp;|&nbsp; **[🏗️ Architecture](#️-architecture)**

</div>

---

## 🎬 What Is This?

**Multi-Modal Visual Novel** turns a single Gemini API call into an entire playable story engine. On every turn, the AI simultaneously writes the next chapter, designs the scene's artwork prompt, and proposes the choices — all as a single structured JSON object that the app parses, renders, narrates, and turns into clickable UI, live.

No two playthroughs are the same. No choice is ever hardcoded.

This was built as the Capstone Project for the **MirAI School of Technology Virtual Summer Internship 2026 — "AI Builder" Track**, whose core challenge was to independently research and implement three concepts never covered in live sessions: **structured JSON parsing, dynamic UI generation, and audio (TTS) integration.**

---

## 🖼️ See It In Action

<div align="center">
<table>
<tr>
<td width="50%" align="center"><b>The Story Engine</b></td>
<td width="50%" align="center"><b>AI-Detected Ending</b></td>
</tr>
<tr>
<td><img src="screenshot/Frontpage.png" width="100%"></td>
<td><img src="screenshot/The End.png" width="100%"></td>
</tr>
<tr>
<td align="center"><i>Live narration, AI-generated art, and dynamic choice buttons</i></td>
<td align="center"><i>The AI signals its own story conclusion + one-click transcript export</i></td>
</tr>
</table>
</div>

---

## ✨ Features

<table>
<tr><th align="left">🎭 Core Engine</th><th align="left">🖼️ Visuals & Audio</th><th align="left">🛡️ Reliability</th></tr>
<tr valign="top">
<td>

- Structured JSON generation (`story_text`, `image_prompt`, `options`, `is_ending`)
- Fully dynamic UI — choice buttons never hardcoded
- Stateful multi-turn chat via `session_state`
- AI-driven ending detection + transcript export

</td>
<td>

- Live AI-generated scene art (Pollinations)
- Text-to-speech narration (gTTS)
- Selectable narrator accent & speed
- Genre, art style & character name customization

</td>
<td>

- Every API call wrapped in `try/except`
- Auto-repair for truncated/malformed JSON
- Cross-platform temp file handling
- Toast-based, non-crashing error UX

</td>
</tr>
</table>

**Plus:** live chapter/choice stats, typewriter text animation, reading-time estimates, and adjustable text size for accessibility.

---

## 🕹️ How to Play

1. Paste a free [Gemini API key](https://aistudio.google.com/apikey) into the sidebar
2. Choose a genre, art style, narrator voice — and optionally name your character
3. Read, listen, and pick from the AI's own generated choices
4. Keep going — art, narration, and options regenerate every scene
5. When the story naturally concludes, download the full transcript

---

## 🏗️ Architecture

```
                         User clicks a dynamically generated choice
                                          │
                                          ▼
                    Gemini Chat Session  (cached client, full history)
                    system instruction enforces a strict JSON schema
                                          │
                                          ▼
                 JSON Parser → auto-repair on truncation → safe fallback
                                          │
                ┌─────────────────────────┼─────────────────────────┐
                ▼                         ▼                         ▼
         story_text                image_prompt                options[]
     typewriter + gTTS          Pollinations AI → image      dynamic st.button()
       → st.audio()                  → st.image()              loop → next turn
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| UI / App framework | [Streamlit](https://streamlit.io/) |
| Story generation | [Google Gemini API](https://ai.google.dev/) — `google-genai` SDK, `gemini-3.5-flash` |
| Image generation | [Pollinations AI](https://pollinations.ai/) |
| Text-to-speech | [gTTS](https://pypi.org/project/gTTS/) |
| Core logic | Python (`json`, `urllib.parse`, `tempfile`, `random`) |

---

## 🚀 Getting Started

**Prerequisites:** Python 3.9+, a free [Gemini API key](https://aistudio.google.com/apikey)

```bash
git clone https://github.com/Aarti-1209/multi-modal-visual-novel.git
cd multi-modal-visual-novel

python -m venv venv
source venv/bin/activate     # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

Open the local URL shown in your terminal, paste your API key into the sidebar, and start your story.

---

## 📁 Project Structure

```
multi-modal-visual-novel/
├── app.py              # Main Streamlit application
├── requirements.txt    # Python dependencies
├── LICENSE
├── README.md
└── screenshot/
    ├── Frontpage.png
    └── The End.png
```

---

## 🔍 Engineering Deep Dive

**1. Structured JSON Parsing** — The AI is constrained via `system_instruction` and `response_mime_type="application/json"` to return exactly four keys every turn. Python's `json` module parses the response; a custom repair step closes unterminated brackets/strings if a response is cut off before falling back to a safe default scene.

**2. Dynamic UI Generation** — Because the AI decides both the number and content of choices, `st.chat_input()` isn't viable. A `for` loop iterates over the parsed `options` list, generating a fresh `st.button()` per choice, each wired to send that exact text back to Gemini as the next turn.

**3. Audio Integration (TTS)** — Every chapter's `story_text` is synthesized with `gTTS`, saved to a cross-platform temp directory, and streamed back with `st.audio()` — with configurable narrator accent and speaking speed.

**4. Graceful Degradation** — Every external call (Gemini, Pollinations, gTTS) is isolated in `try/except`. A failure surfaces as a toast notification, never a crash, and the story simply continues.

---

## 🐞 Real Challenges Solved

| Challenge | Root Cause | Fix |
|---|---|---|
| Story responses truncated mid-JSON | Gemini 3.5 Flash's internal "thinking" tokens silently ate the `max_output_tokens` budget before the visible answer was written | Set `thinking_budget=0` and raised `max_output_tokens`, giving the full budget to the actual JSON |
| Occasional malformed JSON | Edge-case truncation / network hiccups | Added an auto-repair step that closes unterminated strings/brackets before falling back |
| Audio worked on Mac/Linux, failed on Windows | Hardcoded `/tmp` path, which doesn't exist on Windows | Switched to `tempfile.gettempdir()` for a cross-platform path |
| Pollinations image requests silently failing | Prompts with punctuation/apostrophes weren't URL-encoded | Applied `urllib.parse.quote()` before building the request URL |
| `google-generativeai` deprecation warning | Google sunset the legacy SDK | Migrated fully to the new `google-genai` SDK on `gemini-3.5-flash` |

---

## 🔮 Future Improvements

- Persistent save/resume across sessions
- Genre-based ambient background music
- Visual map of past choices / branching story tree

---

## 📄 License

Licensed under the [MIT License](LICENSE) — fork it, learn from it, build on it.

---

<div align="center">

Built for the **MirAI School of Technology** Virtual Summer Internship 2026 — *AI Builder Track*

Powered by Google Gemini & Pollinations AI

</div>
