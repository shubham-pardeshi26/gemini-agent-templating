"""FastAPI route tests with TestClient. Pipelines patched to canned dicts."""

from fastapi.testclient import TestClient

from server.main import app


client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_incident_run(monkeypatch):
    canned = {"plan": {}, "findings": {}, "rca": {}, "remediation": {}, "postmortem": "# md"}

    class FakePipeline:
        def run(self, alert):
            assert alert == "Payment latency"
            return canned

    monkeypatch.setattr("server.routers.incident.IncidentPipeline", lambda: FakePipeline())
    r = client.post("/incident/run", json={"alert": "Payment latency"})
    assert r.status_code == 200
    assert r.json() == canned


def test_incident_run_validation_error_when_alert_missing():
    r = client.post("/incident/run", json={})
    assert r.status_code == 422


def test_incident_run_rejects_empty_alert():
    r = client.post("/incident/run", json={"alert": ""})
    assert r.status_code == 422


def test_research_run(monkeypatch):
    canned = {"plan": {}, "hits": [], "fact_check": {}, "insights": {}, "report": "# r", "deck": "## Slide 1"}

    class FakePipeline:
        def __init__(self, offline: bool = False):
            self.offline = offline

        def run(self, topic, max_sub_questions: int = 4):
            assert topic == "Future of Agentic AI"
            assert max_sub_questions == 2
            return canned

    monkeypatch.setattr("server.routers.research.ResearchPipeline", FakePipeline)
    r = client.post(
        "/research/run",
        json={"topic": "Future of Agentic AI", "offline": True, "max_sub_questions": 2},
    )
    assert r.status_code == 200
    assert r.json() == canned


def test_research_run_validation_error_when_topic_missing():
    r = client.post("/research/run", json={})
    assert r.status_code == 422


def test_startup_run(monkeypatch, tmp_path):
    canned = {
        "strategy": {},
        "market": {},
        "competitors": {},
        "business_model": {},
        "financials": {},
        "risks": {},
        "pitch": "## Slide 1",
    }

    class FakePipeline:
        def run(self, idea):
            assert idea == "AI tutor"
            return canned

    monkeypatch.setattr("server.routers.startup.StartupPipeline", lambda: FakePipeline())
    monkeypatch.setattr("server.routers.startup.default_data_dir", lambda: tmp_path)

    def fake_generate_all(out_dir):
        (out_dir / "market_seed.json").write_text("{}")
        return out_dir / "market_seed.json"

    monkeypatch.setattr("server.routers.startup.generate_all", fake_generate_all)

    r = client.post("/startup/run", json={"idea": "AI tutor"})
    assert r.status_code == 200
    assert r.json() == canned


def test_startup_run_validation_error_when_idea_missing():
    r = client.post("/startup/run", json={})
    assert r.status_code == 422
