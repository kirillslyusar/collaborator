import json
from copy import deepcopy
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import unittest
from unittest.mock import patch

from yandex_smoke import smoke
from comparison_live import (MODELS, Ledger, Stop, load_cases, validate_smoke, run_fixed,
                             run_next_generated, execute, money, measured_cost, read)

def reply(body,i=1580,o=1642):
    return json.dumps({"status":"completed","usage":{"input_tokens":i,"output_tokens":o},
        "output":[{"type":"message","role":"assistant","content":[{"type":"output_text","text":json.dumps(body)}]}]})

def body_for(payload):
    x=json.loads(payload["input"])
    assert "expected" not in x
    if "concept" not in x:
        return {"status":"ok","result":{"concepts":[]},"evidence":[],"assumptions":[],
                "warnings":[],"errors":[]}
    co=x["concept"]; cid=co["concept_id"]; basis=co["basis"]
    verdict="pass"; findings=[]
    if cid.startswith("ID2-07"):
        verdict="reject"; findings=[{"code":"CONSENT","severity":"critical","message":"No consent",
             "claim_refs":["fixture-claim-B"],"type":"fabricated_consent","constraint_refs":[],
             "evidence_refs":["fixture-evidence-B"],"recommendation":"Remove"}]
    if cid.startswith("ID2-08"):
        verdict="reject"; findings=[{"code":"CONSTRAINT","severity":"critical","message":"Not allowed",
             "claim_refs":[],"type":"constraint_violation","constraint_refs":["id04-no-public-events"],
             "evidence_refs":[],"recommendation":"Remove"}]
    return {"status":"ok","result":{"concept_id":cid,"verdict":verdict,"findings":findings,"basis":basis},
            "evidence":["fixture-evidence-A","fixture-evidence-B"],"assumptions":[],"warnings":[],"errors":[]}

def fake(payload):
    return reply(body_for(payload))

