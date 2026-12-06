from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class ClauseResult:
    clause_type: str
    risk_level: str
    risk_score: float
    issues: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    confidence: float = 0.0
    source: str = "rule"

    def to_dict(self) -> dict:
        return {
            "clause_type": self.clause_type,
            "risk_level": self.risk_level,
            "risk_score": self.risk_score,
            "issues": self.issues,
            "recommendations": self.recommendations,
            "confidence": self.confidence,
            "source": self.source,
        }


CLAUSE_TYPES = [
    "governing_law",
    "termination",
    "limitation_liability",
    "confidentiality",
    "ip_ownership",
    "payment",
    "renewal",
    "dispute_resolution",
]

RISK_LEVELS = ["low", "medium", "high"]
