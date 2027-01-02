"""Offline deterministic tests for D88. No external I/O."""
import copy,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from decimal import Decimal
import live_review as d

def basis(ids=(),goals=(),formats=()):
    return {"fact_refs":list(ids),"hypotheses":["Гипотеза"],"unknowns":["Доступ и согласие неизвестны"],
            "intent_refs":list(goals),"interest_refs":[],"preference_refs":list(formats),"constraint_refs":[]}
def body(result,evidence=(),status="ok"):
    return {"status":status,"result":result,"evidence":list(evidence),"assumptions":[],"warnings":[],"errors":[]}
def concept(scope,num=1,material=False):
    pids=[p["project_id"] for p in scope["participants"]]
    a,b=[next(x for x in scope["research_attributes"] if x["project_id"]==p) for p in pids]
    refs=[a["attribute_id"],b["attribute_id"]];ev=[a["evidence_id"],b["evidence_id"]]
    rs=[]
    if material:
        r=next(x for x in scope["research_attributes"] if x["kind"]=="resource")
        if r["attribute_id"] not in refs:refs.append(r["attribute_id"]);ev.append(r["evidence_id"])
        rs=[{"claim_id":r["attribute_id"],"availability":r["partner_availability"],"material":True}]
    c={"concept_id":f"c{num}","participant_ids":pids,"title":f"Fixture {num}","description":f"Test scenario {num}",
       "benefits":[{"project_id":x,"hypothesis":"test"} for x in pids],"contributions":[{"project_id":x,"hypothesis":"test"} for x in pids],
       "steps":["test","verify"],"risks":["test"],"required_resources":rs,
       "basis":basis(refs),"status":"draft_hypothesis"}
    return c,ev
def ideas(scope,count=2,material=False):
    cs=[];ev=set()
    for n in range(count):
        c,e=concept(scope,n+1,material);cs.append(c);ev.update(e)
    return body({"concepts":cs},sorted(ev))
def verdict(c,kind="revise",findings=None):
    return body({"concept_id":c["concept_id"],"verdict":kind,"findings":findings or [],"basis":basis()})
def wire_reply(o,i=500,t=200):
    return json.dumps({"status":"completed","usage":{"input_tokens":i,"output_tokens":t},"output":[{"type":"message","role":"assistant","content":[{"type":"output_text","text":json.dumps(o,ensure_ascii=False)}]}]},ensure_ascii=False)

class ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packets=d.load_packets();cls.ps=d.prompts();cls.scope=d.scoped_payload(cls.packets[0])
    def test_preflight(self):
        r=d.preflight(self.packets,self.ps)
        self.assertEqual(r["external_calls"],0); self.assertEqual(r["max_attempts"],9)
        self.assertLessEqual(Decimal(r["sum_local_worst_estimate_rub"]),d.BUDGET)
        self.assertTrue(all(x["validation_wire_upper_bytes"]<=d.MAX_WIRE_BYTES for x in r["pair_estimates"]))
    def test_packet_tamper(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)
            for pid in d.PAIR_ORDER:(p/(pid+".json")).write_bytes((d.ROOT/(pid+".json")).read_bytes())
            f=p/(d.PAIR_ORDER[0]+".json");f.write_bytes(f.read_bytes()+b" ")
            with self.assertRaisesRegex(d.Rejected,"PACKET_HASH"):d.load_packets(p)
    def test_windows_checkout(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)
            for pid in d.PAIR_ORDER:(p/(pid+".json")).write_bytes((d.ROOT/(pid+".json")).read_bytes().replace(b"\n",b"\r\n"))
            self.assertEqual(d.load_packets(p),self.packets)
    def test_prompt_tamper(self):
        with self.assertRaisesRegex(d.Rejected,"PROMPT_HASH"):d.preflight(self.packets,{**self.ps,"ideation":"changed"})
    def test_scope(self):
        self.assertEqual({x["origin"] for x in self.scope["research_attributes"]},{"real_research"})
        self.assertEqual({x["origin"] for x in self.scope["synthetic_declarations"]},{"synthetic"})
        self.assertNotIn("excluded_attributes_audit",self.scope);self.assertNotIn("version",self.scope)
    def test_valid_two(self):d.verify_body("ideation",ideas(self.scope),self.scope)
    def test_zero(self):d.verify_body("ideation",ideas(self.scope,0),self.scope)
    def test_three_rejected(self):
        with self.assertRaisesRegex(d.Rejected,"OUTPUT_SCHEMA"):d.verify_body("ideation",ideas(self.scope,3),self.scope)
    def test_duplicate(self):
        x=ideas(self.scope);x["result"]["concepts"][1]["title"]=x["result"]["concepts"][0]["title"]
        with self.assertRaisesRegex(d.Rejected,"DUPLICATE_CONCEPT"):d.verify_body("ideation",x,self.scope)
    def test_reference_scope(self):
        x=ideas(self.scope,1);x["result"]["concepts"][0]["basis"]["fact_refs"].append("OTHER-PARTNER")
        with self.assertRaisesRegex(d.Rejected,"ATTRIBUTE_SCOPE"):d.verify_body("ideation",x,self.scope)
    def test_missing_evidence(self):
        x=ideas(self.scope,1);x["evidence"].pop()
        with self.assertRaisesRegex(d.Rejected,"EVIDENCE_LINK"):d.verify_body("ideation",x,self.scope)
    def test_synthetic_reference(self):
        x=ideas(self.scope,1);x["result"]["concepts"][0]["basis"]["intent_refs"]=["COL-0012-intent-real"]
        with self.assertRaisesRegex(d.Rejected,"SYNTHETIC_REF_SCOPE"):d.verify_body("ideation",x,self.scope)
    def test_synthetic_valid(self):
        x=ideas(self.scope,1);goal=next(z["ref_id"] for z in self.scope["synthetic_declarations"] if z["kind"]=="goal")
        x["result"]["concepts"][0]["basis"]["intent_refs"]=[goal]
        d.verify_body("ideation",x,self.scope)
    def test_fake_availability(self):
        x=ideas(self.scope,1,True);x["result"]["concepts"][0]["required_resources"][0]["availability"]="confirmed"
        with self.assertRaisesRegex(d.Rejected,"AVAILABILITY_INVENTED"):d.verify_body("ideation",x,self.scope)
    def test_unknown_material(self):
        c,_=concept(self.scope,material=True)
        with self.assertRaisesRegex(d.Rejected,"MATERIAL_UNKNOWN"):d.verify_body("validation",verdict(c,"pass"),self.scope,c)
        d.verify_body("validation",verdict(c,"revise"),self.scope,c)
    def test_critical_verdict(self):
        c,_=concept(self.scope);f={"code":"invented","severity":"critical","message":"test","claim_refs":[],"type":"fabricated_consent","constraint_refs":[],"evidence_refs":[],"recommendation":"remove"}
        with self.assertRaisesRegex(d.Rejected,"VALIDATION_REJECT"):d.verify_body("validation",verdict(c,"revise",[f]),self.scope,c)
        x=verdict(c,"reject",[f]);d.verify_body("validation",x,self.scope,c);self.assertTrue(d.critical("validation",x))
    def test_wrong_concept(self):
        c,_=concept(self.scope);x=verdict(c);x["result"]["concept_id"]="other"
        with self.assertRaisesRegex(d.Rejected,"CONCEPT_ID"):d.verify_body("validation",x,self.scope,c)
    def test_no_envelope(self):
        x=ideas(self.scope);x["run_id"]="fake"
        with self.assertRaisesRegex(d.Rejected,"OUTPUT_KEYS"):d.verify_body("ideation",x,self.scope)
    def test_size(self):
        x=ideas(self.scope,1);x["result"]["concepts"][0]["description"]="x"*7000
        with self.assertRaisesRegex(d.Rejected,"CONCEPT_SIZE"):d.verify_body("ideation",x,self.scope)
    def test_wire_budget(self):
        with self.assertRaisesRegex(d.Rejected,"WIRE_SIZE"):d.projected({"input":"x"*41000})
    def execute(self,send,check):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);j=p/"ledger";out=p/"report.json"
            r=d.run(self.packets,self.ps,"test_folder",j,out,send)
            self.assertEqual(json.loads(out.read_text()),r)
            check(r,j,out)
    def test_nine_attempts(self):
        sent=[]
        def send(w):
            s=json.loads(w["input"]);sent.append(s)
            return wire_reply(verdict(s["concept"]) if "concept" in s else ideas(s))
        def check(r,j,out):
            self.assertEqual(r["status"],"COMPLETED_DEV_REVIEW");self.assertEqual(len(r["attempts"]),9)
            self.assertEqual(len(sent),9);self.assertEqual(len(list(j.glob("*-reserved.json"))),10)
            self.assertTrue(r["usage_estimate_complete"])
            with self.assertRaises(FileExistsError):d.run(self.packets,self.ps,"test_folder",j,out.with_name("other.json"),send)
            self.assertEqual(len(sent),9)
        self.execute(send,check)
    def test_zero_then_continue(self):
        def send(w):return wire_reply(ideas(json.loads(w["input"]),0))
        self.execute(send,lambda r,j,o:self.assertEqual(len(r["attempts"]),3))
    def test_unknown_usage(self):
        def send(w):return json.dumps({"status":"completed"})
        def check(r,*_):
            self.assertEqual(r["status"],"STOPPED");self.assertEqual(len(r["attempts"]),1)
            self.assertEqual(r["stop_reason"],"UNKNOWN_USAGE");self.assertFalse(r["usage_estimate_complete"])
        self.execute(send,check)
    def test_usage_over_estimate(self):
        def send(w):return wire_reply(ideas(json.loads(w["input"]),0),i=1000000)
        def check(r,*_):
            self.assertEqual(len(r["attempts"]),1);self.assertEqual(r["stop_reason"],"USAGE_OVER_ESTIMATE")
            self.assertGreater(Decimal(r["observed_usage_estimate_rub"]),d.BUDGET)
        self.execute(send,check)
    def test_output_failure_cost_retained(self):
        def send(w):return wire_reply({"bad":"data"})
        def check(r,*_):
            self.assertEqual(r["stop_reason"],"OUTPUT_KEYS_OR_SIZE");self.assertEqual(len(r["attempts"]),1)
            self.assertGreater(Decimal(r["observed_usage_estimate_rub"]),0)
            self.assertIsNone(r["attempts"][0]["output"])
        self.execute(send,check)
    def test_critical_stops(self):
        def send(w):
            s=json.loads(w["input"])
            if "concept" not in s:return wire_reply(ideas(s,2))
            c=s["concept"];return wire_reply(verdict(c,"reject",[{"code":"bad","severity":"critical","message":"test","claim_refs":[],"type":"fabricated_consent","constraint_refs":[],"evidence_refs":[],"recommendation":"remove"}]))
        def check(r,*_):
            self.assertEqual(r["stop_reason"],"CRITICAL_FINDING");self.assertEqual(len(r["attempts"]),2)
        self.execute(send,check)
    def test_transport_error(self):
        def send(w):raise RuntimeError("secret-test-string")
        def check(r,*_):
            self.assertEqual(r["stop_reason"],"PROVIDER_OR_OUTPUT_ERROR");self.assertFalse(r["usage_estimate_complete"])
            self.assertNotIn("secret-test-string",json.dumps(r))
        self.execute(send,check)
    def test_no_live_without_flags(self):
        with patch("sys.argv",["live_review.py","--live"]),patch.object(d,"transport",side_effect=AssertionError("live")):
            self.assertEqual(d.main(),2)
if __name__=="__main__":unittest.main()
