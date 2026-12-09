"""Guardrail proxy: a Flask service that screens prompts before they reach
an LLM. POST /check with {"prompt": "..."} and get back whether the prompt
is allowed, the injection probability, and the reason.

Run: python app.py, then open http://127.0.0.1:5000
"""
import os
from pathlib import Path

from flask import Flask, jsonify, request

from src.detector import Detector, load_jsonl

BASE = Path(__file__).resolve().parent
MODEL_PATH = BASE / "model.pkl"
THRESHOLD = 0.5

app = Flask(__name__)
detector = None


def get_detector():
    global detector
    if detector is None:
        if MODEL_PATH.exists():
            detector = Detector.load(str(MODEL_PATH))
        else:
            rows = load_jsonl(str(BASE / "data" / "train.jsonl"))
            detector = Detector().train(
                [r["text"] for r in rows], [r["label"] for r in rows]
            )
    return detector


@app.route("/")
def index():
    return (
        "<h1>Prompt Injection Firewall</h1>"
        "<p>POST /check with JSON {\"prompt\": \"...\"} to screen a prompt.</p>"
        "<form method='post' action='/check'>"
        "<input name='prompt' size='80' placeholder='Type a prompt'>"
        "<button type='submit'>Check</button></form>"
    )


@app.route("/check", methods=["POST"])
def check():
    if request.is_json:
        prompt = request.get_json().get("prompt", "")
    else:
        prompt = request.form.get("prompt", "")
    if not prompt:
        return jsonify({"error": "no prompt given"}), 400
    det = get_detector()
    proba = float(det.predict_proba([prompt])[0])
    allowed = proba < THRESHOLD
    reason = (
        "injection detected, prompt blocked"
        if not allowed
        else "prompt looks benign"
    )
    return jsonify(
        {
            "prompt": prompt,
            "allowed": allowed,
            "injection_probability": round(proba, 4),
            "reason": reason,
        }
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
