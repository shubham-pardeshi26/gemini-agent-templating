# Templates

Reference agent templates on top of `google-genai`. Each file is self-contained, runnable, and showcases a different use case + parameter set. Copy into `research_agents/` or `incident_agents/` (or any new project) and adapt.

## Index

| # | File | Use case | Key parameters |
|---|------|----------|----------------|
| 01 | `01_basic_text.py` | One-shot text gen | `model`, `contents` |
| 02 | `02_system_instruction.py` | Persona + sampling control | `system_instruction`, `temperature`, `top_p`, `top_k`, `max_output_tokens` |
| 03 | `03_json_structured.py` | Schema-bound JSON extraction | `response_mime_type`, `response_schema`, `temperature=0`, `seed` |
| 04 | `04_streaming.py` | Token streaming | `generate_content_stream` |
| 05 | `05_chat_session.py` | Multi-turn chat | `chats.create`, `send_message`, history |
| 06 | `06_function_calling.py` | Local tool invocation | `tools=[callable, ...]`, automatic function calling |
| 07 | `07_grounded_search.py` | Web-grounded answers w/ citations | `tools=[GoogleSearch]`, `grounding_metadata` |
| 08 | `08_thinking_mode.py` | Extended reasoning | `thinking_config.thinking_budget`, `include_thoughts` |
| 09 | `09_multimodal_vision.py` | Image + text reasoning | `Part.from_bytes`, multimodal `contents` |
| 10 | `10_safety_tuned.py` | Custom safety thresholds | `safety_settings` (category + threshold) |

## Run

From repo root, with either project venv active (deps are the same):

```bash
source research_agents/venv-research/bin/activate
python templates/01_basic_text.py
python templates/03_json_structured.py
# ...
```

Template 09 needs an image file (`sample.png`) in the working directory.
Template 03 needs `pydantic` (already pulled in transitively by `google-genai`).

## How to use as a starting point

1. Pick the template closest to your use case.
2. Copy it into your project's `agents/` folder.
3. Rename the class, swap the prompt(s) into `shared/prompts.py`.
4. Wire it into your manager.

All templates import the shared `client` and `Logger` — no new infra needed per agent.
