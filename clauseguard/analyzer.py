"""Rule-based clause analyzer — fast, no model required."""
import re
from .schemas import ClauseResult, CLAUSE_TYPES

_PATTERNS = {
    "governing_law": [
        r"govern(ed|ing)\s+by\s+the\s+laws",
        r"laws\s+of\s+the\s+state\s+of",
        r"jurisdiction",
        r"applicable\s+law",
    ],
    "termination": [
        r"terminat(e|ion|ed)",
        r"cancell?ation",
        r"breach\s+of\s+contract",
        r"notice\s+of\s+termination",
    ],
    "limitation_liability": [
        r"limit(ation|ed)\s+(of\s+)?liabilit",
        r"in\s+no\s+event\s+shall",
        r"not\s+be\s+liable",
        r"aggregate\s+liability",
        r"cap\s+on\s+damages",
    ],
    "confidentiality": [
        r"confidential(ity|)?",
        r"non.?disclosure",
        r"proprietary\s+information",
        r"trade\s+secret",
    ],
    "ip_ownership": [
        r"intellectual\s+property",
        r"copyright",
        r"patent",
        r"trademark",
        r"work\s+made\s+for\s+hire",
        r"ownership\s+of\s+(work|deliverable)",
    ],
    "payment": [
        r"payment\s+term",
        r"invoice",
        r"net\s+\d+",
        r"fee",
        r"compensation",
        r"late\s+payment",
    ],
    "renewal": [
        r"auto(matic)?\s*renew",
        r"evergreen",
        r"shall\s+renew",
        r"renewal\s+term",
        r"unless\s+cancelled",
    ],
    "dispute_resolution": [
        r"arbitrat(e|ion)",
        r"mediat(e|ion)",
        r"dispute\s+resolution",
        r"class\s+action\s+waiver",
    ],
}

_HIGH_RISK = {
    "limitation_liability": ["unlimited liability", "no cap", "without limitation"],
    "ip_ownership": ["all rights", "irrevocable", "irrevocably", "irrevoc", "in perpetuity", "perpetual", "forever", "work made for hire"],
    "termination": ["immediate termination", "without notice", "sole discretion"],
    "confidentiality": ["indefinite", "perpetual", "no exceptions"],
}

_RECOMMENDATIONS = {
    "governing_law": ["Verify jurisdiction is favorable to your location."],
    "termination": ["Ensure notice period is adequate (30+ days)."],
    "limitation_liability": ["Negotiate a reasonable cap on damages (e.g., 12 months of fees)."],
    "confidentiality": ["Clarify scope and add mutual NDA if needed."],
    "ip_ownership": ["Confirm ownership of pre-existing IP is excluded."],
    "payment": ["Add late payment interest clause."],
    "renewal": ["Set calendar reminder for opt-out window."],
    "dispute_resolution": ["Confirm arbitration rules and venue are acceptable."],
}


def rule_analyze(text: str) -> ClauseResult:
    text_lower = text.lower()
    scores: dict[str, int] = {}
    for ctype, patterns in _PATTERNS.items():
        count = sum(1 for p in patterns if re.search(p, text_lower))
        if count:
            scores[ctype] = count

    if not scores:
        clause_type = "unknown"
        risk_level = "low"
        risk_score = 0.1
    else:
        clause_type = max(scores, key=lambda k: scores[k])
        risk_level = "low"
        risk_score = 0.2

    # Risk bump
    for phrase in _HIGH_RISK.get(clause_type, []):
        if phrase in text_lower:
            risk_level = "high"
            risk_score = 0.75
            break

    if risk_level == "low" and clause_type in ("limitation_liability", "ip_ownership"):
        risk_level = "medium"
        risk_score = 0.45

    issues = []
    if risk_level == "high":
        issues.append(f"Potentially unfavorable {clause_type.replace('_', ' ')} clause detected.")

    return ClauseResult(
        clause_type=clause_type,
        risk_level=risk_level,
        risk_score=round(risk_score, 3),
        issues=issues,
        recommendations=_RECOMMENDATIONS.get(clause_type, []),
        confidence=min(0.5 + scores.get(clause_type, 0) * 0.1, 0.9),
        source="rule",
    )
