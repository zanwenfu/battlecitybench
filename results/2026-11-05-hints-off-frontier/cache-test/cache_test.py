"""Does explicit prompt caching work for our real requests on Amazon? Real rules, real turns, the harness's request shape.

Run 2026-11-05 ~2 am ET (gpt-6-luna, then gpt-6.1-sol; $0.08 in all); its answers are answers-*.jsonl here. Paths were made
relative afterwards; nothing else changed. The turns come from one no-hints gpt-6-luna game (map 1, variation 6).
Usage, from the repo root, with the Bedrock key in AWS_BEARER_TOKEN_BEDROCK:
  python results/2026-11-05-hints-off-frontier/cache-test/cache_test.py MODEL SPEND_LIMIT GAME_LOG.jsonl"""
import concurrent.futures as cf, json, os, sys, time, uuid
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "python"))
from battle_city_bench.llm.claude import parse_reply
from battle_city_bench.llm.prompt import RESPONSE_SCHEMA
from openai import OpenAI

HERE = str(Path(__file__).resolve().parent)
PRICE = {"global.openai.gpt-6.1-sol": dict(i=2.0, w=2.5, r=0.20, o=10.0), "global.openai.gpt-6-luna": dict(i=0.10, w=0.125, r=0.01, o=0.50)}
FULL_CAP = {"global.openai.gpt-6.1-sol": 2048, "global.openai.gpt-6-luna": 4096}
BUDGET = float(sys.argv[2])
model = sys.argv[1]

key = os.environ["AWS_BEARER_TOKEN_BEDROCK"]
client = OpenAI(api_key=key, base_url="https://bedrock-runtime.us-east-1.amazonaws.com/openai/v1", max_retries=1, timeout=170)

recs = [json.loads(l) for l in open(sys.argv[3])]
rules = open(ROOT / "results/2026-11-04-hints-off/prompts/rules-without-hints.txt").read()
turns = [r["prompt"] for r in recs if r.get("type") == "turn" and r.get("prompt")]
assert len(turns) >= 20, len(turns)
turns = turns[::max(1, len(turns) // 20)]
print("real turns available", len(turns), "rules chars", len(rules), "turn chars", len(turns[0]), flush=True)
RF = {"type": "json_schema", "json_schema": {"name": "battle_city_action", "schema": RESPONSE_SCHEMA, "strict": True}}
spent = 0.0
out = open(f"{HERE}/answers-{model.split('.', 2)[-1]}.jsonl", "a")
next_turn = iter(turns)
run_key = "battle-city-rules-" + uuid.uuid4().hex[:8]

def call(phase, system, cap=32, extra=None):
    global spent
    if spent >= BUDGET:
        raise SystemExit(f"STOP: spent ${spent:.4f} reached the test limit ${BUDGET}")
    user = next(next_turn)
    t = time.monotonic()
    try:
        resp = client.chat.completions.create(model=model, messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
                                              reasoning_effort="medium", max_completion_tokens=cap, response_format=RF, extra_body=extra or None)
    except Exception as e:
        print(f"{phase:22s} ERROR {type(e).__name__}: {str(e)[:400]}", flush=True)
        return None
    u = resp.usage.model_dump()
    det = u.get("prompt_tokens_details") or {}
    cached, write = det.get("cached_tokens") or 0, det.get("cache_write_tokens") or 0
    plain = u["prompt_tokens"] - cached - write
    p = PRICE[model]
    cost = (plain * p["i"] + write * p["w"] + cached * p["r"] + u["completion_tokens"] * p["o"]) / 1e6
    spent += cost
    text = resp.choices[0].message.content or ""
    print(f"{phase:22s} input {u['prompt_tokens']:5d} = read {cached:5d} + write {write:5d} + plain {plain:5d}; output {u['completion_tokens']:5d}; {time.monotonic()-t:5.1f} s; ${cost:.5f}; finish {resp.choices[0].finish_reason}", flush=True)
    out.write(json.dumps({"phase": phase, "usage": u, "finish": resp.choices[0].finish_reason, "cost": cost, "text": text if cap > 32 else ""}) + "\n"); out.flush()
    return resp

marked = [{"type": "text", "text": rules, "prompt_cache_breakpoint": {"mode": "explicit"}}]
explicit = {"prompt_cache_options": {"mode": "explicit"}, "prompt_cache_key": run_key}

# 1. How requests go today: plain text, Amazon's default mode.
for _ in range(2):
    call("today (default)", rules)
# 2. Explicit mode with no mark: should be plain input, no write charge.
call("explicit, no mark", rules, extra={"prompt_cache_options": {"mode": "explicit"}})
# 3. Explicit mode with one mark after the rules: first call writes, the rest should read.
first = call("marked, first", marked, extra=explicit)
if first is None:
    raise SystemExit("explicit mark refused; stopping")
for i in range(8):
    call(f"marked, one by one {i+1}", marked, extra=explicit)
# 4. Several at once, as a real sweep would.
with cf.ThreadPoolExecutor(4) as pool:
    list(pool.map(lambda i: call(f"marked, together {i+1}", marked, extra=explicit), range(4)))
# 5. A full answer: is it still a usable move?
r = call("marked, full answer", marked, cap=FULL_CAP[model], extra=explicit)
if r is not None:
    print("usable answer:", parse_reply(r.choices[0].message.content or "")[:2], flush=True)
print(f"TOTAL ${spent:.4f}", flush=True)
