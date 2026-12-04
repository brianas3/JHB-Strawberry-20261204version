import json
from datetime import datetime, timezone

from kb.config import load_config
from kb.usage import summarize


def test_usage_excludes_eval_runs_and_counts_providers(tmp_path):
    cfg = load_config()
    cfg.data["advisor"]["log_file"] = str(tmp_path / "requests.jsonl")
    cfg.data["integration"] = {"diagnosis_log": str(tmp_path / "diagnoses.jsonl")}
    now = datetime.now(timezone.utc).isoformat()
    rows = [{"at": now, "via": "api", "type": "question", "status": "answered", "llm": {"provider": "openrouter"}},
            {"at": now, "via": "api", "type": "diagnosis", "status": "answered", "cached": True,
             "llm": {"provider": "local-ollama"}},
            {"at": now, "via": "eval", "type": "question", "status": "answered", "llm": {"provider": "groq"}}]
    (tmp_path / "requests.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    (tmp_path / "diagnoses.jsonl").write_text(json.dumps({"at": now, "county": "Ventura", "pest_group": "thrips",
                                                          "expert_recommended": True}) + "\n")
    out = summarize(cfg, days=1, providers=[{"name": "openrouter", "quota": {"free_requests_remaining": 3,
                                                                              "_checked": 1}}])
    day = next(iter(out["per_day"].values()))
    assert out["requests_by_source"] == {"api": 2, "eval": 1}
    assert day["requests"] == 2 and day["saved_answers"] == 1 and day["providers"] == {"openrouter": 1}
    assert out["diagnoses"]["by_county"] == {"Ventura": 1} and out["diagnoses"]["expert_recommended"] == 1
    assert out["providers_now"][0]["quota"] == {"free_requests_remaining": 3}
