"""One constrained direct inference comparison; identical semantic oracle."""
import concurrent.futures
import json
import urllib.request
from bounded_expression import validate

TASKS = {
    "clamp": "Repair this invented Python expression: def clamp(x, lo, hi): return max(x, hi). For lo <= hi, return x clipped to the inclusive interval. Provide a single Python expression using x, lo, hi, min, max, integers or arithmetic.",
    "ceildiv": "Fix this invented Python bug: def ceildiv(n, d): return n // d. For any integer n and positive integer d, round n/d toward positive infinity. Provide one Python expression using n, d, integers, arithmetic and //."
}
SCHEMA = {"type":"object","properties":{"expression":{"type":"string","maxLength":160}},"required":["expression"],"additionalProperties":False}

def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result: raise ValueError("duplicate key")
        result[key] = value
    return result

def run(item):
    task, prompt = item
    data = {"model":"local-qwen","messages":[{"role":"user","content":prompt+' Return JSON with exactly one key "expression" and its expression string.'}],
            "temperature":0,"max_tokens":112,"stream":False,
            "response_format":{"type":"json_object","schema":SCHEMA}}
    req = urllib.request.Request("http://127.0.0.1:9931/v1/chat/completions",
        data=json.dumps(data).encode(),headers={"Content-Type":"application/json"})
    try:
        with urllib.request.urlopen(req,timeout=90) as r:
            raw = r.read(65537)
        if len(raw)>65536: raise ValueError("response bound")
        result = json.loads(raw, object_pairs_hook=unique)
        answer = json.loads(result["choices"][0]["message"]["content"], object_pairs_hook=unique)
        if not isinstance(answer,dict) or set(answer)!={"expression"} or not isinstance(answer["expression"],str): raise ValueError("shape")
        count=validate(task,answer["expression"])
        print("STRUCTURED_ACCEPTED",task,"cases",count,flush=True)
        return True
    except Exception as exc:
        known={"not a single expression","expression length","expression size","unsupported expression","value bound","semantic mismatch","response bound","shape","duplicate key"}
        reason=str(exc) if type(exc) is ValueError and str(exc) in known else type(exc).__name__
        print("STRUCTURED_REJECTED",task,reason,flush=True)
        return False

if __name__=="__main__":
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        results=list(pool.map(run,TASKS.items()))
    print("STRUCTURED_ACCEPTED_COUNT",sum(results),"/",len(results),flush=True)
    raise SystemExit(0 if all(results) else 1)
