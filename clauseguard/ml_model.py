"""
ClauseGuard ML Model — TF-IDF + GBM trained on CUAD v1 (real Kaggle data).
Lazy-loads ONNX model from HuggingFace Hub on first call.
"""
from __future__ import annotations
import json
import os
import pathlib
from typing import Optional

from .analyzer import _RECOMMENDATIONS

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
        # rank-2 input: shape [1, 1] — ONNX pipeline expects 2D
        inp = np.array([[text]])
        outputs = session.run(None, {"text_input": inp})
        # outputs[0] = type label index or label array
        # outputs[1] = type probas (ZipMap or ndarray)
        # outputs[2] = risk label (optional, may not exist)
        type_raw = outputs[0][0]
        type_idx = int(type_raw) if isinstance(type_raw, (int, float, np.integer)) else 0
        type_prob = 0.7
        if len(outputs) > 1:
            proba_out = outputs[1]
            if hasattr(proba_out[0], 'get'):
                # ZipMap dict
                proba_dict = proba_out[0]
                type_prob = float(proba_dict.get(type_idx, proba_dict.get(str(type_idx), 0.7)))
            elif hasattr(proba_out[0], '__len__'):
                arr = proba_out[0]
                type_prob = float(arr[type_idx]) if type_idx < len(arr) else 0.7

        risk_idx = 0
        risk_prob = 0.5
        if len(outputs) > 2:
            risk_raw = outputs[2][0]
            risk_idx = int(risk_raw) if isinstance(risk_raw, (int, float, np.integer)) else 0
        if len(outputs) > 3:
            risk_proba = outputs[3]
            if hasattr(risk_proba[0], 'get'):
                risk_prob = float(risk_proba[0].get(risk_idx, risk_proba[0].get(str(risk_idx), 0.5)))
            elif hasattr(risk_proba[0], '__len__'):
                arr = risk_proba[0]
                risk_prob = float(arr[risk_idx]) if risk_idx < len(arr) else 0.5

        clause_type = classes[type_idx] if classes and type_idx < len(classes) else "unknown"
        risk_level = risk_classes[risk_idx] if risk_classes and risk_idx < len(risk_classes) else "low"
        risk_score = round(risk_prob if risk_idx > 0 else risk_prob * 0.3, 3)

        return {
            "clause_type": clause_type,
            "risk_level": risk_level,
            "risk_score": risk_score,
            "confidence": round(type_prob, 3),
            "issues": [],
            "recommendations": list(_RECOMMENDATIONS.get(clause_type, [])),
            "source": "onnx",
        }
    except Exception:
        return {}
