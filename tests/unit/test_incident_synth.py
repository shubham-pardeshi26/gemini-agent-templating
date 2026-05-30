import json

from incident_commander.synth.generate import (
    ANOMALY_MINUTE,
    ANOMALY_SERVICE,
    DEPLOY_VERSION,
    generate_all,
)


def test_synth_writes_four_files(tmp_path):
    paths = generate_all(tmp_path)
    assert set(paths) == {"metrics", "logs", "deploys", "deps"}
    for p in paths.values():
        assert p.exists() and p.stat().st_size > 0


def test_metrics_anomaly_present(tmp_path):
    generate_all(tmp_path)
    rows = json.loads((tmp_path / "metrics.json").read_text())
    payment_latencies = [
        r["value"] for r in rows
        if r["service"] == ANOMALY_SERVICE and r["metric"] == "latency_ms"
    ]
    assert len(payment_latencies) > ANOMALY_MINUTE
    pre = payment_latencies[:ANOMALY_MINUTE]
    post = payment_latencies[ANOMALY_MINUTE:]
    assert max(post) > max(pre) * 2


def test_logs_contain_database_timeout(tmp_path):
    generate_all(tmp_path)
    text = (tmp_path / "logs.txt").read_text()
    assert "DatabaseTimeoutException" in text
    assert ANOMALY_SERVICE in text


def test_deploys_have_payment_api_release(tmp_path):
    generate_all(tmp_path)
    deploys = json.loads((tmp_path / "deploys.json").read_text())
    matched = [d for d in deploys if d["service"] == ANOMALY_SERVICE and d["version"] == DEPLOY_VERSION]
    assert matched, "expected a payment-api v1.3.2 deploy event"


def test_deps_postgres_degraded(tmp_path):
    generate_all(tmp_path)
    deps = json.loads((tmp_path / "deps.json").read_text())
    pg = next(d for d in deps if d["name"] == "postgres-primary")
    assert pg["status"] == "degraded"
    assert pg["latency_ms"] > 100


def test_synth_is_deterministic(tmp_path):
    out_a = tmp_path / "a"
    out_b = tmp_path / "b"
    generate_all(out_a, seed=7)
    generate_all(out_b, seed=7)
    assert (out_a / "metrics.json").read_text() == (out_b / "metrics.json").read_text()
    assert (out_a / "logs.txt").read_text() == (out_b / "logs.txt").read_text()