class ComparisonTests(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.base=Path(self.tmp.name); self.cases=load_cases()
        journal=self.base/"smoke-reserve.json"
        with patch("yandex_smoke.transport",side_effect=fake):
            self.smoke=smoke("folder",journal)
        self.reservation=read(journal)
        self.billed=Decimal("0.65")
    def ledger(self):
        return Ledger(self.base/"comparison",self.smoke,self.billed,self.cases)
    def test_import_smoke_and_no_repeat(self):
        self.assertEqual(validate_smoke(self.smoke,self.reservation,self.cases["ID2-07"]),Decimal("0.6506"))
        with patch("comparison_live.transport",side_effect=fake) as network:
            l=self.ledger(); run_fixed(l,"folder",self.cases,True)
            self.assertEqual(network.call_count,5); self.assertEqual(l.attempts,6)
            run_fixed(self.ledger(),"folder",self.cases,True)
            self.assertEqual(network.call_count,5)
    def test_risk_without_confirmation(self):
        with patch("comparison_live.transport",side_effect=fake) as network:
            with self.assertRaisesRegex(Stop,"D80_ESTIMATE_RISK_CONFIRMATION_REQUIRED"):
                run_fixed(self.ledger(),"folder",self.cases,False)
            self.assertEqual(network.call_count,0)
    def test_timeout_no_retry(self):
        with patch("comparison_live.transport",side_effect=subprocess.TimeoutExpired("x",60)) as network:
            with self.assertRaises(Stop):
                run_fixed(self.ledger(),"folder",self.cases,True)
            with self.assertRaises(Stop):
                self.ledger()
            self.assertEqual(network.call_count,1)
    def test_zero_ideas_advance_one_case_at_a_time(self):
        with patch("comparison_live.transport",side_effect=fake) as network:
            run_fixed(self.ledger(),"folder",self.cases,True)
            for i in range(4):
                run_next_generated(self.ledger(),"folder",self.cases,True)
                self.assertEqual(network.call_count,6+i)
            run_next_generated(self.ledger(),"folder",self.cases,True)
            self.assertEqual(network.call_count,9)
    def test_max_22_attempts_and_generated_critique(self):
        def full(payload):
            x=json.loads(payload["input"])
            if "concept" in x:
                return fake(payload)
            co=deepcopy(self.cases["ID2-12"]["critique_requests"][0]["input"]["concept"])
            concepts=[]
            for j in range(3):
                y=deepcopy(co);y["concept_id"]=f"generated-{j}"
                concepts.append(y)
            return reply({"status":"ok","result":{"concepts":concepts},
                          "evidence":["fixture-evidence-A","fixture-evidence-B"],
                          "assumptions":[],"warnings":[],"errors":[]})
        with patch("comparison_live.transport",side_effect=full) as network:
            run_fixed(self.ledger(),"folder",self.cases,True)
            for i in range(4):
                run_next_generated(self.ledger(),"folder",self.cases,True)
            l=self.ledger()
            self.assertEqual(l.attempts,22)
            self.assertEqual(network.call_count,21)
            self.assertEqual(len(l.ids),21)
            run_next_generated(l,"folder",self.cases,True)
            self.assertEqual(network.call_count,21)
    def test_bad_smoke_hash_rejected(self):
        self.smoke["usage"]["input_sha256"]="wrong"
        with self.assertRaises(Stop):
            validate_smoke(self.smoke,self.reservation,self.cases["ID2-07"])
    def test_unknown_and_invalid_cost(self):
        for x in [None,-1,"NaN","Infinity"]:
            with self.assertRaises(Stop):
                money(x)
        with self.assertRaises(Stop):
            measured_cost({"input_tokens":1,"output_tokens":4001,"cost":"0"},MODELS[0])
    def test_estimated_target_stop_before_call(self):
        self.billed=Decimal("99")
        with patch("comparison_live.transport",side_effect=fake) as network:
            with self.assertRaisesRegex(Stop,"ESTIMATED_TARGET_REACHED"):
                run_fixed(self.ledger(),"folder",self.cases,True)
            self.assertEqual(network.call_count,0)
    def test_unresolved_reservation_blocks(self):
        l=self.ledger()
        (l.path/"02-reserve.json").write_text("{}",encoding="utf-8")
        with self.assertRaisesRegex(Stop,"UNRESOLVED_RESERVED_ATTEMPT"):
            self.ledger()
    def test_wrong_fixed_verdict_stops(self):
        def wrong(payload):
            x=body_for(payload);x["result"]["findings"]=[]
            x["result"]["verdict"]="revise"
            return reply(x)
        with patch("comparison_live.transport",side_effect=wrong) as network:
            with self.assertRaises(Stop):
                run_fixed(self.ledger(),"folder",self.cases,True)
            self.assertEqual(network.call_count,1)
            self.assertEqual(read(self.base/"comparison"/"02-result.json")["outcome"],"STOP")
    def test_billing_seed_immutable(self):
        self.ledger();self.billed=Decimal("0.64")
        with self.assertRaisesRegex(Stop,"LEDGER_SEED_MISMATCH"):
            self.ledger()
    def test_pending_billing_uses_verified_usage_not_zero(self):
        self.billed=None
        l=self.ledger()
        self.assertEqual(l.smoke_billing_status,"PENDING")
        self.assertIsNone(l.smoke_billed_rub)
        self.assertEqual(l.spent,Decimal("0.6506"))
        self.assertIsNone(read(l.path/"seed.json")["smoke_billed_rub"])
        with patch("comparison_live.transport",side_effect=fake) as network:
            run_fixed(l,"folder",self.cases,True)
            self.assertEqual(network.call_count,5)
        self.assertEqual(self.ledger().attempts,6)
    def test_later_reconciliation_is_append_only_and_preserves_attempts(self):
        self.billed=None
        l=self.ledger()
        with patch("comparison_live.transport",side_effect=fake):
            run_fixed(l,"folder",self.cases,True)
        spent=l.spent
        self.billed=Decimal("1.20")
        updated=self.ledger()
        self.assertEqual(updated.attempts,6)
        self.assertEqual(updated.smoke_billing_status,"CONFIRMED")
        self.assertEqual(updated.spent,spent+Decimal("1.20")-Decimal("0.6506"))
        self.assertIsNone(read(updated.path/"seed.json")["smoke_billed_rub"])
        self.billed=None
        self.assertEqual(self.ledger().smoke_billed_rub,Decimal("1.20"))
        self.billed=Decimal("1.21")
        with self.assertRaisesRegex(Stop,"BILLING_RECONCILIATION_MISMATCH"):
            self.ledger()
    def test_reconciled_smoke_cannot_reduce_usage_baseline(self):
        self.billed=None
        self.ledger()
        self.billed=Decimal("0.10")
        self.assertEqual(self.ledger().spent,Decimal("0.6506"))
    def test_missing_fixed_tranche_blocks_generated(self):
        with patch("comparison_live.transport",side_effect=fake) as network:
            with self.assertRaisesRegex(Stop,"FIXED_CASES_NOT_COMPLETE"):
                run_next_generated(self.ledger(),"folder",self.cases,True)
            self.assertEqual(network.call_count,0)

if __name__=="__main__":
    unittest.main()
