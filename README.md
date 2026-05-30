# GDC Agents v2

Three multi-agent pipelines on Google Gemini (`gemini-2.5-flash`), unified behind a single FastAPI server.

| Project | Pipeline | Output |
|---|---|---|
| `incident_commander/` | Commander → Metrics + Logs + Deps Investigators → RCA → Remediation → Postmortem | RCA + remediation plan + postmortem markdown |
| `research_team/` | Planner → Web + Academic Search (grounded) → Fact Checker → Summarizer → Report Writer → Presentation | Markdown report + 10-slide deck |
| `startup_cofounder/` | Strategist → Market + Competitor → Business Model → Financial → Risk → Pitch Deck | Market analysis + financials + pitch deck markdown |

All "external services" (Prometheus / ELK / Kubernetes / Google Slides / arXiv) are replaced by **synthetic local data**. Each project ships a `synth/generate.py` that creates the required `sample_data/` files deterministically.

## Layout

```
.
├── shared/                 # config, gemini client, logger, structured-output helper, common schemas
├── incident_commander/     # Project 1 — 7 agents + synth + CLI
├── research_team/          # Project 2 — 7 agents + offline corpus + CLI
├── startup_cofounder/      # Project 3 — 7 agents + market priors + CLI
├── server/                 # one FastAPI app, three routers
├── tests/                  # pytest unit + api tests
├── requirements.txt        # runtime
├── requirements-dev.txt    # + pytest, httpx
└── .env                    # GEMINI_API_KEY=...
```

## Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements-dev.txt

cat > .env <<EOF
GEMINI_API_KEY=your-key-here
EOF
```

## Run — CLI

Generate synthetic data for projects 1 + 3 (research is online by default; pass `--offline` to use the synth corpus):

```bash
python -m incident_commander.synth.generate
python -m startup_cofounder.synth.generate
python -m research_team.synth.generate    # only needed for offline mode
```

Run each pipeline:

```bash
python -m incident_commander.main "Payment Service Latency Increased by 400%"
python -m research_team.main "Future of Agentic AI" --offline
python -m startup_cofounder.main "AI Tutor Platform for College Students"
```

## Run — Server

```bash
uvicorn server.main:app --reload --port 8000
```

OpenAPI docs at <http://localhost:8000/docs>.

```bash
curl -s http://localhost:8000/health
curl -s -X POST http://localhost:8000/incident/run \
  -H 'content-type: application/json' \
  -d '{"alert":"Payment Service Latency Increased by 400%"}'
curl -s -X POST http://localhost:8000/research/run \
  -H 'content-type: application/json' \
  -d '{"topic":"Future of Agentic AI","offline":true}'
curl -s -X POST http://localhost:8000/startup/run \
  -H 'content-type: application/json' \
  -d '{"idea":"AI Tutor Platform for College Students"}'
```

## Tests

```bash
pytest tests/unit -q       # mocked, fast, no API calls
pytest tests/api  -q       # FastAPI surface, pipelines stubbed
pytest                     # everything
```

## Configuration

- `GEMINI_API_KEY` — required.
- `GOOGLE_SEARCH_OFFLINE=1` — forces `research_team` to use the offline corpus instead of Google Search grounding.

## Notes

- Model is `gemini-2.5-flash` everywhere. Swap in any agent if needed.
- Structured outputs go through `shared.structured.generate_structured(...)` which validates against Pydantic schemas.
- Free-form outputs (postmortem, report, deck, pitch) go through `shared.structured.generate_text(...)`.
- Root cause analyst uses `thinking_config` with a 4096-token budget.
- Pipelines are stateless — results returned in the HTTP response.
