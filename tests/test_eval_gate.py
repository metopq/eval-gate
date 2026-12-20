import unittest
from eval_gate.core import compare_runs, to_markdown

class TestEvalGate(unittest.TestCase):
    def test_blocks_regression_and_cost_spike(self):
        b = [{"id": "1", "passed": True, "cost_usd": 0.1, "latency_ms": 100, "tools": ["search"]}]
        c = [{"id": "1", "passed": False, "cost_usd": 0.2, "latency_ms": 120, "tools": ["fetch"]}]
        res = compare_runs(b, c)
        self.assertFalse(res["passed"])
        self.assertEqual(res["regressions"], ["1"])
        self.assertEqual(res["tool_drift_cases"], ["1"])
        self.assertIn("FAIL", to_markdown(res))

if __name__ == "__main__":
    unittest.main()
