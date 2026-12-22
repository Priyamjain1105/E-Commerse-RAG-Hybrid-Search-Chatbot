# Simple Agentic Chatbot (`agent_chatbot_s`)

A simplified, single-file Flask + LangChain (`create_agent`) chatbot powered by Google Gemini.

## Setup

```powershell
cd agent_chatbot_s
uv venv
.\.venv\Scripts\Activate.ps1
uv pip install -r requirements.txt
```

Create `.env` in this folder or the repository root (see `.env.example`) with your key:

```env
GOOGLE_API_KEY=your_google_api_key_here
LLM_MODEL=google_genai:gemini-3.5-flash-lite
```

## Run

```powershell
python run.py
```

Open `http://127.0.0.1:5000`.

## Deploy to Vercel

- Set **Root Directory** to `agent_chatbot_s`.
- Add `GOOGLE_API_KEY` (and optionally `LLM_MODEL`) in Vercel **Settings → Environment Variables**.
- Deploy (`vercel.json` builds `run.py` with `@vercel/python`).
