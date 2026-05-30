import json

from startup_cofounder.synth.generate import generate_all, load_priors


def test_generates_priors(tmp_path):
    path = generate_all(tmp_path)
    data = json.loads(path.read_text())
    assert "ai_education" in data
    assert "tam_usd" in data["ai_education"]


def test_load_priors_creates_if_missing(monkeypatch, tmp_path):
    monkeypatch.setattr("startup_cofounder.synth.generate.default_data_dir", lambda: tmp_path)
    priors = load_priors()
    assert (tmp_path / "market_seed.json").exists()
    assert priors
