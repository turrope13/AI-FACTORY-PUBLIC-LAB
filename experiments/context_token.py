"""Synthetic-only MCP retrieval and actual local prompt-token comparison."""
import hashlib
import json
import os
import subprocess
import sys
import urllib.request

fixture = "\n\n".join(
    [f"### Synthetic record {i}\nRoutine test record {i}. Build completed; unrelated module status: green."
     for i in range(110)]
    + ["### borealcheckpointzxq\nThe retry limit for borealcheckpointzxq is 137."]
    + [f"### Follow-up record {i}\nNo regression found in unrelated synthetic component {i}."
       for i in range(30)])
question = "\nWhat is the retry limit for borealcheckpointzxq? Reply only with the integer."
def ask(evidence):
    data={"model":"local-qwen","messages":[{"role":"user","content":evidence+question}],
          "temperature":0,"max_tokens":24,"stream":False}
    request=urllib.request.Request("http://127.0.0.1:9931/v1/chat/completions",
        data=json.dumps(data).encode(),headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(request,timeout=60) as response:
        obj=json.loads(response.read(65536))
    answer=obj["choices"][0]["message"]["content"].strip().rstrip(".")
    return answer=="137",obj["usage"]["prompt_tokens"]
env={k:os.environ[k] for k in ("PATH","HOME") if k in os.environ}
env.update({"LC_ALL":"C","TZ":"UTC","NODE_ENV":"production"})
with subprocess.Popen(["node",sys.argv[1]],stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                      stderr=subprocess.DEVNULL,text=True,bufsize=1,env=env) as proc:
    seq=0
    def notify(method,params=None):
        msg={"jsonrpc":"2.0","method":method}
        if params is not None:msg["params"]=params
        proc.stdin.write(json.dumps(msg)+"\n");proc.stdin.flush()
    def call(method,params):
        global seq
        seq+=1
        msg={"jsonrpc":"2.0","id":seq,"method":method,"params":params}
        proc.stdin.write(json.dumps(msg)+"\n");proc.stdin.flush()
        for _ in range(100):
            line=proc.stdout.readline(262145)
            if not line or len(line)>262144:raise RuntimeError("MCP reply bound")
            obj=json.loads(line)
            if obj.get("id")==seq:
                if "error" in obj:raise RuntimeError("MCP call error")
                result=obj["result"]
                if result.get("isError"):raise RuntimeError("MCP tool error")
                return result
        raise RuntimeError("MCP reply missing")
    try:
        info=call("initialize",{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"synthetic-lab","version":"1"}})
        notify("notifications/initialized")
        listed=call("tools/list",{})
        names={tool["name"] for tool in listed["tools"]}
        assert {"ctx_index","ctx_search"}<=names
        indexed=call("tools/call",{"name":"ctx_index","arguments":{"content":fixture,"source":"synthetic-retry-records"}})
        found=call("tools/call",{"name":"ctx_search","arguments":{"queries":["borealcheckpointzxq"]}})
        compact="\n".join(c["text"] for c in found["content"] if c.get("type")=="text")
        assert "borealcheckpointzxq" in compact and "137" in compact
        print("CONTEXT_RETRIEVAL_PASS",json.dumps({"version":info.get("serverInfo",{}).get("version"),"raw_bytes":len(fixture.encode()),"retrieved_bytes":len(compact.encode()),"fixture_sha256":hashlib.sha256(fixture.encode()).hexdigest()}),flush=True)
    finally:
        proc.terminate()
        try:proc.wait(timeout=5)
        except subprocess.TimeoutExpired:proc.kill();proc.wait()
raw_ok,raw_tokens=ask(fixture)
compact_ok,compact_tokens=ask(compact)
print("CONTEXT_TOKEN_COMPARISON",json.dumps({"raw_answer_correct":raw_ok,"compact_answer_correct":compact_ok,"raw_prompt_tokens":raw_tokens,"retrieved_prompt_tokens":compact_tokens,"reduction_percent":round(100*(1-compact_tokens/raw_tokens),2)}),flush=True)
assert raw_ok and compact_ok and compact_tokens<raw_tokens
