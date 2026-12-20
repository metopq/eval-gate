from __future__ import annotations
import argparse, json, sys
from pathlib import Path
from eval_gate.core import compare_runs, to_markdown

def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="eval-gate", description="PR merge gate comparing baseline vs candidate LLM eval runs.")
    p.add_argument("--baseline", required=True)
    p.add_argument("--candidate", required=True)
    p.add_argument("--max-pass-drop", type=float, default=0.0)
    p.add_argument("--max-cost-increase", type=float, default=15.0)
    p.add_argument("--format", choices=["markdown", "json"], default="markdown")
    args = p.parse_args(argv)
    b = [json.loads(l) for l in Path(args.baseline).read_text(encoding="utf-8").splitlines() if l.strip()]
    c = [json.loads(l) for l in Path(args.candidate).read_text(encoding="utf-8").splitlines() if l.strip()]
    res = compare_runs(b, c, max_pass_drop_pct=args.max_pass_drop, max_cost_increase_pct=args.max_cost_increase)
    print(json.dumps(res, indent=2) if args.format == "json" else to_markdown(res))
    return 0 if res["passed"] else 1

if __name__ == "__main__":
    sys.exit(main())
