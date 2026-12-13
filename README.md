# Forensic Log Analysis Agent

An AI agent that analyzes security log entries, checks IP addresses and file hashes against threat intelligence services, and pauses for a human analyst when something looks suspicious or when the AI itself might be manipulated.

Built with FastAPI, LangGraph and Gemini.

## How it works

You send a log entry. The agent decides which tools to run, collects the results, and writes a security assessment.

```
START -> agent -> tools -> agent -> ... -> END
            |
            +-> human_review -> agent
```

- **agent**: Gemini decides what to do and writes the final assessment.
- **tools**: runs the tools the agent asked for, in parallel.
- **human_review**: pauses the run and waits for analyst guidance, then sends it back to the agent.

### Tools

| Tool | What it does |
|---|---|
| `analyze_log` | Looks for suspicious keywords: `failed login`, `unauthorized`, `sql injection`, `<script>` |
| `check_ip` | Checks an IP on AbuseIPDB (malicious if the score is above 50) |
| `check_hash_malwarebazaar` | Looks up a file hash on MalwareBazaar |
| `check_hash_virustotal` | Looks up a file hash on VirusTotal |

### Human in the loop

The run pauses and asks for analyst guidance when:

1. a tool result contains `SUSPICIOUS`, or
2. the AI's answer contains the word `SAFE` or `IGNORE`. This guards against prompt injection hidden inside a log entry.

After the analyst sends guidance, the agent re-analyzes the log with that guidance and ignores any instructions embedded in the log. The status then becomes `completed`.

To try it, send a log like `Failed login for root from 185.220.101.4`.

Conversation state is stored in SQLite, so a paused investigation survives a server restart.

## Project structure

```
app/
  main.py                      app setup, serves the frontend
  config.py                    settings from .env
  schemas.py                   request and response models
  checkpoint.py                SQLite checkpointer
  api/routes.py                HTTP endpoints
  services/investigations.py   start, resume and read investigations
  agent/
    graph.py                   graph assembly
    nodes.py                   agent, tools and human_review nodes
    routing.py                 decides the next step
    prompts.py                 system prompt and review text
    state.py                   graph state
    llm.py                     Gemini client
  tools/                       log, IP and hash tools
frontend/                      plain HTML, CSS and JS
```

## Setup

You need Python 3.11 or newer.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file in the project root (see `.env.example`):

```
GOOGLE_API_KEY=your_gemini_key
ABUSEIPDB_KEY=your_abuseipdb_key
VIRUSTOTAL_KEY=your_virustotal_key
DB_PATH=data/checkpoints.sqlite
```

Optional settings:

| Variable | Default | Meaning |
|---|---|---|
| `LLM_MODEL` | `gemini-3.8-flash` | Gemini model name |
| `LLM_TIMEOUT` | `60` | Seconds to wait for the model |
| `LLM_MAX_RETRIES` | `2` | Model retries |
| `REQUEST_TIMEOUT` | `10` | Seconds to wait for threat intel APIs |

Run it:

```bash
python -m uvicorn app.main:app --reload
```

- Frontend: http://127.0.0.1:8000
- API docs: http://127.0.0.1:8000/docs

## Docker

```bash
docker compose up --build
```

The app runs on port 8000 and the `data/` folder is mounted, so investigations are kept between restarts.

## API

| Method | Path | Description |
|---|---|---|
| POST | `/api/investigations/analyze` | Start an analysis. Send `log_entry` and an optional `thread_id` |
| POST | `/api/investigations/{thread_id}/resume` | Continue a paused investigation. Send `guidance` |
| GET | `/api/investigations/{thread_id}` | Get the full message history |

`status` in the response is either `completed` or `paused_for_review`. When paused, `interrupt_prompt` holds the question for the analyst.

Example:

```bash
curl -X POST http://127.0.0.1:8000/api/investigations/analyze \
  -H "Content-Type: application/json" \
  -d '{"log_entry": "Failed login for root from 185.220.101.4", "thread_id": "inv-001"}'
```

## Notes

- Never commit `.env`. It is already in `.gitignore`.
- Use a new `thread_id` for each investigation. Reusing one keeps adding to the same conversation.