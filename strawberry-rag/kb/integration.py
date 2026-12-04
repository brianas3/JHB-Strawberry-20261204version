"""Integration module (workflow Phase C): photo → vision → advice → regional risk.

The vision model and the risk module belong to other team members and are
reached over HTTP (see docs/INTEGRATION.md for the contracts):

    POST {vision_url}   multipart "photo"          → {"label", "confidence", "image_ok", ...}
    GET  {risk_url}?county=&pest_group=&date=      → {"level": "low|medium|high", "reason", ...}

Until their URLs are configured, the flow still works: a diagnosis label can be
passed in directly, and risk is reported as "not connected" — never invented.
The final message is assembled by code; the only LLM call is the cached advice.
"""
from __future__ import annotations

import json
import math
import os
import threading
import uuid
from datetime import date

import requests

from .advisor import Advisor, now_iso
from .config import Config

COUNTY_MAX = 60


class InvalidInput(ValueError):
    """A request field the caller must fix: HTTP 422 in the API, a tool error over MCP."""


def check_inputs(county: str | None, label: str | None, confidence: float | None) -> None:
    """Validate the caller's fields before anything runs or is logged."""
    if county is not None and len(county) > COUNTY_MAX:
        raise InvalidInput(f"county must be at most {COUNTY_MAX} characters")
    if label is not None:
        if confidence is None:
            raise InvalidInput("confidence (0-1) is required when a label is given")
        if isinstance(confidence, bool) or not isinstance(confidence, (int, float)) \
                or not math.isfinite(confidence) or not 0 <= confidence <= 1:
            raise InvalidInput("confidence must be a number between 0 and 1")


class PartnerClients:
    def __init__(self, cfg: Config):
        c = cfg.data.get("integration") or {}
        self.vision_url = os.environ.get("KB_VISION_URL") or c.get("vision_url")
        self.risk_url = os.environ.get("KB_RISK_URL") or c.get("risk_url")
        self.timeout = float(c.get("timeout_seconds", 20))

    def classify(self, image: bytes, filename: str) -> dict:
        r = requests.post(self.vision_url, files={"photo": (filename or "photo.jpg", image)}, timeout=self.timeout)
        r.raise_for_status()
        out = r.json()
        if "label" not in out or "confidence" not in out:
            raise ValueError("vision response lacks label/confidence")
        c = out["confidence"]
        if isinstance(c, bool) or not isinstance(c, (int, float)) or not math.isfinite(c):
            raise ValueError("vision confidence is not a finite number")
        return out

    def risk(self, county: str, pest_group: str, day: str) -> dict:
        if not self.risk_url:
            return {"status": "not_connected", "message": "Regional risk is not connected yet."}
        try:
            r = requests.get(self.risk_url, params={"county": county, "pest_group": pest_group, "date": day},
                             timeout=self.timeout)
            r.raise_for_status()
            return {"status": "ok", **r.json()}
        except (requests.RequestException, ValueError) as e:
            return {"status": "unavailable", "message": "Regional risk is unavailable right now.",
                    "error": type(e).__name__}


