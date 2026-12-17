# AI Interviewer

An AI-powered presentation coaching platform. Upload your slides, practise with Priya (a live AI coach), and receive a full scored report covering content, delivery, body language and slide quality.

---

## What it does

1. **Upload** a PDF, PPTX, or DOCX presentation.
2. **Configure** your audience type (general, teacher, examiner, investor, client) and experience level.
3. **Learn** — for beginners, Priya explains your material section by section before testing you.
4. **Practise** via text chat or a live AI video avatar (Beyond Presence + LiveKit).
5. **Review** a full scored report: per-question feedback, slide analysis, speech metrics, body language scores, and an improvement recommendation.

---

## Main features

| Feature | Description |
|---|---|
| Document-grounded questions | Questions are generated from your actual slides using a local TF-IDF RAG pipeline — not generic templates |
| Audience simulation | 6 audience types: General, Teacher, Examiner, Interview Panel, Investor, Client |
| Teaching mode | Priya teaches your material before asking questions (beginners) |
| Adaptive follow-ups | Follow-up questions probe gaps in your answers |
| Video coaching | Live AI avatar via Beyond Presence + LiveKit (requires paid Beyond Presence account) |
| Text coaching | Full text-only practice mode — no account or hardware required |
| Slide analysis | Per-slide scores, issue detection, and overall deck evaluation (PPTX only) |
| Speech analysis | Filler words, repetition, speaking pace (WPM), and pause detection |
| Body language scoring | Posture, eye contact, gestures, framing (video mode only, requires camera) |
| Multilingual | Supports English, Arabic, French, Spanish, German |
| Local accounts | Optional sign-up/login backed by local SQLite — no external auth service |

---

## How it works

```
User uploads document
        │
        ▼
Document text extracted (PDF / PPTX / DOCX)
        │
        ▼
Text indexed into local TF-IDF RAG store (rag_store.db)
        │
        ▼
Groq LLM generates questions grounded in your content
        │
   ┌────┴────┐
   │         │
Teaching  Practice
  mode      mode
   │         │
   │    ┌────┴────┐
   │    │         │
   │   Text     Video
   │   chat    (LiveKit
   │             +BEY)
   │         │
   └────┬────┘
        │
        ▼
Groq scores every answer
        │
        ▼
Full scorecard: content, slides, speech, body language
```

**Technology stack**

| Layer | Tool |
|---|---|
| Frontend | Streamlit 1.68+ |
| LLM | Groq (`openai/gpt-oss-120b`) |
| RAG | Custom TF-IDF (no external embedding library) |
| Document parsing | pypdf, python-pptx, python-docx |
| Video / avatar | LiveKit Agents + Beyond Presence (BEY) |
| Body language | MediaPipe |
| Auth | Local SQLite + PBKDF2-SHA256 |
| LiveKit client host | FastAPI + Uvicorn |

---

## Requirements and prerequisites

### System requirements

| Requirement | Version |
|---|---|
| Python | **3.11 or 3.12** |
| Operating system | Windows 10/11, macOS 12+, Ubuntu 22.04+ |
| RAM | 4 GB minimum; 8 GB recommended (MediaPipe) |
| Camera | Optional — required for body language analysis only |
| Microphone | Optional — required for video interview mode only |

### External accounts and API keys

You need **all three** of the following for full functionality. Text-only practice works with Groq alone.

| Service | Purpose | Sign-up link |
|---|---|---|
| **Groq** | LLM for questions, evaluation and teaching | https://console.groq.com |
| **Beyond Presence** | AI video avatar | https://app.bey.dev |
| **LiveKit Cloud** | Real-time video transport | https://cloud.livekit.io |

---

## Installation

### 1. Install Python 3.12

Download from https://www.python.org/downloads/ and run the installer.

Verify:

```powershell
python --version
# Should print Python 3.12.x
```

### 2. Clone or download the project

```powershell
git clone https://github.com/YOUR_USERNAME/ai-interviewer.git
cd ai-interviewer
```

