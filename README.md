# ClauseGuard

**Contract clause type detection & risk auditing** — 88% accurate ONNX model trained on 2,305 real CUAD contract snippets. Zero API calls, fully offline.

[![PyPI version](https://badge.fury.io/py/clauseguard.svg)](https://pypi.org/project/clauseguard/)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Installation

```bash
pip install clauseguard
```

## Quick Start

```python
from clauseguard import ClauseGuard

cg = ClauseGuard()

# Analyze a single clause
result = cg.analyze("This agreement shall be governed by the laws of the State of Delaware")
print(result)
# {'clause_type': 'governing_law', 'risk_level': 'low', 'risk_score': 0.15,
#  'confidence': 0.999, 'issues': [],
#  'recommendations': ['Verify jurisdiction is favorable to your location.'],
#  'source': 'onnx'}

# High-risk clause example
result = cg.analyze("All intellectual property created under this agreement shall be irrevocably owned by Client.")
print(result["risk_level"])   # high
print(result["issues"])        # ['High-risk clause pattern detected.']

# Batch analysis
clauses = ["Payment due net 30", "Either party may terminate with 7 days notice"]
results = cg.analyze_batch(clauses)

# Full contract risk summary
summary = cg.risk_summary(clauses)
# {'total_clauses': 2, 'high_risk': 0, 'medium_risk': 0, 'low_risk': 2, 'overall_risk': 'low'}
```

Results come from the ONNX model (`'source': 'onnx'`). If the model cannot be
downloaded, a rule-based analyzer is used instead (`'source': 'rule'`); its scores
and issue texts differ (e.g. `'Potentially unfavorable ip ownership clause detected.'`).

## Features

| Feature | Description |
|---------|-------------|
| **Clause Classification** | 8 types: governing_law, termination, limitation_liability, confidentiality, ip_ownership, payment, renewal, dispute_resolution |
| **Risk Scoring** | 3 levels: low / medium / high — with risk score 0.0–1.0 |
| **Issue Detection** | Flags unfavorable provisions (e.g., "irrevocable", "unlimited liability") |
| **Recommendations** | Actionable suggestions per clause type |
| **MCP Tool** | Use as an AI agent tool via `clauseguard.mcp_server` (needs `mcp<2`) |
| **Offline** | No API key needed — ONNX model lazy-loaded from HuggingFace Hub |

## 🤖 ML Model (v1.0 — Real CUAD Data)

Trained on **2,305 real contract snippets** from the CUAD v1 dataset (510 contracts, CC-BY-SA-4.0).

- **Clause type accuracy: 88.44%** (8-class GBM classifier)
- **Risk accuracy: 99.71%** (3-class: low/medium/high)
- Model: [`teyfikoz/clauseguard-contract-model`](https://huggingface.co/teyfikoz/clauseguard-contract-model)
- Lazy-loaded on first call → cached at `~/.cache/clauseguard/`

## Clause Types

```python
from clauseguard import CLAUSE_TYPES
print(CLAUSE_TYPES)
# ['governing_law', 'termination', 'limitation_liability', 'confidentiality',
#  'ip_ownership', 'payment', 'renewal', 'dispute_resolution']
```

## MCP Usage (AI Agents)

The MCP server needs the `mcp` package (1.x), which is not installed by default.

```bash
# In your MCP config:
{
  "clauseguard": {
    "command": "uvx",
    "args": ["--from", "clauseguard", "--with", "mcp<2", "python", "-m", "clauseguard.mcp_server"]
  }
}
```

Tools exposed:
- `analyze_clause(text)` — analyze one clause
- `analyze_contract(full_text)` — split and analyze entire contract

## Risk Auditor

<!-- readme-test: skip -->
```python
from clauseguard import RiskAuditor

auditor = RiskAuditor()
summary = auditor.audit(open("contract.txt").read())
# {"total_clauses": 23, "high_risk": 2, "medium_risk": 7, "low_risk": 14, "overall_risk": "high"}
```

## License

MIT — [Teyfik Öz](https://github.com/teyfikoz)

Dataset: CUAD v1 — The Atticus Project (CC-BY-SA-4.0)
