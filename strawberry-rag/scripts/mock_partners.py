"""MOCK vision + risk services for integration testing ONLY (not real predictions).

    .venv/bin/uvicorn --app-dir scripts mock_partners:app --port 8020

/vision guesses the label from the uploaded file name (e.g. "spider_mite_01.jpg" →
strawberry_spider_mite); "blurry" in the name → image_ok=false. /risk always
answers "medium". Every response carries "mock": true so it can never be
mistaken for a real forecast. Replace with the real services from the vision
and weather teams by setting integration.vision_url / risk_url.
"""
from fastapi import FastAPI, File, UploadFile

app = FastAPI(title="MOCK partner services")
HINTS = {"spider": "strawberry_spider_mite", "lygus": "strawberry_lygus_damage", "aphid": "strawberry_aphids",
         "thrips": "strawberry_thrips", "slug": "strawberry_slug_snail_damage", "healthy": "strawberry_healthy",
         "mildew": "strawberry_powdery_mildew"}


@app.post("/vision")
async def vision(photo: UploadFile = File(...)):
    name = (photo.filename or "").lower()
    await photo.read()
    if "blurry" in name:
        return {"label": None, "confidence": 0.0, "image_ok": False,
                "reason": "The photo is too blurry. Please take a new, clear photo.", "mock": True}
    label = next((v for k, v in HINTS.items() if k in name), "strawberry_healthy")
    conf = 0.45 if "unsure" in name else 0.91
    return {"label": label, "confidence": conf, "image_ok": True, "plant_part": "leaf",
            "model_version": "mock-0", "mock": True}


@app.get("/risk")
def risk(county: str, pest_group: str, date: str):
    return {"county": county, "pest_group": pest_group, "date": date, "level": "medium",
            "reason": "MOCK value for integration testing, not a forecast",
            "rule_source": "mock", "data_source": "mock", "mock": True}
