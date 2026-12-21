import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import subprocess
import io
from types import SimpleNamespace
from unittest.mock import MagicMock
from yandex_smoke import SmokeAdapter, smoke, estimate, MODEL, CEILING, http_worker, transport

def response(body, i=1000,o=100):
    return json.dumps({"status":"completed","usage":{"input_tokens":i,"output_tokens":o},
        "output":[{"type":"message","role":"assistant","content":[{"type":"output_text","text":json.dumps(body)}]}]})

class SmokeTests(unittest.TestCase):
    def call(self, adapter):
        return adapter.call("system","data",run_id="r",component="validation",prompt_version="p")
    def test_reserve_before_transport_and_single_attempt(self):
        with TemporaryDirectory() as d:
            j=Path(d)/"reserve.json"
            def fake(payload):
                self.assertTrue(j.exists())
                self.assertNotIn("tools",payload)
                return response({"status":"ok"})
            with patch("yandex_smoke.transport",side_effect=fake) as transport:
                a=SmokeAdapter("folder",j)
                raw,log=self.call(a)
                self.assertEqual(raw,{"status":"ok"})
                self.assertEqual(log["cost"],"0.13")
                self.assertEqual(log["external_calls"],1)
                self.assertIsNone(self.call(a)[0])
                self.assertIsNone(self.call(SmokeAdapter("folder",j))[0])
                self.assertEqual(transport.call_count,1)
    def test_unknown_cost_timeout_is_not_zero_and_no_retry(self):
        with TemporaryDirectory() as d, patch("yandex_smoke.transport",side_effect=subprocess.TimeoutExpired("worker",60)) as transport:
            j=Path(d)/"reserve.json"
            a=SmokeAdapter("folder",j)
            _,log=self.call(a)
            self.assertEqual(log["error"],"TIMEOUT")
            self.assertIsNone(log["cost"])
            self.assertTrue(j.exists())
            self.call(a)
            self.assertEqual(transport.call_count,1)
    def test_invalid_usage_preserved(self):
        with TemporaryDirectory() as d, patch("yandex_smoke.transport",return_value=response({},1000,4001)):
            _,log=self.call(SmokeAdapter("folder",Path(d)/"r"))
            self.assertEqual(log["error"],"USAGE_LIMIT")
            self.assertEqual(log["output_tokens"],4001)
    def test_synthetic_fixture_and_contract(self):
        # Non-ok body is admissible; never disclose frozen expected result to model.
        body={"status":"needs_input","result":None,"evidence":[],"assumptions":[],
              "warnings":[{"code":"TEST","message":"TEST","severity":"warning","object_refs":[]}],"errors":[]}
        def fake(p):
            payload=json.loads(p["input"])
            self.assertNotIn("expected",payload)
            self.assertEqual(payload["dataset_mode"],"synthetic")
            self.assertEqual(set(payload["pair"]["participant_ids"]),{"SYN-A","SYN-B"})
            return response(body)
        with TemporaryDirectory() as d, patch("yandex_smoke.transport",side_effect=fake):
            result=smoke("folder",Path(d)/"r")
            self.assertEqual(result["exchange"][1]["status"],"needs_input")
            self.assertIsNone(result["usage"]["error"])
            self.assertFalse(result["automatic_continuation"])
    def test_http_wire_one_post(self):
        conn=MagicMock()
        conn.getresponse.return_value.status=200
        conn.getresponse.return_value.read.return_value=b'{}'
        stdout=io.BytesIO()
        with patch("yandex_smoke.http.client.HTTPSConnection",return_value=conn) as https, \
             patch("yandex_smoke.sys.stdin",SimpleNamespace(buffer=io.BytesIO(b'{}'))), \
             patch("yandex_smoke.sys.stdout",SimpleNamespace(buffer=stdout)), \
             patch.dict("os.environ",{"YANDEX_API_KEY":"fake-test-key"}):
            http_worker()
        https.assert_called_once_with("ai.api.cloud.yandex.net",timeout=60)
        conn.request.assert_called_once()
        method,path=conn.request.call_args.args
        self.assertEqual((method,path),("POST","/v1/responses"))
        self.assertEqual(conn.request.call_args.kwargs["headers"]["Authorization"],"Api-Key fake-test-key")
        self.assertEqual(stdout.getvalue(),b'{}')
        conn.close.assert_called_once()
    def test_transport_wall_deadline(self):
        with patch("yandex_smoke.subprocess.run",return_value=SimpleNamespace(returncode=0,stdout=b'{}')) as proc:
            self.assertEqual(transport({}),"{}")
        self.assertEqual(proc.call_args.kwargs["timeout"],60)
        self.assertEqual(proc.call_count,1)
    def test_ceiling_scenario(self):
        self.assertLessEqual(MODEL.upper_cost,CEILING)
        self.assertGreater(estimate({"input":"тест"}),1024)

if __name__=="__main__":
    unittest.main()
