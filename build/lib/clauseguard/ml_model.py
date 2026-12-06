"""
ClauseGuard ML Model — TF-IDF + GBM trained on CUAD v1 (real Kaggle data).
Lazy-loads ONNX model from HuggingFace Hub on first call.
"""
from __future__ import annotations
import json
import os
import pathlib
from typing import Optional

HF_REPO = "teyfikoz/clauseguard-contract-model"
CACHE_DIR = pathlib.Path.home() / ".cache" / "clauseguard"
ONNX_FILE = CACHE_DIR / "clause_classifier.onnx"
META_FILE = CACHE_DIR / "metadata.json"

_session = None
_meta: Optional[dict] = None


def _ensure_model() -> tuple:
    global _session, _meta
    if _session is not None:
        return _session, _meta

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    if not ONNX_FILE.exists():
        try:
            from huggingface_hub import hf_hub_download
            hf_hub_download(repo_id=HF_REPO, filename="clause_classifier.onnx",
                            local_dir=str(CACHE_DIR))
            hf_hub_download(repo_id=HF_REPO, filename="metadata.json",
                            local_dir=str(CACHE_DIR))
        except Exception:
            return None, None

    try:
        import onnxruntime as ort
        _session = ort.InferenceSession(str(ONNX_FILE),
                                        providers=["CPUExecutionProvider"])
        _meta = json.loads(META_FILE.read_text()) if META_FILE.exists() else {}
    except Exception:
        _session = None
    return _session, _meta


def predict(text: str) -> dict:
    """Predict clause type and risk level from text."""
    session, meta = _ensure_model()
    if session is None:
        return {}

    classes = meta.get("classes", [])
    risk_classes = meta.get("risk_classes", [])

    try:
        import numpy as np
        # Input: [text] as object array
        inp = np.array([text])
        outputs = session.run(None, {"text_input": inp})
        # outputs[0] = type label index, outputs[1] = type proba, outputs[2] = risk label
        type_idx = int(outputs[0][0])
        type_prob = float(outputs[1][0][type_idx]) if len(outputs) > 1 else 0.7
        risk_idx = int(outputs[2][0]) if len(outputs) > 2 else 0
        risk_prob = float(outputs[3][0][risk_idx]) if len(outputs) > 3 else 0.5

        clause_type = classes[type_idx] if type_idx < len(classes) else "unknown"
        risk_level = risk_classes[risk_idx] if risk_idx < len(risk_classes) else "low"
        risk_score = round(risk_prob if risk_idx > 0 else risk_prob * 0.3, 3)

        return {
            "clause_type": clause_type,
            "risk_level": risk_level,
            "risk_score": risk_score,
            "confidence": round(type_prob, 3),
            "source": "onnx",
        }
    except Exception:
        return {}
