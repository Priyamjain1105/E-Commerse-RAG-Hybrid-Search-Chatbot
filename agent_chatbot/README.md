# Agentic Chatbot (Flask + LangChain Agents)

A minimal Python Flask chatbot powered by `langchain.agents.create_agent` and Google Gemini (`langchain-google-genai`). It takes user input via a web UI or `POST /chat` and returns the agent's output, with built-in `get_current_time` and `calculate` tools.

## Local Setup (using `uv`)

```powershell
cd agent_chatbot
uv venv
.\.venv\Scripts\Activate.ps1
uv pip install -r requirements.txt
```

Set your Google Gemini API key in `agent_chatbot\.env` (see `.env.example`):

```env
GOOGLE_API_KEY=your_google_api_key_here
LLM_MODEL=google_genai:gemini-2.5-flash
```

## Run Locally

```powershell
python run.py
```

Open `http://127.0.0.1:5000` in your browser, or send a request directly:

```powershell
Invoke-RestMethod -Uri http://127.0.0.1:5000/chat -Method Post -ContentType "application/json" -Body '{"message": "What is 24 * 17?"}'
```

## Deploy to Vercel

1. **Via Vercel CLI** (from inside `agent_chatbot`):
   ```powershell
   cd agent_chatbot
   vercel
   ```
   Add `GOOGLE_API_KEY` (and optionally `LLM_MODEL`) as environment variables in Vercel (`vercel env add GOOGLE_API_KEY`) and redeploy with `vercel --prod`.

2. **Via GitHub Import in Vercel Dashboard**:
   - Import the repository and set **Root Directory** to `agent_chatbot`.
   - Add `GOOGLE_API_KEY` (and optionally `LLM_MODEL`) under **Settings → Environment Variables**.
   - Deploy (configured in `pyproject.toml` with `entrypoint = "run:app"` so Vercel serves `run.py` directly without `vercel.json` URL rewrites).
