"""D79: Responses transport prototype. Fail closed before any HTTP under current caps."""
from dataclasses import dataclass
from decimal import Decimal
import re
from time import monotonic
from llm_adapter import strict_json

ENDPOINT = "https://ai.api.cloud.yandex.net/v1/responses"
MAX_ATTEMPTS = 22
BUDGET_RUB = Decimal("100")
MAX_OUTPUT_TOKENS = 4000
MAX_RESPONSE_BYTES = 256_000
TIMEOUT_SECONDS = 60
TARIFF_REF = "https://aistudio.yandex.ru/ru/docs/ai-studio/pricing (2026-12-21)"
@dataclass(frozen=True)
class Model:
    model_id: str
    input_rate: Decimal
    output_rate: Decimal
    context_upper: int

    def cost(self, input_tokens, output_tokens):
        return (input_tokens*self.input_rate+output_tokens*self.output_rate)/1000

    @property
    def upper_cost(self):
        return self.cost(self.context_upper, MAX_OUTPUT_TOKENS)

MODELS = (
    Model("qwen4-35b-a3b", Decimal("0.10"), Decimal("0.30"), 1_048_576),
    Model("deepseek-v4.1-flash", Decimal("0.30"), Decimal("0.50"), 1_048_576),
)

def preflight():
    # These are conservative documented context bounds, NOT estimated prompt token counts.
    # No verified narrower billed input bound is available. Account tariffs also unverified.
    return {
        "status":"BLOCKED", "reason":"NO_VERIFIED_BILLED_INPUT_CAP",
        "budget_rub":str(BUDGET_RUB), "max_attempts":MAX_ATTEMPTS,
        "output_tokens_cap":MAX_OUTPUT_TOKENS,
        "models":[{"model_id":m.model_id,"context_upper":m.context_upper,
                   "illustrative_context_bound_rub":str(m.upper_cost),
                   "fits_budget_at_context_bound":m.upper_cost<=BUDGET_RUB}
                  for m in MODELS],
        "account_tariff_verified":False, "external_calls":0,
        "api_cost_rub":"0", "semantic_evaluation":"NOT_EVALUATED",
    }

def request_payload(model, folder, system, data):
    if model not in MODELS or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", folder):
        raise ValueError("CONFIG")
    return {"model":f"gpt://{folder}/{model.model_id}",
            "instructions":system,"input":data,"max_output_tokens":MAX_OUTPUT_TOKENS,
            "store":False}

def parse_response(body):
    """No inferred token counts; incomplete/refusal/tool outputs are errors."""
    obj=strict_json(body)
    if not isinstance(obj,dict) or obj.get("status")!="completed":
        raise ValueError("INCOMPLETE_RESPONSE")
    usage=obj.get("usage")
    if not isinstance(usage,dict):
        raise ValueError("MISSING_USAGE")
    i,o=usage.get("input_tokens"),usage.get("output_tokens")
    if any(type(t) is not int or t<0 for t in (i,o)) or o>MAX_OUTPUT_TOKENS:
        raise ValueError("INVALID_USAGE")
    parts=[]
    for item in obj["output"]:
        if item.get("type")=="reasoning":
            continue
        if item.get("type")!="message" or item.get("role")!="assistant":
            raise ValueError("UNEXPECTED_OUTPUT")
        for part in item["content"]:
            if part.get("type")!="output_text" or not isinstance(part.get("text"),str):
                raise ValueError("UNEXPECTED_CONTENT")
            parts.append(part["text"])
    parsed=strict_json("".join(parts))
    if not isinstance(parsed,dict):
        raise ValueError("OUTPUT_NOT_OBJECT")
    return parsed,i,o

class YandexAdapter:
    """Same call boundary as replay adapter. Live I/O disabled by D79 preflight.

    The wire format and response parser can be independently tested offline.
    No runtime override for missing hard token/currency guarantees.
    """
    def __init__(self, model):
        if model not in MODELS:
            raise ValueError("MODEL_NOT_APPROVED")
        self.model=model

    def call(self, system, data, *, run_id, component, prompt_version):
        start=monotonic()
        report=preflight()
        return None, {
            "run_id":run_id,"component":component,"provider":"yandex",
            "model_id":self.model.model_id,"model_version":None,
            "prompt_version":prompt_version,"execution":"blocked",
            "external_calls":0,"input_tokens":None,"output_tokens":None,
            "cost":None,"currency":"RUB","tariff_ref":TARIFF_REF,
            "latency_ms":round((monotonic()-start)*1000,3),"error":report["reason"],
        }
