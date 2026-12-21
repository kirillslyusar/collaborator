"""Provider-neutral offline boundary. No network implementation or credentials."""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from time import monotonic
from typing import Protocol
import json

class AdapterError(Exception):
    pass

@dataclass(frozen=True)
class ModelConfig:
    provider: str
    model_id: str
    model_version: str
    timeout_s: float = 20.0
    max_input_chars: int = 100_000
    max_output_chars: int = 40_000
    input_per_million: str | None = None
    output_per_million: str | None = None
    currency: str | None = None
    tariff_ref: str | None = None

    def __post_init__(self):
        import math
        if not all(isinstance(x,str) and x.strip() for x in (self.provider,self.model_id,self.model_version)):
            raise ValueError("MODEL_CONFIG")
        if isinstance(self.timeout_s,bool) or not isinstance(self.timeout_s,(int,float)) or not math.isfinite(self.timeout_s) or self.timeout_s <= 0:
            raise ValueError("TIMEOUT_CONFIG")
        if any(type(x) is not int or x <= 0 for x in (self.max_input_chars,self.max_output_chars)):
            raise ValueError("SIZE_CONFIG")
        rates=(self.input_per_million,self.output_per_million,self.currency,self.tariff_ref)
        if any(x is not None for x in rates):
            if not all(isinstance(x,str) and x.strip() for x in rates):
                raise ValueError("INCOMPLETE_TARIFF")
            try:
                if any(not Decimal(x).is_finite() or Decimal(x)<0 for x in rates[:2]):
                    raise ValueError("TARIFF")
            except InvalidOperation:
                raise ValueError("TARIFF") from None

@dataclass(frozen=True)
class Completion:
    text: str
    input_tokens: int | None = None
    output_tokens: int | None = None

class Transport(Protocol):
    def complete(self, *, system: str, data: str, timeout_s: float, max_output_chars: int) -> Completion: ...

class ReplayTransport:
    """Explicit scripted results; not a semantic model. No external effects."""
    def __init__(self, replies):
        self._replies=iter(replies)
        self.calls=[]
    def complete(self, *, system, data, timeout_s, max_output_chars):
        self.calls.append((system,data))
        try:
            x=next(self._replies)
        except StopIteration:
            raise AdapterError("REPLAY_EXHAUSTED") from None
        if isinstance(x,Exception):
            raise x
        return Completion(x if isinstance(x,str) else json.dumps(x,ensure_ascii=False,allow_nan=False))

def reject_duplicate(pairs):
    out={}
    for k,v in pairs:
        if k in out:
            raise ValueError("DUPLICATE_JSON_KEY")
        out[k]=v
    return out

def strict_json(s):
    def invalid(_):
        raise ValueError("NONFINITE_JSON")
    return json.loads(s,object_pairs_hook=reject_duplicate,parse_constant=invalid)

def compute_cost(config, input_tokens, output_tokens):
    if any(type(x) is not int or x<0 for x in (input_tokens,output_tokens)):
        return None
    if config.input_per_million is None:
        return None
    return str((Decimal(input_tokens)*Decimal(config.input_per_million)+Decimal(output_tokens)*Decimal(config.output_per_million))/Decimal(1_000_000))

class ModelAdapter:
    """Only replay transport enabled in this milestone. Future real transport must
    enforce a hard network deadline, token limit and approved budget before I/O."""
    def __init__(self, config: ModelConfig, transport: Transport):
        if config.provider!="mock" or type(transport) is not ReplayTransport:
            raise AdapterError("EXTERNAL_CALLS_NOT_ENABLED")
        self.config=config; self.transport=transport

    def call(self, system, data, *, run_id, component, prompt_version):
        cfg=self.config
        log={"run_id":run_id,"component":component,"provider":cfg.provider,
             "model_id":cfg.model_id,"model_version":cfg.model_version,"prompt_version":prompt_version,
             "execution":"mock","external_calls":0,"input_tokens":None,"output_tokens":None,
             "cost":None,"currency":None,"tariff_ref":None,"latency_ms":None,"error":None}
        start=monotonic()
        try:
            if len(system)+len(data)>cfg.max_input_chars:
                raise AdapterError("INPUT_LIMIT")
            result=self.transport.complete(system=system,data=data,timeout_s=cfg.timeout_s,max_output_chars=cfg.max_output_chars)
            if monotonic()-start>cfg.timeout_s:
                raise AdapterError("TIMEOUT")
            if not isinstance(result,Completion) or not isinstance(result.text,str):
                raise AdapterError("TRANSPORT_RESULT")
            if len(result.text)>cfg.max_output_chars:
                raise AdapterError("OUTPUT_LIMIT")
            parsed=strict_json(result.text)
            if not isinstance(parsed,dict):
                raise AdapterError("OUTPUT_NOT_OBJECT")
            return parsed,log
        except AdapterError as exc:
            # Only adapter-owned stable codes are surfaced; no provider/raw data.
            code=str(exc)
            log["error"]=code if code in {"REPLAY_EXHAUSTED","INPUT_LIMIT","TIMEOUT","TRANSPORT_RESULT","OUTPUT_LIMIT","OUTPUT_NOT_OBJECT"} else "TRANSPORT_ERROR"
        except (ValueError,RecursionError):
            log["error"]="INVALID_JSON"
        except TimeoutError:
            log["error"]="TIMEOUT"
        except Exception:
            log["error"]="TRANSPORT_ERROR"
        finally:
            log["latency_ms"]=round((monotonic()-start)*1000,3)
        return None,log
