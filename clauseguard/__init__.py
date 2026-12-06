"""ClauseGuard — Contract clause type detection & risk auditing."""
from .version import __version__
from .schemas import ClauseResult, CLAUSE_TYPES, RISK_LEVELS
from .analyzer import rule_analyze

_HIGH_RISK_OVERRIDE_PATTERNS = [
    "irrevoc",       # irrevocable, irrevocably
    "in perpetuity",
    "forever",
    "unlimited liability",
    "waive all rights",
    "sole discretion",
    "terminate immediately",
    "without notice",
    "work made for hire",
    "all intellectual property",
]


def _apply_risk_override(text: str, result: dict) -> dict:
    """Force risk_level=high if text contains high-risk patterns regardless of model output."""
    text_lower = text.lower()
    if any(p in text_lower for p in _HIGH_RISK_OVERRIDE_PATTERNS):
        if result.get("risk_level") in ("low", "medium"):
            result = dict(result)
            result["risk_level"] = "high"
            result["risk_score"] = max(result.get("risk_score", 0.0), 0.75)
            if not result.get("issues"):
                result["issues"] = ["High-risk clause pattern detected."]
    return result


class ClauseGuard:
    """Main interface for contract clause analysis."""

    def analyze(self, text: str) -> dict:
        """Analyze a contract clause. Returns type, risk_level, risk_score, issues, recommendations."""
        # Try ML model first
        try:
            from .ml_model import predict
            result = predict(text)
            if result:
                return _apply_risk_override(text, result)
        except Exception:
            pass
        # Fallback: rule-based
        return _apply_risk_override(text, rule_analyze(text).to_dict())

    def analyze_batch(self, clauses: list[str]) -> list[dict]:
        return [self.analyze(c) for c in clauses]

    def risk_summary(self, clauses: list[str]) -> dict:
        results = self.analyze_batch(clauses)
        high = sum(1 for r in results if r.get("risk_level") == "high")
        med = sum(1 for r in results if r.get("risk_level") == "medium")
        return {
            "total_clauses": len(results),
            "high_risk": high,
            "medium_risk": med,
            "low_risk": len(results) - high - med,
            "overall_risk": "high" if high > 0 else ("medium" if med > 0 else "low"),
        }


class ClauseAnalyzer(ClauseGuard):
    pass


class RiskAuditor:
    def __init__(self):
        self._cg = ClauseGuard()

    def audit(self, full_contract: str) -> dict:
        paragraphs = [p.strip() for p in full_contract.split("\n\n") if len(p.strip()) > 30]
        return self._cg.risk_summary(paragraphs)


__all__ = ["ClauseGuard", "ClauseAnalyzer", "RiskAuditor", "ClauseResult",
           "CLAUSE_TYPES", "RISK_LEVELS", "__version__"]
