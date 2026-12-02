import json
import unittest

from kimi_cookbook.payments import REGISTRY, TOOLS, get_fx_quote, screen_payment
from kimi_cookbook.tools import run_tool_loop
from tests.fakes import FakeClient, text_reply, tool_reply


class PaymentToolsTest(unittest.TestCase):
    def test_quote(self):
        q = get_fx_quote("gbp", "kes", 100)
        self.assertEqual(q["pair"], "GBP/KES")
        self.assertLess(q["client_rate"], q["mid_rate"])
        self.assertIn("error", get_fx_quote("GBP", "XXX", 1))

    def test_screening(self):
        self.assertEqual(screen_payment("KE", 500, "GBP", "invoice")["decision"], "pass")
        self.assertEqual(screen_payment("KE", 12_500, "GBP", "invoice")["decision"], "review")
        self.assertEqual(screen_payment("KP", 10, "GBP", "invoice")["decision"], "block")


class ToolLoopTest(unittest.TestCase):
    def test_loop_runs_tools_and_logs(self):
        client = FakeClient([
            tool_reply(("screen_payment", json.dumps({"destination_country": "KE", "amount": 12500,
                                                       "currency": "GBP", "purpose": "invoice"})),
                       ("get_fx_quote", json.dumps({"sell": "GBP", "buy": "KES", "amount": 12500}))),
            text_reply("Needs enhanced due diligence."),
        ])
        audit = []
        out = run_tool_loop(client, "m", [{"role": "user", "content": "hi"}], TOOLS, REGISTRY, audit_log=audit)
        self.assertEqual(out, "Needs enhanced due diligence.")
        self.assertEqual([a["tool"] for a in audit], ["screen_payment", "get_fx_quote"])
        second = client.requests[1]["messages"]
        self.assertEqual([m["role"] for m in second], ["user", "assistant", "tool", "tool"])

    def test_unknown_tool_reported_not_raised(self):
        client = FakeClient([tool_reply(("nope", "{}")), text_reply("ok")])
        audit = []
        run_tool_loop(client, "m", [], TOOLS, REGISTRY, audit_log=audit)
        self.assertIn("error", audit[0]["result"])

    def test_max_turns(self):
        client = FakeClient([tool_reply(("get_fx_quote", "{}"))] * 3)
        with self.assertRaises(RuntimeError):
            run_tool_loop(client, "m", [], TOOLS, REGISTRY, max_turns=3)


if __name__ == "__main__":
    unittest.main()
