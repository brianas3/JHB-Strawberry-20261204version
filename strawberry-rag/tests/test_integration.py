import requests

from kb.config import load_config
from kb.integration import Integrator


class StubAdvisor:
    def _handoff(self, recommended, reason):
        return {"talk_to_expert": {"recommended": recommended, "reason": reason, "contact": "an expert"}}

    def advise(self, label, confidence, risk=None, via=None):
        if label == "strawberry_healthy":
            return {"status": "healthy", "message": "No pest detected.", **self._handoff(False, "")}
        if confidence < 0.6:
            return {"status": "low_confidence", "message": "Not sure.", **self._handoff(True, "low")}
        return {"status": "answered", "message": "Monitor mites.",
                "diagnosis": {"label": label, "confidence": confidence, "pest_group": "spider_mites",
                              "display_name": "Spider mites"}, **self._handoff(False, "")}


class StubClients:
    def __init__(self, vision=None, risk=None, vision_url="http://vision"):
        self.vision_url, self._vision, self._risk, self.risk_calls = vision_url, vision, risk, []

    def classify(self, image, filename):
        if isinstance(self._vision, Exception):
            raise self._vision
        return self._vision

    def risk(self, county, pest_group, day):
        self.risk_calls.append((county, pest_group))
        return self._risk or {"status": "not_connected", "message": "Regional risk is not connected yet."}


def integrator(tmp_path, clients):
    cfg = load_config()
    cfg.data["integration"] = {"diagnosis_log": str(tmp_path / "diag.jsonl")}
    return Integrator(cfg, StubAdvisor(), clients)


def test_photo_flow_joins_diagnosis_advice_and_risk(tmp_path):
    clients = StubClients(vision={"label": "strawberry_spider_mite", "confidence": 0.9, "image_ok": True},
                          risk={"status": "ok", "level": "high", "reason": "hot and dusty"})
    out = integrator(tmp_path, clients).analyze(county="Ventura", image=b"x", filename="a.jpg")
    assert out["status"] == "answered" and out["diagnosis"]["source"] == "vision_service"
    assert clients.risk_calls == [("Ventura", "spider_mites")]
    assert out["message"] == "Monitor mites. Today's Spider mites risk in Ventura: HIGH — hot and dusty."


def test_gates_short_circuit_before_advice_and_risk(tmp_path):
    blurry = StubClients(vision={"label": None, "confidence": 0, "image_ok": False, "reason": "Too blurry."})
    assert integrator(tmp_path, blurry).analyze(county="X", image=b"x")["status"] == "retake_photo"
    unsure = StubClients(vision={"label": "strawberry_spider_mite", "confidence": 0.3, "image_ok": True})
    out = integrator(tmp_path, unsure).analyze(county="X", image=b"x")
    assert out["status"] == "low_confidence" and out["talk_to_expert"]["recommended"] and not unsure.risk_calls
    # confident but unlike every training photo (vision familiarity gate) → expert, no advice, no risk
    odd = StubClients(vision={"label": "strawberry_leafrollers", "confidence": 0.97, "image_ok": True,
                              "abstain": True, "unfamiliar": True, "familiarity": 0.41})
    out = integrator(tmp_path, odd).analyze(county="X", image=b"x")
    assert out["status"] == "low_confidence" and out["talk_to_expert"]["recommended"]
    assert "advice" not in out and not odd.risk_calls


def test_partner_outages_degrade_gracefully(tmp_path):
    down = StubClients(vision=requests.ConnectionError())
    out = integrator(tmp_path, down).analyze(county="X", image=b"x")
    assert out["status"] == "vision_unavailable" and out["talk_to_expert"]["recommended"]
    no_vision = StubClients(vision_url=None)
    assert integrator(tmp_path, no_vision).analyze(county="X", image=b"x")["status"] == "vision_not_connected"
    manual = integrator(tmp_path, StubClients()).analyze(county="X", label="strawberry_spider_mite", confidence=0.8)
    assert manual["status"] == "answered" and manual["message"].endswith("Regional risk is not connected yet.")


def test_history_is_logged_newest_first(tmp_path):
    integ = integrator(tmp_path, StubClients())
    integ.analyze(county="Ventura", label="strawberry_spider_mite", confidence=0.9)
    integ.analyze(county="Fresno", label="strawberry_healthy", confidence=0.9)
    assert [h["county"] for h in integ.history()] == ["Fresno", "Ventura"]
    assert [h["status"] for h in integ.history(county="ventura")] == ["answered"]
