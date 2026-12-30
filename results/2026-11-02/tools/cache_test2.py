"""Which request form makes gpt-6-luna on Bedrock cache the shared rules? Real prompts from a v1.2 Luna game; per
variant 4 calls, same system prompt: the 1st writes the cache, the 2nd repeats the 1st exactly, the 3rd and 4th are
new turns. Prints token counts only."""
import glob, json, sys, time, urllib.request, urllib.error
sys.path.insert(0, "${BCB_WORK}/code13/python")
from openai import OpenAI
from battle_city_bench.llm.prompt import RESPONSE_SCHEMA
D = "${BCB_WORK}"
key = [l.split("=", 1)[1].strip().strip('"').strip("'") for l in open(f"{D}/cachetest/.env") if l.startswith("AWS_BEARER_TOKEN_BEDROCK=")][0]
log = sorted(glob.glob(f"{D}/repo/runs/*_luna-v1.2-maps5-35_*stage5_seed6.jsonl"))[0]
recs = [json.loads(l) for l in open(log)]
system = recs[0]["system"]
users = [r["prompt"] for r in recs if r["type"] == "turn"][:3]
order = [users[0], users[0], users[1], users[2]]
client = OpenAI(base_url="https://bedrock-runtime.us-east-1.amazonaws.com/openai/v1", api_key=key, max_retries=0)
fmt = {"type": "json_schema", "json_schema": {"name": "battle_city_action", "schema": RESPONSE_SCHEMA, "strict": True}}

def chat(model, extra):
    out = []
    for u in order:
        t = time.time()
        try:
            r = client.chat.completions.create(model=model, messages=[{"role": "system", "content": system}, {"role": "user", "content": u}],
                                               response_format=fmt, reasoning_effort="medium", max_completion_tokens=4096, extra_body=extra or None)
            d = r.usage.prompt_tokens_details
            out.append(f"in {r.usage.prompt_tokens} cached {(d.cached_tokens if d else 0) or 0} out {r.usage.completion_tokens} {time.time() - t:.1f}s")
        except Exception as e:
            out.append(f"ERROR {str(e)[:160]}")
            break
    return out

def converse(model, schema=False):
    out = []
    for u in order:
        extra = {"reasoning": {"effort": "medium"}, **({"response_format": fmt} if schema else {})}
        body = {"system": [{"text": system}], "messages": [{"role": "user", "content": [{"text": u}]}],
                "inferenceConfig": {"maxTokens": 4096}, "additionalModelRequestFields": extra}
        req = urllib.request.Request(f"https://bedrock-runtime.us-east-1.amazonaws.com/model/{model}/converse", data=json.dumps(body).encode(),
                                     headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
        t = time.time()
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                data = json.loads(resp.read())
                u2 = data["usage"]
                text = "".join(c.get("text", "") for c in data["output"]["message"]["content"])
                try:
                    json.loads(text); ok = "valid JSON answer"
                except Exception:
                    ok = "answer NOT JSON: " + text[:60].replace("\n", " ")
            out.append(f"in {u2.get('inputTokens')} cache read {u2.get('cacheReadInputTokens', 0)} write {u2.get('cacheWriteInputTokens', 0)} "
                       f"out {u2.get('outputTokens')} {time.time() - t:.1f}s; {ok}")
        except urllib.error.HTTPError as e:
            out.append(f"ERROR {e.code} {e.read().decode()[:200]}")
            break
    return out

for name, fn in (("F converse, global, no cache marker, answer format", lambda: converse("global.openai.gpt-6-luna", True)),
                 ("G converse, global, no cache marker, no answer format", lambda: converse("global.openai.gpt-6-luna", False))):
    print(name)
    for line in fn():
        print("   ", line)
