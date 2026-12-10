import io
import json
import re
from pathlib import Path

import numpy as np
import tensorflow as tf
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image

try:
    from backend.care_advice import get_care_advice
except ImportError:
    from care_advice import get_care_advice

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "plant_model_v2.keras"
LABELS_PATH = BASE_DIR / "class_names.json"
IMG_SIZE = (224, 224)
THRESHOLD = 0.70  # below this, answer "not sure"

# Loaded once at startup, not on every request.
model = tf.keras.models.load_model(MODEL_PATH)
with open(LABELS_PATH, encoding="utf-8") as f:
    class_names = json.load(f)

app = FastAPI(title="Indoor Plant Health API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)


def pretty(text: str) -> str:
    return text.replace("_", " ").strip()


def parse_label(label: str) -> tuple[str, str]:
    """Split a class label into (plant, condition) for both '___' and '_' names."""
    if "___" in label:
        plant, condition = label.split("___", 1)
    elif re.search(r"(?i)_plant_", label):
        plant, condition = re.split(r"(?i)(?<=_plant)_", label, maxsplit=1)
    elif "_" in label:
        plant, condition = label.split("_", 1)
    else:
        return pretty(label).title(), ""

    plant_name = pretty(plant).title()
    cond_text = pretty(condition)
    if cond_text:
        cond_text = cond_text[0].upper() + cond_text[1:]
    return plant_name, cond_text


@app.get("/health")
def health():
    return {"status": "ok", "classes": len(class_names)}


@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    if not (file.content_type or "").startswith("image/"):
        raise HTTPException(status_code=400, detail="Please upload an image file.")

    try:
        img = Image.open(io.BytesIO(await file.read())).convert("RGB")
    except Exception:
        raise HTTPException(status_code=400, detail="Could not read this image.")

    # The model already contains preprocessing, so pass raw 0-255 pixels.
    img = img.resize(IMG_SIZE, Image.BILINEAR)
    arr = np.expand_dims(np.array(img, dtype="float32"), axis=0)

    probs = model.predict(arr, verbose=0)[0]
    order = np.argsort(probs)[::-1][:3]
    top = int(order[0])
    confidence = float(probs[top])

    alternatives = []
    for i in order:
        alt_plant, alt_condition = parse_label(class_names[i])
        alt_label = f"{alt_plant} - {alt_condition}" if alt_condition else alt_plant
        alternatives.append({"label": alt_label, "confidence": float(probs[i])})

    if confidence < THRESHOLD:
        return {
            "supported": False,
            "confidence": confidence,
            "message": "Not sure about this one. Try a clear, close-up photo of a single leaf.",
            "alternatives": alternatives,
        }

    label = class_names[top]
    plant, condition = parse_label(label)
    return {
        "supported": True,
        "plant": plant,
        "condition": condition,
        "is_healthy": condition.lower() == "healthy",
        "confidence": confidence,
        "care": get_care_advice(label),
        "alternatives": alternatives,
    }