Or download and extract the ZIP from GitHub.

### 3. Create a virtual environment and install dependencies

**Text practice only (Streamlit app — also what Streamlit Community Cloud installs):**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

**Full local setup (includes LiveKit worker, LiveKit server, and MediaPipe body language analysis):**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-video.txt
```

**On macOS / Linux (text only):**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

**On macOS / Linux (full local video):**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements-video.txt
```

> `requirements-video.txt` includes everything in `requirements.txt` plus `livekit-agents`, the LiveKit plugins, `mediapipe`, `fastapi`, and `uvicorn` — the packages only needed by the two video worker processes. These cannot run on Streamlit Community Cloud.

### 4. Configure environment variables

Copy the example file and fill in your real values:

```powershell
Copy-Item .env.example .env
```

Open `.env` in any text editor and replace each placeholder:

```env
GROQ_API_KEY="your_groq_api_key"
BEY_API_KEY="your_beyond_presence_api_key"
BEY_AVATAR_ID="your_beyond_presence_avatar_id"
LIVEKIT_URL="wss://your-project.livekit.cloud"
LIVEKIT_API_KEY="your_livekit_api_key"
LIVEKIT_API_SECRET="your_livekit_api_secret"
```

Where to find each key:

- **GROQ_API_KEY** — https://console.groq.com → API Keys → Create API key
- **BEY_API_KEY** — https://app.bey.dev → Settings → API key
- **BEY_AVATAR_ID** — https://app.bey.dev → Avatars → copy the avatar UUID
- **LIVEKIT_URL**, **LIVEKIT_API_KEY**, **LIVEKIT_API_SECRET** — https://cloud.livekit.io → your project → Settings → Keys

> **Text practice only?** You only need `GROQ_API_KEY`. The other keys are required only for video interview mode.

---

## Running the application

The application uses three separate processes. Open three terminals in the project folder.

**Terminal 1 — Streamlit (main app):**

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8503
```

**Terminal 2 — LiveKit client host** *(required for video interviews only)*:

```powershell
.\.venv\Scripts\python.exe livekit_server.py
```

**Terminal 3 — LiveKit avatar worker** *(required for video interviews only)*:

```powershell
.\.venv\Scripts\python.exe livekit_worker.py dev
```

Then open your browser at **http://localhost:8503**.

> **Text practice only**: you only need Terminal 1. Skip Terminals 2 and 3.

---

## Environment configuration

| Variable | Required | Description |
|---|---|---|
| `GROQ_API_KEY` | Yes | Groq API key for the LLM |
| `BEY_API_KEY` | Video only | Beyond Presence API key |
| `BEY_AVATAR_ID` | Video only | UUID of your Beyond Presence avatar |
| `LIVEKIT_URL` | Video only | `wss://` URL of your LiveKit Cloud project |
| `LIVEKIT_API_KEY` | Video only | LiveKit API key |
| `LIVEKIT_API_SECRET` | Video only | LiveKit API secret |
| `LIVEKIT_CLIENT_URL` | Video / hosted | Public URL where `livekit_server.py` is accessible from the browser. Defaults to `http://127.0.0.1:8502` (local only). |

---

## Streamlit Community Cloud deployment

### What works on Streamlit Community Cloud

| Feature | Works? | Notes |
|---|---|---|
| Landing page | ✅ Yes | Fully static |
| Text interview | ✅ Yes | Requires `GROQ_API_KEY` in Secrets |
| Document upload | ✅ Yes | PDF, PPTX, DOCX up to 5 MB |
| Question generation | ✅ Yes | Via Groq API |
| AI evaluation and scoring | ✅ Yes | Via Groq API |
| Multilingual text practice | ✅ Yes | All 5 supported languages |
| User accounts (sign-up/login) | ⚠️ Partial | SQLite works but data is lost on restart — see note below |
| Slide analysis | ✅ Yes | PPTX files only |
| Speech analysis | ✅ Yes | Text answers only (no audio on Cloud) |

### What does NOT work on Streamlit Community Cloud

