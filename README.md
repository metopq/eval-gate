# eval-gate

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](pyproject.toml)
[![Dependencies: Zero](https://img.shields.io/badge/dependencies-0-brightgreen.svg)](#installation)
[![GitHub Action](https://img.shields.io/badge/Marketplace-GitHub%20Action-green.svg)](#github-actions-marketplace)
[![CI: Passing](https://img.shields.io/badge/CI-Python%203.10%20%7C%203.11%20%7C%203.12-brightgreen.svg)](https://github.com/metopq/eval-gate/actions)

**Deterministic Pull-Request Merge Gate for LLM & Agent Evaluation Regressions.**

`eval-gate` diffs baseline vs. candidate JSONL evaluation runs directly inside CI/CD—blocking merges when accuracy regresses, unit cost inflates, latency degrades, or tool-call behavior drifts. **Zero external dependencies.**

---

## Executive Thesis

Prompt edits, model upgrades, and tool-schema tweaks routinely cause silent regressions:

- **5% on-schedule delivery:** Only **5%** of surveyed enterprises ship AI initiatives on schedule ([Klique 2026–2027 State of Enterprise AI Survey](https://klique.ai/the-control-gap-2026-2027/)).
- **Silent drift:** Fixing 2 edge cases in a system prompt can quietly break 7 production workflows and spike token bills.
- **Deterministic CI enforcement:** `eval-gate` turns subjective "looks good to me" reviews into strict, reproducible pull-request merge checks.

---

## PR Merge-Gate Architecture

```mermaid
flowchart LR
    Base["Baseline Run\n(baseline.jsonl)"] --> Diff["eval-gate Engine\n(compare_runs)"]
    Cand["Candidate Run\n(candidate.jsonl)"] --> Diff
    Diff --> Acc["Pass-Rate Delta\n(vs. --max-pass-drop)"]
    Diff --> Cost["Cost Inflation %\n(vs. --max-cost-increase)"]
    Diff --> Drift["Latency & Tool-Call Drift"]
    Acc --> Verdict["Merge Gate Verdict\n(passed: true / false)"]
    Cost --> Verdict
    Drift --> Verdict
    Verdict --> MD["PR Comment Markdown"]
    Verdict --> JSON["CI Artifact JSON"]
```

---

## Formal Regression Gate Equations

Given baseline run $B$ and candidate run $C$:

1. **Pass-Rate Non-Regression Invariant:**
   $$\Delta p = p_B - p_C \le \tau_{\text{drop}}$$
   Default $\tau_{\text{drop}} = 0.0$ (zero accuracy regression tolerated).

2. **Cost Inflation Ceiling:**
   $$\Delta c_{\%} = \frac{\bar{c}_C - \bar{c}_B}{\bar{c}_B} \times 100 \le \tau_{\text{cost}}$$
   Default $\tau_{\text{cost}} = 15.0\%$.

3. **Fail-Closed Exit Contract:**
   Returns exit code `0` iff all regression checks pass; returns exit code `1` on any breach, immediately blocking PR merge when configured as a required status check.

---

## Installation & Verification

```bash
git clone https://github.com/metopq/eval-gate.git
cd eval-gate
pip install -e .
python3 -m unittest discover -s tests -v
```

Requires **Python 3.10+**. Zero third-party dependencies.

---

## Complete CLI Reference

| Command | Purpose | Exit Code |
| :--- | :--- | :--- |
| `eval-gate --baseline B.jsonl --candidate C.jsonl [--max-pass-drop P] [--max-cost-increase C] [--format markdown\|json]` | Diff eval runs and enforce regression thresholds | `0` pass, `1` blocked |

```bash
eval-gate \
  --baseline examples/baseline.jsonl \
  --candidate examples/candidate.jsonl \
  --max-pass-drop 0.0 \
  --max-cost-increase 15.0 \
  --format markdown
```

---

## Python SDK Reference (`eval_gate.core`)

- `compare_runs(baseline, candidate, max_pass_drop_pct=0.0, max_cost_increase_pct=15.0) -> dict` — Returns structured regression diff and `passed` boolean.
- `to_markdown(result) -> str` — Generates a compact Markdown PR check table.

```python
import json
from pathlib import Path
from eval_gate.core import compare_runs, to_markdown

base = [json.loads(l) for l in Path("examples/baseline.jsonl").read_text().splitlines() if l.strip()]
cand = [json.loads(l) for l in Path("examples/candidate.jsonl").read_text().splitlines() if l.strip()]

res = compare_runs(base, cand, max_pass_drop_pct=0.0, max_cost_increase_pct=15.0)
print(to_markdown(res))
assert res["passed"], "Eval regression blocked merge!"
```

---

## GitHub Actions Marketplace

```yaml
name: LLM Eval Merge Gate
on: [pull_request]

jobs:
  eval-gate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: metopq/eval-gate@v0.2.0
        with:
          baseline: examples/baseline.jsonl
          candidate: examples/candidate.jsonl
          max_pass_drop: "0.0"
          max_cost_increase: "15.0"
          format: markdown
```

---

## Regulatory & Compliance Crosswalk

| Gate Dimension | NIST AI RMF 1.0 | EU AI Act | SOC 2 Type II | Engineering Control |
| :--- | :--- | :--- | :--- | :--- |
| Pass-Rate Non-Regression | `MS2` (Measure) | `Art. 15` (Accuracy) | `CC8.1` | Zero-regression release bar |
| Cost-Change Ceiling | `MG2` (Manage) | — | — | Prevents runaway token bills |
| Deterministic JSONL Diff | `GV1` (Govern) | `Art. 12` (Record-Keeping) | `CC7.2` | Reproducible PR audit trail |

---

## Enterprise AI Governance Suite

Pair with [`agent-passport`](https://github.com/metopq/agent-passport) · [`a2a-guard`](https://github.com/metopq/a2a-guard) · [`shadow-ai-scan`](https://github.com/metopq/shadow-ai-scan) · [`cost-per-outcome`](https://github.com/metopq/cost-per-outcome) · [`enterprise-ai-50`](https://github.com/metopq/enterprise-ai-50) · [`numguard`](https://github.com/metopq/numguard)

## Security & License

See [SECURITY.md](SECURITY.md) for responsible disclosure. MIT © 2026 Rashid ([metopq](https://github.com/metopq)).
