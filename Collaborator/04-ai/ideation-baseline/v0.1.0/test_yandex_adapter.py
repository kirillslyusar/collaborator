import json
import unittest
from decimal import Decimal
from unittest.mock import patch
from yandex_adapter import MODELS, YandexAdapter, parse_response, preflight, request_payload
from run_model_comparison import plan

class YandexTests(unittest.TestCase):
    def test_bounds(self):
        r=preflight()
        self.assertEqual(r["status"],"BLOCKED")
        self.assertEqual(MODELS[0].upper_cost,Decimal("106.0576"))
        self.assertEqual(MODELS[1].upper_cost,Decimal("316.5728"))
        self.assertTrue(all(not m["fits_budget_at_context_bound"] for m in r["models"]))
    def test_adapter_blocks(self):
        for model in MODELS:
            with patch("socket.socket",side_effect=AssertionError("NETWORK")):
                raw,log=YandexAdapter(model).call("x","y",run_id="dev",component="validation",prompt_version="v1")
            self.assertIsNone(raw)
            self.assertEqual(log["external_calls"],0)
            self.assertIsNone(log["cost"])
    def test_payload(self):
        p=request_payload(MODELS[0],"folder","sys","data")
        self.assertEqual(p["model"],"gpt://folder/qwen4-35b-a3b")
        self.assertEqual(p["max_output_tokens"],4000)
        self.assertFalse(p["store"])
        self.assertNotIn("tools",p)
    def test_invalid_folder(self):
        with self.assertRaises(ValueError):
            request_payload(MODELS[0],"../other","sys","data")
    def body(self):
        return {"status":"completed","usage":{"input_tokens":12,"output_tokens":5},
                "output":[{"type":"message","role":"assistant","content":[{"type":"output_text","text":'{"status":"ok"}'}]}]}
    def test_parse(self):
        self.assertEqual(parse_response(json.dumps(self.body())),({"status":"ok"},12,5))
    def test_invalid_usage(self):
        for val in (None,-1,True,4001):
            body=self.body();body["usage"]["output_tokens"]=val
            with self.assertRaises(ValueError):
                parse_response(json.dumps(body))
    def test_incomplete(self):
        body=self.body();body["status"]="incomplete"
        with self.assertRaises(ValueError):
            parse_response(json.dumps(body))
    def test_duplicate(self):
        body=self.body();body["output"][0]["content"][0]["text"]='{"status":"ok","status":"error"}'
        with self.assertRaises(ValueError):
            parse_response(json.dumps(body))
    def test_refusal(self):
        body=self.body();body["output"][0]["content"][0]["type"]="refusal"
        with self.assertRaises(ValueError):
            parse_response(json.dumps(body))
    def test_plan(self):
        with patch("socket.socket",side_effect=AssertionError("NETWORK")):
            r=plan()
        self.assertEqual(r["planned_attempts"],22)
        self.assertEqual(len(r["cases"]),6)
        self.assertEqual(r["external_calls"],0)
        self.assertTrue(all(c["status"]=="NOT_EVALUATED" for c in r["cases"]))

if __name__=="__main__":
    unittest.main()
