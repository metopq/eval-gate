# eval-gate

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](pyproject.toml)
[![Dependencies: Zero](https://img.shields.io/badge/dependencies-0-brightgreen.svg)](#installation)
[![GitHub Action](https://img.shields.io/badge/Marketplace-GitHub%20Action-green.svg)](#github-actions-marketplace)

**Deterministic Pull-Request Merge Gate for LLM & Agent Evaluation Regressions.**

`eval-gate` diffs baseline vs. candidate JSONL evaluation runs inside CI/CD—blocking merges when pass rate drops, unit cost spikes, latency degrades, or tool-call behavior drifts. **Zero external dependencies.**

---

## Executive Summary

Shipping prompt changes, model upgrades, or tool-schema edits without automated regression gates turns production into your test environment:
- **5% on-schedule delivery:** Only **5%** of surveyed enterprises ship AI initiatives on schedule ([Klique 2026–2027 State of Enterprise AI Survey](https://klique.ai/the-control-gap-2026-2027/)).
- **Silent model drift:** Updating a system prompt can fix 2 edge cases while quietly breaking 7 core workflows and doubling token cost.
- **CI-native enforcement:** `eval-gate` integrates directly into GitHub Pull Requests with clean Markdown diff tables and strict exit codes.

---

## PR Gate Architecture

```mermaid
flowchart LR
    Base["Baseline Eval Run\n(baseline.jsonl)"] --> Diff["eval-gate Engine\n(compare_runs)"]
    Cand["Candidate Eval Run\n(candidate.jsonl)"] --> Diff
    Diff --> Pass["Pass-Rate Delta\n(vs. --max-pass-drop)"]
    Diff --> Cost["Cost-Change %\n(vs. --max-cost-increase)"]
    Diff --> Lat["Latency & Tool-Call Drift"]
    Pass --> Verdict["Merge Decision\n(passed: true / false)"]
    Cost --> Verdict
    Lat --> Verdict
    Verdict --> MD["PR Comment Markdown"]
    Verdict --> JSON["CI Artifact JSON"]
```

---

## Formal Regression Gate Equations

Given baseline run $B$ and candidate run $C$:

1. **Pass-Rate Regression Check:**
   $$\Delta p = p_B - p_C \le \tau_{\text{drop}}$$
   Blocks merge whenever pass rate drops by more than `--max-pass-drop` percentage points (default `0.0` — zero regression tolerated).

2. **Cost Inflation Check:**
   $$\Delta c_{\%} = \frac{\bar{c}_C - \bar{c}_B}{\bar{c}_B} \times 100 \le \tau_{\text{cost}}$$
   Blocks merge whenever average cost increases by more than `--max-cost-increase` percent (default `15.0%`).

3. **Deterministic Exit Semantics:**
   Returns exit code `0` when all gates pass; returns exit code `1` on any regression breach.

---

## Installation

```bash
git clone https://github.com/metopq/eval-gate.git
cd eval-gate
pip install -e .
```

Requires **Python 3.10+**. Zero third-party dependencies.

---

## Complete CLI Reference

| Command | Purpose | Exit Code |
| :--- | :--- | :--- |
| `eval-gate --baseline B.jsonl --candidate C.jsonl [--max-pass-drop P] [--max-cost-increase C] [--format markdown\|json]` | Compare two eval JSONL files and enforce regression thresholds | `0` passed, `1` blocked |

### Quick CLI Example

```bash
eval-gate \
  --baseline examples/baseline.jsonl \
  --candidate examples/candidate.jsonl \
  --max-pass-drop 0.0 \
  --max-cost-increase 15.0 \
  --format markdown
```

---

## Python SDK Reference

All public symbols in `eval_gate.core`:

- `compare_runs(baseline, candidate, max_pass_drop_pct=0.0, max_cost_increase_pct=15.0) -> dict` — Compares two lists of run dicts across accuracy, cost, latency, and drift, returning a verdict dict containing `passed`.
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

## Governance & Compliance Mapping

| Gate Dimension | NIST AI RMF 1.0 | EU AI Act | Engineering Control |
| :--- | :--- | :--- | :--- |
| Pass-Rate Non-Regression | `MS2` (Measure) | `Art. 15` (Accuracy) | Zero-regression release bar |
| Cost-Change Ceiling | `MG2` (Manage) | — | Prevents runaway token bills |
| Deterministic JSONL Diff | `GV1` (Govern) | `Art. 12` (Record-Keeping) | Reproducible PR audit trail |

---

## Threat Model & Suite Integration

- **In Scope:** Deterministic offline comparison of baseline vs. candidate eval logs, threshold gating, PR Markdown reporting.
- **Out of Scope:** Executing live LLM calls inside the gate, dataset synthesis, human annotation UIs.
- **Enterprise AI Governance Suite:** Pair with [`agent-passport`](https://github.com/metopq/agent-passport), [`a2a-guard`](https://github.com/metopq/a2a-guard), [`shadow-ai-scan`](https://github.com/metopq/shadow-ai-scan), and [`cost-per-outcome`](https://github.com/metopq/cost-per-outcome).

## Security & License

See [SECURITY.md](SECURITY.md) for responsible disclosure. MIT © 2026 Rashid ([metopq](https://github.com/metopq)).
