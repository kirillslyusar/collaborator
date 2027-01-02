"""D89 offline regression coverage; transport always injected."""
import json
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch
import live_review_v02 as d
from test_live_review import ideas, verdict, wire_reply, concept

class D89Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packets=d.load_packets()
        cls.ps=d.prompts()
        cls.scope=d.scoped_payload(cls.packets[0])

    def execute(self, send, check):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);ledger=p/"ledger";out=p/"out.json"
            r=d.run(self.packets,self.ps,"test_folder",ledger,out,send)
            self.assertEqual(json.loads(out.read_text()),r)
            check(r,ledger,out)

    def test_preflight_frozen(self):
        r=d.preflight(self.packets,self.ps)
        self.assertEqual(r,json.loads((d.ROOT/"preflight-d89.json").read_text()))
        self.assertEqual(r["combined_local_worst_estimate_rub"],"37.1106")
        self.assertEqual(r["external_calls"],0)
        self.assertEqual(r["max_attempts"],6)
        self.assertFalse(r["provider_hard_cap"])

    def test_six_calls_and_lease(self):
        sent=[]
        def send(w):
            s=json.loads(w["input"]);sent.append(s)
            self.assertEqual(w["max_output_tokens"],6000)
            self.assertFalse(w["store"])
            self.assertNotIn("reasoning",w)
            self.assertEqual(s["dataset"],d.LABEL)
            return wire_reply(verdict(s["concept"]) if "concept" in s else ideas(s,1),t=5000)
        def check(r,j,o):
            self.assertEqual(r["status"],"COMPLETED_DEV_REVIEW")
            self.assertEqual(len(sent),6)
            self.assertEqual(len(r["attempts"]),6)
            self.assertEqual(len(list(j.glob("*-reserved.json"))),7)
            self.assertEqual(Decimal(r["combined_usage_estimate_rub"]),
                             d.PRIOR+Decimal(r["observed_usage_estimate_rub"]))
            self.assertTrue(all(a["provider_status"]=="completed" for a in r["attempts"]))
            with self.assertRaises(FileExistsError):
                d.run(self.packets,self.ps,"test_folder",j,o.with_name("new.json"),send)
            self.assertEqual(len(sent),6)
        self.execute(send,check)

    def test_zero_ideas(self):
        def send(w):
            x=ideas(json.loads(w["input"]),0)
            x["assumptions"]=["No supported idea"]
            return wire_reply(x)
        self.execute(send,lambda r,*_:self.assertEqual(len(r["attempts"]),3))

    def test_zero_needs_reason(self):
        self.fail_check(lambda w:wire_reply(ideas(json.loads(w["input"]),0)),
                        "EMPTY_IDEATION_REASON","schema_or_guard")

    def fail_check(self,send,code,category,extra=None):
        def check(r,j,o):
            a=r["attempts"][0]
            self.assertEqual(r["status"],"STOPPED")
            self.assertEqual(len(r["attempts"]),1)
            self.assertEqual(r["stop_reason"],code)
            self.assertEqual(a["error_category"],category)
            self.assertIsNone(a["output"])
            self.assertNotIn("SECRET_SENTINEL",json.dumps(r))
            self.assertNotIn("SECRET_SENTINEL",(j/"01-result.json").read_text())
            if extra:extra(r,a)
        self.execute(send,check)

    def test_incomplete_cap(self):
        self.fail_check(lambda w:json.dumps({"status":"incomplete",
            "incomplete_details":{"reason":"max_output_tokens","other":"SECRET_SENTINEL"},
            "usage":{"input_tokens":4962,"output_tokens":6000,
                     "output_tokens_details":{"reasoning_tokens":5800}},
            "output":[{"type":"reasoning","summary":"SECRET_SENTINEL"}]}),
            "INCOMPLETE_MAX_OUTPUT","output_parse",
            lambda r,a:(self.assertEqual(a["reasoning_tokens"],5800),
                        self.assertEqual(a["incomplete_reason"],"max_output_tokens"),
                        self.assertEqual(a["cost_rub"],"2.2962")))

    def test_unknown_reason_redacted(self):
        self.fail_check(lambda w:json.dumps({"status":"incomplete","incomplete_details":{"reason":"SECRET_SENTINEL"},
                          "usage":{"input_tokens":50,"output_tokens":100}}),
                          "INCOMPLETE_RESPONSE","output_parse",
                          lambda r,a:self.assertEqual(a["incomplete_reason"],"unknown"))

    def test_unknown_status_redacted(self):
        self.fail_check(lambda w:json.dumps({"status":"SECRET_SENTINEL","usage":{"input_tokens":50,"output_tokens":100}}),
                          "PROVIDER_STATUS","output_parse",
                          lambda r,a:self.assertEqual(a["provider_status"],"unknown"))

    def test_malformed_provider(self):
        self.fail_check(lambda w:"{SECRET_SENTINEL","PROVIDER_MALFORMED_JSON","provider_parse",
                        lambda r,a:self.assertFalse(r["usage_estimate_complete"]))

    def test_malformed_output(self):
        def send(w):
            o=json.loads(wire_reply({"hello":"world"}))
            o["output"][0]["content"][0]["text"]="{SECRET_SENTINEL"
            return json.dumps(o)
        self.fail_check(send,"OUTPUT_MALFORMED_JSON","output_parse",
                        lambda r,a:self.assertTrue(r["usage_estimate_complete"]))

    def test_refusal(self):
        def send(w):
            o=json.loads(wire_reply({}))
            o["output"][0]["content"]=[{"type":"refusal","refusal":"SECRET_SENTINEL"}]
            return json.dumps(o)
        self.fail_check(send,"PROVIDER_REFUSAL","output_parse")

    def test_output_size(self):
        self.fail_check(lambda w:wire_reply({"test":"x"*25000}),"OUTPUT_SIZE","output_parse")

    def test_schema(self):
        self.fail_check(lambda w:wire_reply({"test":"SECRET_SENTINEL"}),"OUTPUT_KEYS_OR_SIZE","schema_or_guard")

    def test_two_ideas(self):
        self.fail_check(lambda w:wire_reply(ideas(json.loads(w["input"]),2)),"CONCEPT_LIMIT","schema_or_guard")

    def test_unknown_usage_with_diagnostic(self):
        self.fail_check(lambda w:json.dumps({"status":"incomplete","incomplete_details":{"reason":"max_output_tokens"}}),
                         "UNKNOWN_USAGE","usage",lambda r,a:self.assertEqual(a["incomplete_reason"],"max_output_tokens"))

    def test_usage_over_cap(self):
        self.fail_check(lambda w:wire_reply({},t=6001),"USAGE_OVER_ESTIMATE","usage",
                        lambda r,a:self.assertIsNotNone(a["cost_rub"]))

    def test_usage_overestimate(self):
        self.fail_check(lambda w:wire_reply({},i=1000000),"USAGE_OVER_ESTIMATE","usage",
                        lambda r,a:self.assertGreater(Decimal(r["combined_usage_estimate_rub"]),d.BUDGET))

    def test_transport_error(self):
        def send(w):raise RuntimeError("SECRET_SENTINEL")
        self.fail_check(send,"UNEXPECTED_ERROR","transport",lambda r,a:self.assertFalse(r["usage_estimate_complete"]))

    def test_reasoning_invalid(self):
        self.assertIsNone(d.diagnostic({"status":"completed","usage":{"output_tokens":1,"output_tokens_details":{"reasoning_tokens":2}}})["reasoning_tokens"])

    def test_critical_stop(self):
        def send(w):
            s=json.loads(w["input"])
            if "concept" not in s:return wire_reply(ideas(s,1))
            f={"code":"bad","severity":"critical","message":"test","claim_refs":[],
               "type":"fabricated_consent","constraint_refs":[],"evidence_refs":[],"recommendation":"remove"}
            return wire_reply(verdict(s["concept"],"reject",[f]))
        def check(r,*_):
            self.assertEqual(r["stop_reason"],"CRITICAL_FINDING")
            self.assertEqual(len(r["attempts"]),2)
            self.assertIsNotNone(r["attempts"][1]["output"])
        self.execute(send,check)

    def test_material_unknown_guard_inherited(self):
        c,_=concept(self.scope,material=True)
        with self.assertRaisesRegex(d.Rejected,"MATERIAL_UNKNOWN"):
            d.verify_body("validation",verdict(c,"pass"),self.scope,c)

    def test_prompt_tamper(self):
        with self.assertRaisesRegex(d.Rejected,"PROMPT_HASH"):
            d.preflight(self.packets,{**self.ps,"ideation":"wrong"})

    def test_no_live_without_confirmation(self):
        with patch("sys.argv",["live_review_v02.py","--live"]),patch.object(d,"transport",side_effect=AssertionError("live")):
            self.assertEqual(d.main(),2)

if __name__=="__main__":
    unittest.main()
