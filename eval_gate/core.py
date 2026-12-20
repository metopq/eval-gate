from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping, Sequence


def compare_runs(
    baseline: Sequence[Mapping[str, Any]],
    candidate: Sequence[Mapping[str, Any]],
    *,
    max_pass_drop_pct: float = 0.0,
    max_cost_increase_pct: float = 15.0,
    max_latency_increase_pct: float = 25.0,
) -> dict[str, Any]:
    b_map = {str(r["id"]): r for r in baseline}
    c_map = {str(r["id"]): r for r in candidate}
    shared = sorted(set(b_map) & set(c_map))
    if not shared:
        return {"passed": False, "reason": "No overlapping case IDs between baseline and candidate."}

    b_pass = sum(1 for k in shared if b_map[k].get("passed")) / len(shared) * 100.0
    c_pass = sum(1 for k in shared if c_map[k].get("passed")) / len(shared) * 100.0
    b_cost = sum(float(b_map[k].get("cost_usd", 0.0)) for k in shared)
    c_cost = sum(float(c_map[k].get("cost_usd", 0.0)) for k in shared)
    b_lat = sum(float(b_map[k].get("latency_ms", 0.0)) for k in shared) / len(shared)
    c_lat = sum(float(c_map[k].get("latency_ms", 0.0)) for k in shared) / len(shared)

    cost_chg = ((c_cost - b_cost) / b_cost * 100.0) if b_cost > 0 else 0.0
    lat_chg = ((c_lat - b_lat) / b_lat * 100.0) if b_lat > 0 else 0.0
    pass_delta = c_pass - b_pass

    regressions = [k for k in shared if b_map[k].get("passed") and not c_map[k].get("passed")]
    tool_drifts = [k for k in shared if b_map[k].get("tools") != c_map[k].get("tools")]

    reasons: list[str] = []
    if pass_delta < -max_pass_drop_pct:
        reasons.append(f"Pass rate dropped {pass_delta:.1f} pts (limit -{max_pass_drop_pct:.1f})")
    if cost_chg > max_cost_increase_pct:
        reasons.append(f"Cost rose +{cost_chg:.1f}% (limit +{max_cost_increase_pct:.1f}%)")
    if lat_chg > max_latency_increase_pct:
        reasons.append(f"Latency rose +{lat_chg:.1f}% (limit +{max_latency_increase_pct:.1f}%)")

    return {
        "passed": len(reasons) == 0,
        "cases_compared": len(shared),
        "baseline_pass_pct": round(b_pass, 2),
        "candidate_pass_pct": round(c_pass, 2),
        "pass_delta_pts": round(pass_delta, 2),
        "cost_change_pct": round(cost_chg, 2),
        "latency_change_pct": round(lat_chg, 2),
        "regressions": regressions,
        "tool_drift_cases": tool_drifts,
        "reasons": reasons,
    }


def to_markdown(res: dict[str, Any]) -> str:
    verdict = "PASS" if res.get("passed") else "FAIL"
    lines = [
        f"### Eval Gate: {verdict}",
        "| Metric | Baseline | Candidate | Delta |",
        "| :--- | :---: | :---: | :---: |",
        f"| Pass Rate | {res['baseline_pass_pct']}% | {res['candidate_pass_pct']}% | {res['pass_delta_pts']:+.1f} pts |",
        f"| Cost Change | — | — | {res['cost_change_pct']:+.1f}% |",
        f"| Latency Change | — | — | {res['latency_change_pct']:+.1f}% |",
    ]
    if res.get("regressions"):
        lines.append(f"\nRegressed cases: `{', '.join(res['regressions'])}`")
    if res.get("tool_drift_cases"):
        lines.append(f"Tool-call drift cases: `{', '.join(res['tool_drift_cases'])}`")
    return "\n".join(lines)
