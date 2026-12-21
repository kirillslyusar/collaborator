"""MB-05.1: read-only AI-02 boundary. No CSV status promotion or owner approval."""
from collections import defaultdict
from copy import deepcopy
from pathlib import Path
import importlib.util

_CONTRACT = Path(__file__).resolve().parents[2] / "contracts" / "v0.2.0" / "validate.py"
_spec = importlib.util.spec_from_file_location("collaborator_ai02_validate", _CONTRACT)
contract = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(contract)

ATTRIBUTE_KINDS = frozenset(("competency", "resource", "product", "service", "tag"))
OBSERVATION_KINDS = {
    "condition": "description", "constraint": "description", "direct_competitor": "description",
    "market_overlap": "description", "audience_overlap": "audience",
    "organization": "activity", "geography": "city", "audience": "audience",
    "aesthetic": "description", "format_preference": "description", "geography_preference": "city", "audience_preference": "audience",
}


class Snapshot:
    """Validated snapshot plus scoped indexes. Input provenance is not authenticated."""
    def __init__(self, request):
        req = deepcopy(request)
        contract.shape(req)
        contract.require(req["component"] == "matching" and req["message_type"] == "request",
                         "MATCHING_REQUEST")
        contract.require(req["version"]["execution_mode"] == "deterministic", "OFFLINE_MODE")
        self.request = req
        self.input = req["input"]
        self.version = req["version"]
        self.context = self.input["context"]
        self.profiles, self.claims, self.evidence = contract.context(self.context, self.version)
        self.sources = contract.index(self.context["sources"], "source_id")
        self.requester = self.input["requester_id"]
        self.candidates = tuple(self.input["candidate_ids"])
        self.mode = self.input["mode"]
        participants = (self.requester, *self.candidates)
        contract.refs(participants, self.profiles, "PARTICIPANT_ID")
        contract.require(len(set(participants)) == len(participants), "DUPLICATE_PARTICIPANT")
        for pid in participants:
            contract.eligible(self.profiles[pid])
        contract.require(len({self.profiles[p]["origin"] for p in participants}) == 1,
                         "MIXED_PARTICIPANTS")
        self.taxonomy = {(x["kind"], x["code"]): x["status"] for x in self.context["taxonomy_entries"]}
        self.by_project = defaultdict(list)
        self.attributes = defaultdict(lambda: defaultdict(list))
        self.rejected_claims = defaultdict(list)
        for claim in sorted(self.claims.values(), key=lambda c: c["claim_id"]):
            pid = claim["project_id"]
            if not self.usable(claim):
                self.rejected_claims[pid].append(claim["claim_id"])
                continue
            self.by_project[pid].append(claim)
            key = (claim["kind"], claim["code"])
            if claim["kind"] in ATTRIBUTE_KINDS and self.taxonomy.get(key) in ("active", "pilot"):
                self.attributes[pid][key].append(claim)
        self.declarations = {}
        for name in ("intents", "interests", "preferences", "constraints"):
            index = defaultdict(list)
            for item in sorted(self.context[name], key=lambda x: x[name[:-1] + "_id"]):
                index[item["project_id"]].append(item)
            self.declarations[name] = index

    def usable(self, claim):
        return contract.usable(claim, self.evidence, self.version["dataset_mode"]) and bool(
            self.supporting_evidence(claim))

    def supporting_evidence(self, claim):
        return sorted(eid for eid in claim["evidence_ids"]
                      if self.evidence[eid]["relation"] == "supports"
                      and self.evidence[eid]["checked_at"]
                      and (claim["nature"] != "fact" or
                           self.sources[self.evidence[eid]["source_id"]]["type"]
                           not in ("user_statement", "synthetic_fixture")))

    def evidence_for(self, refs):
        return sorted({eid for ref in refs for eid in self.supporting_evidence(self.claims[ref])})

    def declared_intents(self, pid):
        return [x for x in self.declarations["intents"][pid] if x["state"] == "declared"]

    def resource_availability(self, participants, claims):
        """Actual partner availability; existence alone never proves readiness."""
        availability = {c["partner_availability"] for c in claims}
        support = sorted(c["availability_claim_id"] for c in claims if c["availability_claim_id"])
        state = ("met" if availability == {"confirmed"} else
                 "not_met" if availability == {"unavailable"} else "unknown")
        return state, support

    def observation(self, participants, predicate, subject, allowed, owner=None):
        """Opt-in exact structured Claim.value mapping; unknown/free text stays unknown.
        All observations bind an exact pair and subject. Conflicting values are unknown.
        No claim is created or modified here.
        """
        pids = sorted(participants)
        values = []
        for pid in pids:
            for claim in self.by_project[pid]:
                if claim["kind"] != OBSERVATION_KINDS.get(predicate):
                    continue
                value = claim["value"]
                obj = value.get("matching_observation") if isinstance(value, dict) else None
                if not isinstance(obj, dict):
                    continue
                if (set(obj) != {"participants", "predicate", "subject", "owner", "value"}
                        or obj["participants"] != pids or obj["predicate"] != predicate
                        or obj["subject"] != subject or obj["owner"] != owner
                        or not any(type(obj["value"]) is type(x) and obj["value"] == x for x in allowed)):
                    continue
                values.append((obj["value"], claim["claim_id"]))
        distinct = {v for v, _ in values}
        refs = sorted({ref for _, ref in values})
        return (next(iter(distinct)) if len(distinct) == 1 else None, refs)
