import json
import os
import unittest
from unittest import mock

from kimi_cookbook.client import resolve_api_key, resolve_base_url
from kimi_cookbook.extract import extract_invoice, validate
from tests.fakes import FakeClient, text_reply

GOOD = {"supplier_name": "Example Lab Supplies", "invoice_number": "ELS-1", "invoice_date": "2026-11-03",
        "currency": "GBP", "total_amount": 1195.2, "vat_amount": 199.2, "line_items": []}


class ExtractTest(unittest.TestCase):
    def test_validate(self):
        self.assertEqual(validate(GOOD), [])
        self.assertIn("missing field invoice_number", validate({k: v for k, v in GOOD.items() if k != "invoice_number"}))
        self.assertTrue(validate({**GOOD, "currency": "£"}))
        self.assertTrue(validate({**GOOD, "total_amount": True}))

    def test_retry_with_feedback(self):
        bad = {**GOOD, "currency": "pounds"}
        client = FakeClient([text_reply(json.dumps(bad)), text_reply(json.dumps(GOOD))])
        self.assertEqual(extract_invoice(client, "m", "doc"), GOOD)
        self.assertIn("currency", client.requests[1]["messages"][-1]["content"])
        self.assertEqual(client.requests[0]["response_format"], {"type": "json_object"})

    def test_gives_up(self):
        client = FakeClient([text_reply("not json"), text_reply("still not")])
        with self.assertRaises(ValueError):
            extract_invoice(client, "m", "doc")


class ClientConfigTest(unittest.TestCase):
    def test_regions(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertEqual(resolve_base_url(), "https://api.moonshot.ai/v1")
            self.assertEqual(resolve_base_url("china"), "https://api.moonshot.cn/v1")
            with self.assertRaises(ValueError):
                resolve_base_url("mars")
        with mock.patch.dict(os.environ, {"KIMI_BASE_URL": "https://proxy.example/v1/"}, clear=True):
            self.assertEqual(resolve_base_url("china"), "https://proxy.example/v1")

    def test_key_required(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(RuntimeError):
                resolve_api_key()
        with mock.patch.dict(os.environ, {"MOONSHOT_API_KEY": "x"}, clear=True):
            self.assertEqual(resolve_api_key(), "x")


if __name__ == "__main__":
    unittest.main()