| Feature | Reason |
|---|---|
| **Video Practice** | Requires `livekit_worker.py` and `livekit_server.py` running as separate server processes — Streamlit Cloud runs only one Python process |
| **Live AI avatar (Beyond Presence)** | Requires the LiveKit worker; not available on Cloud |
| **Body language analysis** | Requires camera access through the LiveKit worker; not available on Cloud |
| **Audio recording** | LiveKit WebRTC audio pipeline is unavailable without the worker |

### Deploying to Streamlit Community Cloud

1. Push the repository to GitHub (see below for which files to include).
2. Go to https://share.streamlit.io → **New app** → select your repository and `app.py`.
3. Under **Advanced settings → Secrets**, add:

```toml
GROQ_API_KEY = "your_groq_api_key"

# Only needed if you want video mode available (still requires external servers)
BEY_API_KEY = "your_bey_api_key"
BEY_AVATAR_ID = "your_avatar_uuid"
LIVEKIT_URL = "wss://your-project.livekit.cloud"
LIVEKIT_API_KEY = "your_livekit_api_key"
LIVEKIT_API_SECRET = "your_livekit_api_secret"
LIVEKIT_CLIENT_URL = "https://your-public-livekit-server.example.com"
```

4. Click **Deploy**.

A template for these secrets is in `.streamlit/secrets.toml.example`.

### SQLite persistence on hosted deployments

The three SQLite databases (`interviews.db`, `rag_store.db`, `users.db`) are created automatically at first run. On **Streamlit Community Cloud**, the filesystem is **ephemeral**: all three databases are wiped every time the app restarts or is redeployed. This means:

- Interview history is not preserved across restarts.
- User accounts created via sign-up are lost on restart — users must re-register.
- Each new session gets a fresh RAG index.

This is by design for local/development use. For a persistent hosted deployment, replace SQLite with a hosted database such as PostgreSQL (Supabase, Railway, Neon) and update `auth.py` and `interview_store.py` accordingly.

---

## How to use the main features

### Text practice (quickest start)

1. Open http://localhost:8503
2. Click **Start session**
3. Select your goals and experience level on the onboarding screen
4. Click **Continue to Setup →**
5. Upload a PDF, PPTX, or DOCX
6. Optionally enter a topic, choose your audience, language and session duration
7. Enter your name and click **Start Practice →**
8. Choose **Text Practice**
9. Answer each question in the chat box
10. Click **Finish & Score** to view your scored report

### Video practice

Requires all three terminals running and all six environment variables set.

Follow the same steps as text practice, but choose **Video Practice** in step 8. Allow microphone and camera access when prompted.

> **Note:** Beyond Presence offers a limited number of free avatar minutes. Once the free quota is exhausted, the app shows a warning and falls back to text mode automatically.

### Learning mode (beginners)

Select **Learn & understand** in the goals step on the onboarding screen. Priya will explain your presentation material before asking questions. You can ask follow-up questions during the teaching phase.

---

## Running tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Expected output: **4 tests, 0 failures**.

---

## Common errors and solutions

| Error | Cause | Fix |
|---|---|---|
| `A required API key is missing` | `.env` not created or key not filled in | Copy `.env.example` to `.env` and add your keys |
| `No readable text found in this PDF` | Scanned/image PDF | Use a text-based PDF where you can copy text |
| `No text found in this PowerPoint file` | Empty or image-only slides | Add text to your slides |
| `'pptx' is a legacy .ppt file` | Old binary PowerPoint format | Save the file as `.pptx` in PowerPoint or LibreOffice |
| `Free avatar minutes are used up` | Beyond Presence free quota exhausted | Upgrade your Beyond Presence plan or use text mode |
| LiveKit worker `AttributeError: module 'mediapipe'` | Incompatible mediapipe version | Update: `pip install --upgrade mediapipe` |
| `Connection refused` on video interview | LiveKit worker not running | Start Terminal 3 (`livekit_worker.py dev`) |
| Streamlit shows blank page | Port 8503 already in use | Use `--server.port 8504` or stop the other process |

