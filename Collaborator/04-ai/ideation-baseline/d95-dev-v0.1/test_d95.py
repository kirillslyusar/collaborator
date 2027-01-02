"""No provider calls; transport replies and leases explicitly mocked."""
import copy
import contextlib
import io
from decimal import Decimal
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import run_d95 as r
from test_live_review import wire_reply

def no_idea():
    return {"status":"ok","reason":"MOCK no supported idea","issues":[],"result":None}

class D95Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pre,cls.contexts,cls.ps=r.prepare()

    def idea(self,index=0):
        return r.mock.mock_idea(self.contexts[index])

    def verdict(self,verdict="revise"):
        return r.mock.mock_verdict(verdict)

    def execute(self,replies,check=None):
        calls=[]
        reply_iter=iter(replies)
        def send(w):
            calls.append(w)
            self.assertTrue((ledger/f"{len(calls):02d}-reserved.json").exists())
            self.assertFalse((ledger/f"{len(calls):02d}-result.json").exists())
            reply=next(reply_iter)
            if isinstance(reply,Exception):
                raise reply
            return wire_reply(reply) if isinstance(reply,dict) else reply
        with tempfile.TemporaryDirectory() as t:
            base=Path(t);ledger=base/"lease";out=base/"review.json"
            with patch.object(r.g,"transport",side_effect=AssertionError("external transport")):
                report=r._run("mock_folder_1234",ledger,out,send,mock_transport=True)
            self.assertEqual(json.loads(out.read_text()),report)
            self.assertEqual(report["external_attempts_reserved"],0)
            self.assertEqual(report["mock_attempts_reserved"],len(calls))
            if check:check(report,ledger,out,calls)
            return report

    def test_frozen_preflight_and_economics(self):
        self.assertEqual(self.pre,r.g.read_json(r.ROOT/"preflight-d95.json"))
        self.assertEqual(self.pre["sum_local_worst_estimate_rub"],"35.4144")
        self.assertEqual(self.pre["combined_local_worst_estimate_rub"],"43.1555")
        self.assertLessEqual(Decimal(self.pre["combined_local_worst_estimate_rub"]),r.BUDGET)
        self.assertFalse(self.pre["provider_hard_cap"])
        self.assertFalse(self.pre["account_tariff_verified"])
        self.assertEqual(self.pre["external_calls"],0)
        self.assertTrue(r.LIVE_APPROVED)
        self.assertEqual(r.verify_live_authorization(self.pre),r.AUTHORIZATION)

    def test_scope_and_prompt_hashes_frozen(self):
        self.assertEqual(tuple(c.partner for c in self.contexts),r.TOP3)
        with patch.object(r,"prompts",return_value={**self.ps,"ideation":"changed"}):
            with self.assertRaisesRegex(r.g.Rejected,"PROMPT_HASH"):r.prepare()
        with patch.dict(r.CONTEXT_DIGESTS,{"COL-0442":"bad"}):
            with self.assertRaisesRegex(r.g.Rejected,"CONTEXT_HASH"):r.prepare()

    def test_cli_live_locked_with_confirmation_and_dummy_credentials(self):
        with tempfile.TemporaryDirectory() as t:
            out=Path(t)/"out.json"; stdout=io.StringIO()
            with patch.object(r,"LIVE_APPROVED",False), patch.object(r,"_run",side_effect=AssertionError("run")), patch.object(sys,"argv",["run_d95.py","--live","--confirm-rub-tariff","--accept-estimate-risk","--output",str(out)]), contextlib.redirect_stdout(stdout):
                self.assertEqual(r.main(),2)
            self.assertIn("D95_LIVE_NOT_AUTHORIZED",stdout.getvalue())
            self.assertFalse(out.exists())

    def test_inner_real_run_locked(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)
            with patch.object(r,"LIVE_APPROVED",False),self.assertRaisesRegex(r.g.Rejected,"D95_LIVE_NOT_AUTHORIZED"):
                r._run("mock_folder_1234",p/"lease",p/"out",lambda w:self.fail("send"),mock_transport=False)
            self.assertFalse((p/"lease").exists())

    def test_preflight_cli_readback(self):
        proc=subprocess.run([sys.executable,str(r.ROOT/"run_d95.py"),"--preflight"],capture_output=True,text=True)
        self.assertEqual(proc.returncode,0,proc.stderr)
        self.assertEqual(json.loads(proc.stdout),{**self.pre,"status":"PREFLIGHT_OK","live_authorized":True,"local_tariff_confirmation_required":True,"owner_authorization":r.AUTHORIZATION})

    def test_local_confirmations_required_before_lease(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);ledger=p/r.LEDGER.name
            with patch.object(r,"LEDGER",ledger):
                with self.assertRaisesRegex(r.g.Rejected,"CONFIRM_REQUIRED"):
                    r._run("mock_folder_1234",ledger,p/"out",lambda w:self.fail("send"),mock_transport=False)
            self.assertFalse(ledger.exists())

    def test_authorization_tamper_blocks_before_lease(self):
        orig=r.g.read_json
        def reader(path):
            v=orig(path)
            if path.name=="authorization-d95.json":
                v["max_attempts"]=7
            return v
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);ledger=p/r.LEDGER.name
            with patch.object(r,"LEDGER",ledger),patch.object(r.g,"read_json",side_effect=reader):
                with self.assertRaisesRegex(r.g.Rejected,"AUTHORIZATION_MISMATCH"):
                    r._run("mock_folder_1234",ledger,p/"out",lambda w:self.fail("send"),mock_transport=False,confirm_rub_tariff=True,accept_estimate_risk=True)
            self.assertFalse(ledger.exists())

    def test_authorized_path_with_mock_send_and_temporary_lease(self):
        # Exercise the positive gate without calling the provider. No actual live result.
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);ledger=p/r.LEDGER.name;out=p/"out.json";calls=[]
            def send(w):
                calls.append(w)
                return wire_reply(no_idea())
            with patch.object(r,"LEDGER",ledger),patch.object(r.g,"transport",side_effect=AssertionError("network forbidden")):
                rep=r._run("mock_folder_1234",ledger,out,send,mock_transport=False,confirm_rub_tariff=True,accept_estimate_risk=True)
            self.assertEqual(len(calls),3)
            self.assertEqual(rep["status"],"COMPLETED_DEV_REVIEW")
            self.assertEqual(rep["owner_authorization"],r.AUTHORIZATION)
            self.assertTrue(rep["local_tariff_and_risk_confirmed"])
            self.assertEqual(json.loads((ledger/"run-reserved.json").read_text())["owner_authorization"],r.AUTHORIZATION)

    def test_wrong_live_lease_rejected(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);ledger=p/"wronglease"
            with self.assertRaisesRegex(r.g.Rejected,"LEDGER_SCOPE"):
                r._run("mock_folder_1234",ledger,p/"out",lambda w:self.fail("send"),mock_transport=False,confirm_rub_tariff=True,accept_estimate_risk=True)
            self.assertFalse(ledger.exists())

    def test_six_mock_stages_and_ledger(self):
        replies=[x for i in range(3) for x in (self.idea(i),self.verdict())]
        def check(report,ledger,out,calls):
            self.assertEqual(report["status"],"COMPLETED_MOCK_REVIEW")
            self.assertEqual(len(calls),6)
            self.assertEqual([p["verdict"] for p in report["pairs"]],["revise"]*3)
            self.assertTrue(all(not p["verified_proposal"] for p in report["pairs"]))
            self.assertEqual(Decimal(report["observed_usage_estimate_rub"]),Decimal("0.66"))
            self.assertIsNone(report["actual_billing_rub"])
            self.assertEqual(len(list(ledger.glob("*-reserved.json"))),7)
            self.assertEqual(len(list(ledger.glob("*-result.json"))),7)
            for j in range(0,6,2):
                a,b=[json.loads(w["input"]) for w in calls[j:j+2]]
                self.assertEqual(a,{k:v for k,v in b.items() if k not in ("idea","ideation_issues")})
                self.assertFalse(a["real_generation_allowed"])
                self.assertEqual(a["dataset"],r.LABEL)
                self.assertEqual(calls[j]["max_output_tokens"],6000)
                self.assertFalse(calls[j]["store"])
            for path in ledger.glob("*.json"):
                self.assertNotIn("MOCK fixture",path.read_text())
                self.assertNotIn("mock_folder_1234",path.read_text())
            old={p:p.read_bytes() for p in ledger.glob("*.json")}
            with self.assertRaises(FileExistsError):
                r._run("mock_folder_1234",ledger,out.with_name("new.json"),lambda w:self.fail("retry"),mock_transport=True)
            self.assertEqual(old,{p:p.read_bytes() for p in ledger.glob("*.json")})
        self.execute(replies,check)

    def test_no_idea_skips_validation(self):
        rep=self.execute([no_idea()]*3)
        self.assertEqual(rep["status"],"COMPLETED_MOCK_REVIEW")
        self.assertEqual(rep["mock_attempts_reserved"],3)
        self.assertTrue(all(p["status"]=="NO_IDEA" for p in rep["pairs"]))

    def test_critical_validation_stops_remaining_pairs(self):
        v=self.verdict("reject")
        v["result"]["findings"][0].update(type="fabricated_consent",severity="critical")
        rep=self.execute([self.idea(),v])
        self.assertEqual(rep["stop_reason"],"CRITICAL_FINDING")
        self.assertEqual(rep["mock_attempts_reserved"],2)
        self.assertEqual(rep["not_attempted"],list(r.TOP3[1:]))
        self.assertEqual(rep["attempts"][1]["output"]["result"]["verdict"],"reject")
        self.assertEqual(rep["pairs"][0]["status"],"STOPPED")

    def test_unknown_usage(self):
        rep=self.execute(['{"status":"completed"}'])
        self.assertEqual(rep["stop_reason"],"UNKNOWN_USAGE")
        self.assertFalse(rep["usage_estimate_complete"])

    def test_incomplete_with_known_usage(self):
        rep=self.execute([json.dumps({"status":"incomplete","incomplete_details":{"reason":"max_output_tokens"},"usage":{"input_tokens":500,"output_tokens":6000,"output_tokens_details":{"reasoning_tokens":5000}}})])
        self.assertEqual(rep["stop_reason"],"INCOMPLETE_MAX_OUTPUT")
        self.assertTrue(rep["usage_estimate_complete"])
        self.assertEqual(rep["attempts"][0]["reasoning_tokens"],5000)

    def test_usage_over_cap_recorded_then_stopped(self):
        rep=self.execute([wire_reply(self.idea(),i=100000,t=6001)])
        self.assertEqual(rep["stop_reason"],"USAGE_OVER_ESTIMATE")
        self.assertEqual(rep["mock_attempts_reserved"],1)
        self.assertEqual(rep["attempts"][0]["input_tokens"],100000)

    def test_timeout_stops_no_retry(self):
        rep=self.execute([subprocess.TimeoutExpired("dummy",60)])
        self.assertEqual(rep["stop_reason"],"TIMEOUT")
        self.assertFalse(rep["usage_estimate_complete"])
        self.assertEqual(rep["mock_attempts_reserved"],1)

    def test_malformed_and_refusal(self):
        for reply,code in [('not json',"PROVIDER_MALFORMED_JSON"),
                           (json.dumps({"status":"completed","usage":{"input_tokens":1,"output_tokens":1},"output":[{"type":"message","role":"assistant","content":[{"type":"refusal","refusal":"PRIVATE"}]}]}),"PROVIDER_REFUSAL")]:
            rep=self.execute([reply])
            self.assertEqual(rep["stop_reason"],code)
            self.assertNotIn("PRIVATE",r.g.canonical(rep))

    def test_schema_invalid_no_draft_or_raw(self):
        x=self.idea();x["issues"][0]["refs"]=["BAD_SECRET"]
        def check(rep,ledger,out,calls):
            self.assertEqual(rep["pairs"][0]["reason_code"],"DTO_SCHEMA")
            self.assertEqual(rep["status"],"COMPLETED_WITH_PAIR_REJECTIONS")
            self.assertFalse(r.quarantine_path(out,1).exists())
            self.assertNotIn("BAD_SECRET",out.read_text())
        self.execute([x,no_idea(),no_idea()],check)

    def test_guard_failure_quarantines_only_title_description(self):
        x=self.idea();x["result"]["basis"]["attributes"].append("Z999")
        def check(rep,ledger,out,calls):
            self.assertEqual(rep["stop_reason"],"ALIAS_UNKNOWN")
            draft=json.loads(r.quarantine_path(out,1).read_text())
            self.assertEqual(set(draft["business_text"]),{"title","description"})
            self.assertEqual(draft["run_id"],rep["attempts"][0]["run_id"])
            self.assertIsNone(rep["attempts"][0]["output"])
            self.assertNotIn("Z999",out.read_text())
        self.execute([x],check)

    def test_draft_secret_block_and_no_report_leak(self):
        x=self.idea();x["result"]["title"]="VERY_PRIVATE_KEY_SENTINEL"
        with patch.dict(os.environ,{"YANDEX_API_KEY":"VERY_PRIVATE_KEY_SENTINEL"}):
            def check(rep,ledger,out,calls):
                self.assertEqual(rep["stop_reason"],"SECRET_IN_OUTPUT")
                self.assertFalse(r.quarantine_path(out,1).exists())
                self.assertNotIn("VERY_PRIVATE_KEY_SENTINEL",out.read_text())
            self.execute([x],check)

    def test_material_unknown_no_pass(self):
        rep=self.execute([self.idea(),self.verdict("pass")])
        self.assertEqual(rep["stop_reason"],"MATERIAL_UNKNOWN_OR_UNSUPPORTED")
        self.assertEqual(rep["mock_attempts_reserved"],2)

    def test_wire_size_and_budget_guard(self):
        with self.assertRaisesRegex(r.g.Rejected,"WIRE_SIZE"):r.projected({"x":"x"*40001})
        with patch.object(r,"BUDGET",Decimal("1")):
            with self.assertRaisesRegex(r.g.Rejected,"PLAN_BUDGET"):r.prepare()

    def test_existing_output_blocks_before_lease(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);o=p/"out.json";o.write_text("keep")
            with self.assertRaisesRegex(r.g.Rejected,"OUTPUT_EXISTS"):
                r._run("mock_folder_1234",p/"lease",o,lambda w:self.fail("send"),mock_transport=True)
            self.assertEqual(o.read_text(),"keep")
            self.assertFalse((p/"lease").exists())

    def test_rejected_draft_existing_blocks(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);o=p/"out.json";draft=r.quarantine_path(o,2);draft.write_text("keep")
            with self.assertRaisesRegex(r.g.Rejected,"OUTPUT_EXISTS"):
                r._run("mock_folder_1234",p/"lease",o,lambda w:self.fail("send"),mock_transport=True)
            self.assertFalse((p/"lease").exists());self.assertEqual(draft.read_text(),"keep")

    def test_actual_validation_oversize_skips_pair_before_reservation(self):
        x=self.idea(1)
        x["issues"][0]["message"]="x"*19000
        rep=self.execute([no_idea(),x,no_idea()])
        self.assertEqual(rep["pairs"][1]["reason_code"],"WIRE_SIZE")
        self.assertEqual(rep["mock_attempts_reserved"],3)
        self.assertIsNone(rep["pairs"][1]["validation_attempt"])
        self.assertEqual(rep["not_attempted"],[])
        self.assertGreater(rep["pairs"][1]["validation_wire_bytes"],r.MAX_WIRE_BYTES)

    def test_changed_frozen_preflight_no_lease(self):
        orig=r.g.read_json
        def reader(path):
            value=orig(path)
            if path.name=="preflight-d95.json":
                value["budget_target_rub"]="500"
            return value
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)
            with patch.object(r.g,"read_json",side_effect=reader),self.assertRaisesRegex(r.g.Rejected,"FROZEN_PREFLIGHT_MISMATCH"):
                r._run("mock_folder_1234",p/"lease",p/"out",lambda w:self.fail("send"),mock_transport=True)
            self.assertFalse((p/"lease").exists())

    def test_early_wire_rejection_no_attempt(self):
        with patch.object(r,"MAX_WIRE_BYTES",1000):
            with self.assertRaisesRegex(r.g.Rejected,"WIRE_SIZE"):r.prepare()

    def test_long_concept_reaches_validation_without_truncation(self):
        x=self.idea()
        x["result"]["description"]="сценарий "*360
        x["result"]["basis"]["unknowns"].append({"message":"условие "*110,"material":True})
        raw=r.g.canonical(x)
        with self.assertRaisesRegex(r.g.Rejected,"CONCEPT_SIZE"):
            r.d.assemble_ideation(raw,self.contexts[0])
        def check(rep,ledger,out,calls):
            self.assertEqual(rep["status"],"COMPLETED_MOCK_REVIEW")
            self.assertGreater(rep["attempts"][0]["concept_bytes"],6000)
            self.assertEqual(json.loads(calls[1]["input"])["idea"],x["result"])
            self.assertLessEqual(rep["pairs"][0]["validation_wire_bytes"],40000)
            self.assertEqual(rep["pairs"][0]["verdict"],"revise")
        self.execute([x,self.verdict(),no_idea(),no_idea()],check)

    def test_validation_format_failure_isolation(self):
        v=self.verdict();del v["result"]["verdict"]
        rep=self.execute([self.idea(),v,self.idea(1),self.verdict(),no_idea()])
        self.assertEqual(rep["status"],"COMPLETED_WITH_PAIR_REJECTIONS")
        self.assertEqual(rep["pairs"][0]["status"],"PAIR_TECHNICAL_REJECTED")
        self.assertEqual(rep["pairs"][1]["status"],"VALIDATED_DEV")
        self.assertTrue(all(not p["verified_proposal"] for p in rep["pairs"]))

    def test_critical_marker_with_invalid_schema_stops(self):
        x=self.idea();x["issues"][0]["severity"]="critical";del x["result"]["title"]
        rep=self.execute([x])
        self.assertEqual(rep["status"],"STOPPED")
        self.assertEqual(rep["mock_attempts_reserved"],1)
        self.assertTrue(rep["attempts"][0]["critical_signal"])

    def test_body_limit_not_removed(self):
        x=self.idea()
        x["result"]["description"]="x"*23500
        rep=self.execute([x,no_idea(),no_idea()])
        self.assertEqual(rep["status"],"COMPLETED_WITH_PAIR_REJECTIONS")
        self.assertIn(rep["pairs"][0]["reason_code"],r.PAIR_FORMAT_CODES)

    def test_malformed_model_json_local_not_provider_error(self):
        obj=json.loads(wire_reply(self.idea()))
        for item in obj["output"]:
            if item["type"]=="message":item["content"][0]["text"]="not JSON"
        rep=self.execute([json.dumps(obj),no_idea(),no_idea()])
        self.assertEqual(rep["pairs"][0]["reason_code"],"OUTPUT_MALFORMED_JSON")
        self.assertEqual(rep["status"],"COMPLETED_WITH_PAIR_REJECTIONS")

if __name__=="__main__":
    unittest.main()
