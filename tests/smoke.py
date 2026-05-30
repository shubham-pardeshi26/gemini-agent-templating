"""Smoke-imports every module. Useful as a quick sanity check (no API calls)."""

import importlib


MODULES = [
    "shared.config",
    "shared.gemini_client",
    "shared.logger",
    "shared.schemas",
    "shared.structured",
    "incident_commander.prompts",
    "incident_commander.schemas",
    "incident_commander.tools",
    "incident_commander.pipeline",
    "incident_commander.synth.generate",
    "incident_commander.agents.commander",
    "incident_commander.agents.metrics_investigator",
    "incident_commander.agents.log_investigator",
    "incident_commander.agents.dependency_investigator",
    "incident_commander.agents.root_cause_analyst",
    "incident_commander.agents.remediation",
    "incident_commander.agents.postmortem",
    "research_team.prompts",
    "research_team.schemas",
    "research_team.pipeline",
    "research_team.synth.generate",
    "research_team.agents.planner",
    "research_team.agents.web_search",
    "research_team.agents.academic_search",
    "research_team.agents.fact_checker",
    "research_team.agents.summarizer",
    "research_team.agents.report_writer",
    "research_team.agents.presentation",
    "startup_cofounder.prompts",
    "startup_cofounder.schemas",
    "startup_cofounder.pipeline",
    "startup_cofounder.synth.generate",
    "startup_cofounder.agents.strategist",
    "startup_cofounder.agents.market_research",
    "startup_cofounder.agents.competitor",
    "startup_cofounder.agents.business_model",
    "startup_cofounder.agents.financial",
    "startup_cofounder.agents.risk",
    "startup_cofounder.agents.pitch_deck",
    "server.main",
    "server.routers.incident",
    "server.routers.research",
    "server.routers.startup",
]


def main() -> int:
    failed: list[tuple[str, str]] = []
    for name in MODULES:
        try:
            importlib.import_module(name)
            print(f"OK  {name}")
        except Exception as e:
            print(f"FAIL {name} -> {type(e).__name__}: {e}")
            failed.append((name, str(e)))
    if failed:
        print(f"\n{len(failed)} module(s) failed to import.")
        return 1
    print(f"\nAll {len(MODULES)} modules imported.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
