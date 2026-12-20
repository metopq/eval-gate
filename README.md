# eval-gate

Terraform Plan for switching LLM models: diff baseline vs candidate agent evals on accuracy, cost, latency, and tool-call drift directly in GitHub PRs.

```bash
pip install -e .
eval-gate --baseline base.jsonl --candidate cand.jsonl --format markdown
```

MIT License — © 2026 Rashid (`metopq`).
