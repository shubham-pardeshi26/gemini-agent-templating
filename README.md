# Gemini-Agent

Two multi-agent micro-projects built on Google Gemini (`gemini-2.5-flash`) with a shared core (config, client, logger, prompts).

## Projects

| Project | Purpose |
|---|---|
| `research_agents/` | Manager → Researcher → Summarizer → Writer pipeline that produces a polished doc on a given topic. |
| `incident_agents/` | Incident Manager → Log Agent → RCA Agent → Recommendation Agent pipeline that ingests logs and returns findings, root cause, and remediation. |

## Structure

```
Gemini-Agent/
├── shared/                    # common code (single source of truth)
│   ├── config.py              # loads .env, exposes GEMINI_API_KEY
│   ├── gemini_client.py       # initialized genai client
│   ├── logger.py              # Logger.get(name) factory
│   └── prompts.py             # all system prompts
│
├── research_agents/
│   ├── main.py
│   ├── agents/
│   │   ├── manager.py
│   │   ├── researcher.py
│   │   ├── summarizer.py
│   │   └── writer.py
│   ├── tools/
│   │   └── web_search.py
│   ├── requirements.txt
│   └── venv-research/         # virtualenv (gitignored)
│
├── incident_agents/
│   ├── main.py
│   ├── agents/
│   │   ├── incident_manager.py
│   │   ├── log_agent.py
│   │   ├── rca_agent.py
│   │   └── recommendation_agent.py
│   ├── sample_data/
│   │   └── logs.txt
│   ├── requirements.txt
│   └── venv-incident/         # virtualenv (gitignored)
│
└── .env                       # GEMINI_API_KEY=... (gitignored)
```

`main.py` in each project prepends the repo root to `sys.path` so `from shared.X import Y` resolves.

## Setup

1. Clone the repo and `cd` into it.
2. Create a `.env` at the repo root:
   ```
   GEMINI_API_KEY="your-key-here"
   ```
3. Create virtualenvs and install deps:
   ```bash
   # research_agents
   cd research_agents
   python3 -m venv venv-research
   source venv-research/bin/activate
   pip install -r requirements.txt
   deactivate
   cd ..

   # incident_agents
   cd incident_agents
   python3 -m venv venv-incident
   source venv-incident/bin/activate
   pip install -r requirements.txt
   deactivate
   cd ..
   ```

## Run

```bash
# research pipeline
cd research_agents
./venv-research/bin/python main.py

# incident pipeline
cd incident_agents
./venv-incident/bin/python main.py
```

Each agent emits structured logs via the shared `Logger`:
```
2026-05-30 21:33:46 [INFO] research.manager: Manager: dispatching topic '...'
2026-05-30 21:33:48 [INFO] research.researcher: Researcher: response received
```

## Dependencies

Both projects pin:
- `google-genai>=1.30.0`
- `python-dotenv>=1.0.1`

## Notes

- Model: `gemini-2.5-flash` (swap in any agent file if needed).
- Prompts live in `shared/prompts.py`; edit there to tune behavior across projects.
- `Logger.get(name)` is idempotent — safe to call multiple times per module.
