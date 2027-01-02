import copy
import json
import tempfile
import unittest
from pathlib import Path
import select_top_k as s

class TopKTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.pairs,cls.names=s.load()
    def result(self,k=3,pairs=None):
        return s.select(self.pairs if pairs is None else pairs,self.names,k)
    def test_frozen_top3_top5(self):
        for k in (3,5):
            r=self.result(k)
            self.assertEqual(r,json.loads((s.ROOT/f"top{k}.json").read_text()))
            self.assertEqual(len(r["selected"]),k)
        self.assertEqual([x["project_id"] for x in self.result(5)["selected"]],
                         ["COL-0442","COL-0472","COL-0787","COL-0788","COL-0013"])
    def test_order_invariant(self):
        self.assertEqual(self.result(),self.result(pairs=list(reversed(self.pairs))))
    def test_no_generation_or_real_admission(self):
        r=self.result(5)
        self.assertEqual(r["external_llm_calls"],0)
        self.assertFalse(r["actual_generation_allowed"])
        self.assertEqual(r["confirmed_readiness_count"],0)
        self.assertTrue(all(not p["generation_allowed"] for p in r["selected"]))
    def test_unknown_not_padded(self):
        p=next(p for p in self.pairs if p["rank_score"] is None)
        r=self.result(pairs=[p]);self.assertEqual(r["selected"],[])
        self.assertEqual(r["excluded"][0]["reason"],"NO_NUMERIC_RANK")
    def test_only_one_available(self):
        p=next(p for p in self.pairs if p["rank_score"] is not None)
        self.assertEqual(len(self.result(5,[p])["selected"]),1)
    def test_blocked_excluded(self):
        p=copy.deepcopy(self.pairs[0]);p["primary"]["blocked"]=True
        r=self.result(pairs=[p]);self.assertEqual(r["selected"],[])
        self.assertEqual(r["excluded"][0]["reason"],"BLOCKED_OR_NOT_ADMITTED")
    def test_zero_functional_excluded(self):
        p=copy.deepcopy(self.pairs[0]);p["opportunities"][0]["functional_a"]=0
        self.assertEqual(self.result(pairs=[p])["excluded"][0]["reason"],"UNKNOWN_OR_ZERO_FUNCTIONAL")
    def test_duplicate_id_rejected(self):
        with self.assertRaisesRegex(ValueError,"PAIR_ID"):self.result(pairs=[self.pairs[0]]*2)
    def test_rank_inconsistency_rejected(self):
        p=copy.deepcopy(self.pairs[0]);p["primary"]["rank_score"]=-1
        with self.assertRaisesRegex(ValueError,"INCONSISTENT_RANK"):self.result(pairs=[p])
    def test_cutoff_tie(self):
        pairs=copy.deepcopy(self.pairs)
        p=next(p for p in pairs if p["rank"]==4)
        p["rank_score"]=pairs[0]["rank_score"];p["primary"]["rank_score"]=p["rank_score"]
        self.assertTrue(self.result(pairs=pairs)["cutoff_tie"])
        self.assertEqual(len(self.result(pairs=pairs)["selected"]),3)
    def test_k_bounds(self):
        for k in (0,2,6,True):
            with self.assertRaisesRegex(ValueError,"K_RANGE"):self.result(k)
    def test_pinned_hash(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"snapshot";p.write_bytes(s.DATA.read_bytes()+b" ")
            with self.assertRaisesRegex(ValueError,"INPUT_BLOB_MISMATCH"):s.pinned_text(p,s.DATA_BLOB)
if __name__=="__main__":unittest.main()