class Integrator:
    def __init__(self, cfg: Config, advisor: Advisor, clients: PartnerClients | None = None):
        self.advisor = advisor
        self.clients = clients or PartnerClients(cfg)
        self.log_path = cfg.root / (cfg.data.get("integration") or {}).get("diagnosis_log",
                                                                           "data/logs/diagnoses.jsonl")
        self._lock = threading.Lock()

    def analyze(self, county: str | None = None, image: bytes | None = None, filename: str | None = None,
                label: str | None = None, confidence: float | None = None, via: str | None = None) -> dict:
        """``via`` (api | cli | eval | mcp) tags the diagnosis log line; eval traffic is left out of
        /usage and /diagnoses. Raises InvalidInput for a bad county / label / confidence."""
        check_inputs(county, label, confidence)
        via = via or getattr(self.advisor, "via", None)
        request_id = uuid.uuid4().hex[:12]
        base = {"request_id": request_id, "received_at": now_iso(), "county": county}

        # 1. Diagnosis: from the vision service, or passed in directly (testing / manual entry).
        if image is not None and self.clients.vision_url:
            try:
                diag = self.clients.classify(image, filename or "photo.jpg") | {"source": "vision_service"}
            except (requests.RequestException, ValueError) as e:
                return self._done(base | {
                    "status": "vision_unavailable",
                    "message": "We could not analyse the photo right now. Please try again later, "
                               "or show the plant to an expert.",
                    "error": type(e).__name__,
                    **self.advisor._handoff(True, "Photo analysis is unavailable.")}, via)
        elif label is not None:
            diag = {"label": label, "confidence": confidence, "source": "provided"}
        elif self.clients.vision_url:
            return self._done(base | {
                "status": "photo_required",
                "message": "Please attach a photo of the affected leaf, fruit or shoot.",
                **self.advisor._handoff(False, "")}, via)
        else:
            return self._done(base | {
                "status": "vision_not_connected",
                "message": "Photo diagnosis is not connected yet. Choose the pest by name instead, "
                           "or ask an expert to look at the plant.",
                **self.advisor._handoff(True, "Photo diagnosis is not available yet.")}, via)

        # 2. Photo gate from the vision team ("photo clear + in scope?").
        if diag.get("image_ok") is False:
            return self._done(base | {
                "status": "retake_photo", "diagnosis": diag,
                "message": diag.get("reason") or "The photo is blurry or does not show a strawberry leaf, "
                                                 "fruit or shoot. Please take a new, clear photo.",
                **self.advisor._handoff(False, "")}, via)
        # The vision model's familiarity gate: the photo is unlike every training photo, so even a confident
        # label is not trusted (off-topic photos got confident pest labels without it).
        if diag.get("unfamiliar"):
            return self._done(base | {
                "status": "low_confidence", "diagnosis": diag,
                "message": "This photo does not look like the photos our model learned from, so it may not show "
                           "a supported strawberry pest. Please take a close-up of the insect or damage, "
                           "or ask an expert.",
                **self.advisor._handoff(True, "The photo is unlike the model's training photos.")}, via)

        # 3. Advice (this project). Handles unknown / healthy / low-confidence labels itself.
        advice = self.advisor.advise(diag["label"], float(diag["confidence"]), via=via)
        out = base | {"status": advice["status"], "diagnosis": advice.get("diagnosis", diag) | {
            "source": diag["source"]}, "advice": advice, "talk_to_expert": advice["talk_to_expert"]}

        # 4. Regional risk for the diagnosed pest (other team's module).
        group = (advice.get("diagnosis") or {}).get("pest_group")
        risk = None
        if group and county and advice["status"] in ("answered", "sources_only"):
            risk = self.clients.risk(county, group, date.today().isoformat())
        out["risk"] = risk
        out["message"] = self._message(advice, risk, county)
        return self._done(out, via)

    @staticmethod
    def _message(advice: dict, risk: dict | None, county: str | None) -> str:
        parts = [advice.get("message") or ""]
        if risk and risk.get("status") == "ok" and risk.get("level"):
            name = (advice.get("diagnosis") or {}).get("display_name", "this pest")
            mock = " [test data]" if risk.get("mock") else ""
            reason = f" — {risk['reason']}" if risk.get("reason") else ""
            parts.append(f"Today's {name} risk in {county}: {str(risk['level']).upper()}{reason}{mock}.")
        elif risk:
            parts.append(risk.get("message", ""))
        return " ".join(p for p in parts if p)

    def _done(self, out: dict, via: str | None) -> dict:
        diag = out.get("diagnosis") or {}
        risk = out.get("risk") or {}
        line = {"request_id": out["request_id"], "at": out["received_at"], "via": via, "county": out.get("county"),
                "status": out["status"], "label": diag.get("label"), "pest_group": diag.get("pest_group"),
                "confidence": diag.get("confidence"), "diagnosis_source": diag.get("source"),
                "risk_level": risk.get("level"), "risk_status": risk.get("status"),
                "expert_recommended": (out.get("talk_to_expert") or {}).get("recommended")}
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        with self._lock, open(self.log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(line, ensure_ascii=False) + "\n")
        return out

    def history(self, limit: int = 50, county: str | None = None, include_eval: bool = False) -> list[dict]:
        """Recent diagnoses (newest first) for the grower dashboard; test runs (via=eval) only on request."""
        if not self.log_path.exists():
            return []
        rows = [json.loads(x) for x in self.log_path.read_text(encoding="utf-8").splitlines() if x.strip()]
        if not include_eval:
            rows = [r for r in rows if r.get("via") != "eval"]
        if county:
            rows = [r for r in rows if (r.get("county") or "").lower() == county.lower()]
        return rows[::-1][:limit]
