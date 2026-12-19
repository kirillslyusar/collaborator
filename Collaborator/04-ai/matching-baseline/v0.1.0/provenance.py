"""Run-local content fingerprints, not source authentication or outcome evidence."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTRACT = ROOT.parents[1] / "contracts" / "v0.2.0"
CONFIG_NAMES = ("scoring-config.json", "goal-format-matrix.json", "dictionaries.json",
                "tag-classification.json", "attribute-relations.json")
CODE_NAMES = ("data_adapter.py", "constraints.py", "relation_resolver.py", "fit_calculator.py",
              "scoring.py", "matching_engine.py", "matching_output.py", "provenance.py")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def canonical_digest(value):
    return digest(json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                             allow_nan=False).encode("utf-8"))


def _hash_files(root, names):
    return {name: digest((root / name).read_bytes()) for name in names}


_CONFIGS = _hash_files(ROOT, CONFIG_NAMES)
_CODE = _hash_files(ROOT, CODE_NAMES)
_CONTRACT = _hash_files(CONTRACT, ["validate.py", *sorted(p.name for p in CONTRACT.glob("*.schema.json"))])


def run_fingerprints(request):
    # Captured at module import. Restart runtime after changing files/config.
    return {"config_sha256": dict(_CONFIGS),
            "implementation_sha256": canonical_digest(_CODE),
            "contract_sha256": canonical_digest(_CONTRACT),
            "request_sha256": canonical_digest(request),
            "snapshot_sha256": canonical_digest(request["input"]["context"]),
            "rank_policy": "D67-D69-v0.1.0; soft coefficient OPEN"}
