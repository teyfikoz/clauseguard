"""ClauseGuard — Contract clause type detection & risk auditing."""
from .version import __version__
from .schemas import ClauseResult, CLAUSE_TYPES, RISK_LEVELS
from .analyzer import rule_analyze


class ClauseGuard:
    """Main interface for contract clause analysis."""

    def analyze(self, text: str) -> dict:
        """Analyze a contract clause. Returns type, risk_level, risk_score, issues, recommendations."""
        # Try ML model first
        try:
            from .ml_model import predict
            result = predict(text)
            if result:
                return result
        except Exception:
            pass
        # Fallback: rule-based
        return rule_analyze(text).to_dict()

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