---

## Project structure

```
ai-interviewer/
│
├── app.py                   # Main Streamlit application (all screens and routing)
├── landing.py               # Landing page (HTML component)
├── auth.py                  # Local account registration and login
│
├── ai_helpers.py            # Groq API: question generation, evaluation, teaching
├── document_processor.py    # Document text extraction (PDF, PPTX, DOCX)
├── rag_pipeline.py          # Local TF-IDF RAG: index and retrieve document chunks
├── interview_logic.py       # Build LiveKit agent instructions
├── interview_store.py       # SQLite: transcripts, speech, body, slide, audience data
│
├── slide_analysis.py        # Per-slide PPTX extraction and LLM scoring
├── speech_analysis.py       # Filler words, pace, timing, volume analysis
├── body_language_analysis.py# MediaPipe: posture, eye contact, gestures, framing
│
├── avatar.py                # Beyond Presence avatar creation and usage check
├── livekit_server.py        # FastAPI server: serves livekit_client.html on :8502
├── livekit_client.html      # Browser-side LiveKit WebRTC client
├── livekit_worker.py        # LiveKit Agents worker (avatar + STT + TTS + recording)
│
├── utils.py                 # Shared helpers: get_key(), read_resume(), clean_one_line()
│
├── tests/
│   ├── __init__.py
│   ├── test_interview_logic.py
│   └── test_interview_store.py
│
├── .streamlit/
│   ├── config.toml          # Streamlit theme and upload size settings
│   └── secrets.toml.example # Secrets template for Streamlit Cloud
│
├── requirements.txt         # Streamlit app dependencies (text interview + Streamlit Cloud)
├── requirements-video.txt   # Full local dev (adds LiveKit worker, MediaPipe, FastAPI)
├── packages.txt             # Linux system packages (mediapipe deps for Streamlit Cloud)
├── runtime.txt              # Specifies Python 3.12 for Streamlit Community Cloud
├── LICENSE
├── .env.example
├── .gitignore
├── CONTRIBUTING.md
└── README.md
```

**Auto-created at runtime (not committed to git):**

```
interviews.db    # Transcripts, speech data, body data, slide analysis
rag_store.db     # TF-IDF document chunks per session
users.db         # Local account store (optional auth)
```

---

## Limitations and known issues

| Limitation | Detail |
|---|---|
| Beyond Presence free quota | The free plan has a limited number of avatar minutes per month. The app shows a warning when exhausted and text mode remains available. |
| Body language | Requires camera access in video mode. MediaPipe runs on CPU; analysis may be slow on older hardware. |
| Slide images | The LLM is text-only. Images in slides are flagged as present but their content is not evaluated. |
| Legacy `.ppt` files | Only `.pptx` is supported. Convert `.ppt` files to `.pptx` before uploading. |
| Scanned PDFs | PDFs that are images (no selectable text) cannot be parsed. Use a text-based PDF. |
| Groq model availability | The app uses `openai/gpt-oss-120b` via Groq's routing. If this model is unavailable, the app will show an error. |
| No cloud auth | Accounts are stored in a local SQLite file (`users.db`). There is no cloud sync. |
| Single-user deployment | The local databases are not safe for concurrent access from multiple machines. |
| SQLite on hosted platforms | Data does not persist across restarts on Streamlit Community Cloud. See the deployment section above. |
| Video on hosted platforms | Video Practice, body language and live avatar require two additional server processes that cannot run on Streamlit Community Cloud. |

---

## License

This project is released under the [MIT License](LICENSE).

Copyright (c) 2026 emanadan418-stack

---

## Third-party services

This project integrates three paid external services:

- **Groq** — usage-based pricing; see https://console.groq.com/settings/billing
- **Beyond Presence** — avatar minutes are metered; see https://app.bey.dev/pricing
- **LiveKit Cloud** — usage-based pricing; see https://livekit.io/pricing

A free tier is available for each service and is sufficient for development and testing.
