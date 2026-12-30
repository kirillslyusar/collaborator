import copy
import json
import unittest
from unittest.mock import patch
from runner import (CONTRACT, InputRejected, contract, demo, replay_body, run_chain)
from llm_adapter import (AdapterError, ModelAdapter, ModelConfig, ReplayTransport, compute_cost)

class RunnerTests(unittest.TestCase):
    def setUp(self):
        self.x=json.loads((CONTRACT/"examples.json").read_text())
        self.cfg=ModelConfig("mock","fixture","1")
        self.ide=replay_body(self.x["ideation"][1])
        self.val=replay_body(self.x["validation"][1])

    def run_pair(self, ideas=None, validations=None, mode="exploration", candidate="SYN-B"):
        a=ReplayTransport([self.ide] if ideas is None else ideas)
        b=ReplayTransport([self.val] if validations is None else validations)
        result=run_chain(self.x["matching"],candidate,mode,ModelAdapter(self.cfg,a),ModelAdapter(self.cfg,b))
        return result,a,b

    def test_chain_revise(self):
        start=copy.deepcopy(self.x)
        r,a,b=self.run_pair()
        self.assertEqual(self.x,start)
        self.assertEqual(r["validations"][0][1]["result"]["verdict"],"revise")
        contract.validate_exchange(*r["ideation"],[self.x["matching"]])
        contract.validate_exchange(*r["validations"][0],[self.x["matching"],r["ideation"]])
        self.assertEqual((len(a.calls),len(b.calls)),(1,1))
        self.assertTrue(all(x["external_calls"]==0 and x["cost"] is None and x["input_tokens"] is None for x in r["usage"]))

    def test_unknown_candidate(self):
        with self.assertRaises(InputRejected): self.run_pair(candidate="MISSING")

    def test_prior_nonok(self):
        self.x["matching"][1].update(status="needs_input",result=None,warnings=[{"code":"X","message":"X","severity":"warning","object_refs":[]}])
        with self.assertRaises(InputRejected): self.run_pair()

    def test_bad_prior(self):
        self.x["matching"][1]["result"]["candidates"][0]["basis"]["fact_refs"]=["BOGUS"]
        with self.assertRaises(InputRejected): self.run_pair()

    def test_missing_declared_intent_no_call(self):
        r,a,b=self.run_pair(mode="intent_based")
        self.assertEqual(r["ideation"][1]["status"],"needs_input")
        self.assertEqual((len(a.calls),len(b.calls)),(0,0))

    def test_zero_ideas(self):
        self.ide["result"]["concepts"]=[]
        r,a,b=self.run_pair()
        self.assertEqual(r["ideation"][1]["status"],"ok")
        self.assertEqual(len(b.calls),0)

    def test_two_ideas_independent_validation(self):
        co=copy.deepcopy(self.ide["result"]["concepts"][0]);co["concept_id"]="co-2"
        self.ide["result"]["concepts"].append(co)
        second=copy.deepcopy(self.val);second["result"]["concept_id"]="co-2"
        r,a,b=self.run_pair(validations=[self.val,second])
        self.assertEqual(len(b.calls),2)
        self.assertEqual(len({x[0]["run_id"] for x in r["validations"]}),2)
        self.assertTrue(all(x[1]["status"]=="ok" for x in r["validations"]))

    def test_validation_failure_other_idea_continues(self):
        co=copy.deepcopy(self.ide["result"]["concepts"][0]);co["concept_id"]="co-2"
        self.ide["result"]["concepts"].append(co)
        second=copy.deepcopy(self.val);second["result"]["concept_id"]="co-2"
        r,a,b=self.run_pair(validations=[TimeoutError("secret"),second])
        self.assertEqual([x[1]["status"] for x in r["validations"]],["error","ok"])
        self.assertNotIn("secret",json.dumps(r["usage"]))

    def test_invalid_json_and_extra_envelope(self):
        for raw in ("{bad", '{"status":"ok","status":"error"}','{"n":NaN}', {**self.ide,"run_id":"fake"}):
            with self.subTest(raw=str(raw)[:30]):
                r,a,b=self.run_pair(ideas=[raw])
                self.assertEqual(r["ideation"][1]["status"],"error")
                self.assertEqual(len(b.calls),0)

    def test_contract_diagnostics_redacted(self):
        raw={**self.ide,"run_id":"secret-do-not-log"}
        r,a,b=self.run_pair(ideas=[raw])
        self.assertEqual(r["usage"][0]["contract_diagnostic"],{"kind":"rule","code":"OUTPUT_KEYS"})
        self.assertNotIn("secret-do-not-log",json.dumps(r["usage"]))
        self.ide["status"]="unknown-secret-value"
        r,a,b=self.run_pair()
        diagnostic=r["usage"][0]["contract_diagnostic"]
        self.assertEqual(diagnostic["kind"],"schema")
        self.assertNotIn("unknown-secret-value",json.dumps(r["usage"]))

    def test_invented_availability(self):
        self.ide["result"]["concepts"][0]["required_resources"][0]["availability"]="confirmed"
        r,a,b=self.run_pair()
        self.assertEqual(r["ideation"][1]["status"],"error")
        self.assertEqual(len(b.calls),0)

    def test_unsupported_pass(self):
        self.val["result"].update(verdict="pass",findings=[])
        r,a,b=self.run_pair()
        self.assertEqual(r["validations"][0][1]["status"],"error")

    def test_wrong_finding_evidence(self):
        self.val["result"]["findings"][0]["evidence_refs"]=["fixture-evidence-B"]
        r,a,b=self.run_pair()
        self.assertEqual(r["validations"][0][1]["status"],"error")

    def test_foreign_output_evidence(self):
        self.ide["evidence"].append("UNKNOWN")
        r,a,b=self.run_pair()
        self.assertEqual(r["ideation"][1]["status"],"error")

    def test_pair_scope_payload(self):
        ctx=self.x["matching"][0]["input"]["context"]
        p=copy.deepcopy(ctx["profiles"][1]);p.update(project_id="SYN-C",snapshot_id="profile-C",claim_ids=[])
        p["gate"]["current_version"]="profile-C";p["gate"]["review"].update(project_id="SYN-C",subject_version="profile-C",review_id="review-C")
        ctx["profiles"].append(p)
        r,a,b=self.run_pair()
        self.assertNotIn("SYN-C",a.calls[0][1])
        self.assertNotIn("SYN-C",b.calls[0][1])

    def test_unusable_claim_not_sent(self):
        ctx=self.x["matching"][0]["input"]["context"]
        claim=copy.deepcopy(ctx["claims"][0]);claim.update(claim_id="NOT-ADMITTED",label="PRIVATE-UNKNOWN",verification="unverified",evidence_ids=[])
        ctx["claims"].append(claim);ctx["profiles"][0]["claim_ids"].append(claim["claim_id"])
        r,a,b=self.run_pair()
        self.assertNotIn("PRIVATE-UNKNOWN",a.calls[0][1])
        self.assertNotIn("PRIVATE-UNKNOWN",b.calls[0][1])

    def test_adapter_external_disabled(self):
        with self.assertRaises(AdapterError):
            ModelAdapter(ModelConfig("external","model","v1"),ReplayTransport([]))

    def test_limits_and_timeout(self):
        for cfg,times in ((ModelConfig("mock","m","v",max_input_chars=1),None),
                          (ModelConfig("mock","m","v",max_output_chars=1),None),
                          (ModelConfig("mock","m","v",timeout_s=1),[0,2,2])):
            a=ModelAdapter(cfg,ReplayTransport([self.ide]))
            if times:
                with patch("llm_adapter.monotonic",side_effect=times):
                    out,log=a.call("s","d",run_id="r",component="ideation",prompt_version="p")
            else:
                out,log=a.call("s","d",run_id="r",component="ideation",prompt_version="p")
            self.assertIsNone(out); self.assertIsNotNone(log["error"])

    def test_cost_unknown_and_configuration(self):
        cfg=ModelConfig("mock","m","v",input_per_million="2",output_per_million="5",currency="USD",tariff_ref="synthetic-test")
        self.assertEqual(compute_cost(cfg,1000,200),"0.003")
        self.assertIsNone(compute_cost(cfg,None,200))
        self.assertIsNone(compute_cost(self.cfg,1000,200))
        with self.assertRaises(ValueError):
            ModelConfig("mock","m","v",input_per_million="NaN",output_per_million="5",currency="USD",tariff_ref="test")

    def test_run_ids_new(self):
        a,b=demo(),demo()
        self.assertNotEqual(a["ideation"][0]["run_id"],b["ideation"][0]["run_id"])
        self.assertEqual(a["ideation"][1]["result"],b["ideation"][1]["result"])

if __name__=="__main__":
    unittest.main()
