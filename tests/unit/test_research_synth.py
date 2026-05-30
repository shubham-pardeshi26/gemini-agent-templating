import json

from research_team.synth.generate import generate_all, load_corpus


def test_generates_corpus(tmp_path):
    path = generate_all(tmp_path)
    assert path.exists()
    docs = json.loads(path.read_text())
    assert isinstance(docs, list)
    assert len(docs) >= 5
    for doc in docs:
        assert "title" in doc and "uri" in doc and "snippet" in doc


def test_load_corpus_creates_if_missing(monkeypatch, tmp_path):
    monkeypatch.setattr("research_team.synth.generate.default_data_dir", lambda: tmp_path)
    docs = load_corpus()
    assert (tmp_path / "corpus.json").exists()
    assert len(docs) >= 5
