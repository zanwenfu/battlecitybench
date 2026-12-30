"""Item 2 of the fixed list: a blind sample of 30 kills for a person to judge (free; reads saved games; no model).

    python3 -I results/2026-11-12-sorting-check/tools/make_sample.py TABLEDIR        # repo root

Draws 30 kills of the six models' base games at random (seed 1), by my label as used (V0): 6 shown, 6 offered, 8 own
line, 6 led, 4 at a spawn. Writes sample/check.html (one card a kill, with the turn text the model really saw at the
start of the answer that fired the shot, its answer and plan, and what the bullet did; my label is NOT in the page) and
sample/key.json (my label for each card; kept apart).
Scoring, fixed before anyone answers: a card answered Yes or No agrees with me when Yes meets shown or offered and No
meets own line, led or at a spawn. Reported: agreement overall and by label, Cohen's kappa, and the cards answered
"can't tell". Under 80% agreement, or kappa under 0.6, the sorting is not good enough to carry the claim as worded.
"""
import html
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MOMENTS = ROOT / "results/2026-11-10-moments"
sys.path.insert(0, str(MOMENTS / "tools"))
import kill_report as KR  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "sample"
LABELS = {"Opus": "opus-v1.2", "Sol": "sol-v1.2-105", "Sonnet": "sonnet-v1.2-125", "Haiku": "haiku-v1.2-125",
          "Luna": "luna-v1.2-125", "GLM": "glm5-v1.2"}
WANT = {"shown": 6, "offered": 6, "own line": 8, "led": 6, "at a spawn": 4}
HEADS = ["YOU (", "LINES OF FIRE (", "WHERE TO SHOOT FROM (", "ENEMIES ON THE FIELD:", "MAP ("]


def block(p, head):
    if head not in p:
        return ""
    return head + p.split(head, 1)[1].split("\n\n", 1)[0]


def main(tabledir):
    pool = {k: [] for k in WANT}
    for player in LABELS:
        rows, _ = KR.table(tabledir, player)
        for k in map(json.loads, open(MOMENTS / "outputs" / f"kill_frames_{player}.jsonl")):
            row = rows.get((k["map"], k["variation"], k.get("fired_turn")))
            kind, letter = KR.classify(k, row)
            if kind in pool and row is not None:
                pool[kind].append((player, k, letter or KR.letter_at(row, k.get("target_at_start"))))
    rng = random.Random(1)
    picked = []
    for kind, n in WANT.items():
        for item in rng.sample(sorted(pool[kind], key=lambda x: (x[0], x[1]["map"], x[1]["variation"], x[1]["turn"], x[1]["i"])), n):
            picked.append((kind, *item))
    rng.shuffle(picked)
    logs = {}
    cards, key = [], {}
    for n, (kind, player, k, letter) in enumerate(picked, 1):
        man = json.loads(next((ROOT / "results").glob(f"*/sweeps/{LABELS[player]}.json")).read_text())
        g = next(x for x in man["games"] if int(x["stage"]) == k["map"] and int(x["seed"]) == k["variation"])
        if g["log"] not in logs:
            logs[g["log"]] = [json.loads(l) for l in open(ROOT / "runs" / g["log"])]
        t = next(r for r in logs[g["log"]] if r["type"] == "turn" and r["turn"] == k["fired_turn"])
        p, d = t["prompt"], t["decision"]
        first = p.split("\n", 1)[0]
        text = "\n\n".join(b for b in (block(p, h) for h in HEADS) if b)
        start, hit = k.get("target_at_start"), k["at_kill"]
        where = (f"When the answer began, that enemy was at row {start['y'] / 8:.1f}, col {start['x'] / 8:.1f}, facing {start['direction']}."
                 if start else "When the answer began, that enemy was not on the field yet.")
        name = f"enemy {letter}" if letter else "an enemy"
        ans = f"move: {d.get('move')}" + (f", cells: {d.get('cells')}" if d.get("cells") is not None else "") + \
              (f", then face: {d.get('then_face')}" if d.get("then_face") else "") + f", fire: {'yes' if d.get('fire') else 'no'}"
        cards.append({"n": n, "title": f"{player}, map {k['map']}, game {k['variation']}, turn {k['fired_turn']}", "first": first,
                      "what": f"A bullet the model fired {k['dir']} during this answer destroyed {name} ({k['level']}) "
                              f"{k['frames_to_kill']} frames later ({k['frames_to_kill'] / 60:.2f} s). {where} "
                              f"It was hit at row {hit['y'] / 8:.1f}, col {hit['x'] / 8:.1f}.",
                      "answer": ans, "plan": d.get("plan") or "", "text": text, "run": g["log"]})
        key[str(n)] = {"label": kind, "player": player, "map": k["map"], "variation": k["variation"], "turn": k["fired_turn"],
                       "kill_index": k["i"], "letter": letter}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "key.json").write_text(json.dumps(key, indent=1) + "\n")
    e = html.escape
    body = []
    for c in cards:
        body.append(f"""<section class="card" id="c{c['n']}">
<h2>Kill {c['n']} of {len(cards)} <span>{e(c['title'])}</span></h2>
<p class="what">{e(c['what'])}</p>
<p><b>The model's answer:</b> {e(c['answer'])}</p>
<p><b>Its plan:</b> {e(c['plan'])}</p>
<details open><summary>The text the model read at the start of this answer</summary><pre>{e(c['first'])}\n\n{e(c['text'])}</pre></details>
<p class="view">To watch it: open the replay viewer at <code>http://localhost:5174/?run={e(c['run'])}</code> and step to turn {e(c['title'].rsplit(' ', 1)[1])}.</p>
<fieldset><legend>Did the hints point the model to this shot?</legend>
<label><input type="radio" name="q{c['n']}" value="yes"> Yes</label>
<label><input type="radio" name="q{c['n']}" value="no"> No</label>
<label><input type="radio" name="q{c['n']}" value="unsure"> Can't tell</label>
<input type="text" name="note{c['n']}" placeholder="note (optional)">
</fieldset></section>""")
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Kill check</title><style>
:root{{--bg:#f7f5f0;--fg:#1c1b19;--mut:#5f5b53;--card:#fff;--line:#d9d4c8;--acc:#1f5fa8}}
@media (prefers-color-scheme:dark){{:root{{--bg:#16171a;--fg:#ecebe6;--mut:#a5a299;--card:#1f2125;--line:#34373d;--acc:#7fb2ea}}}}
body{{background:var(--bg);color:var(--fg);font:17px/1.5 Georgia,serif;margin:0;padding:16px}}
main{{max-width:920px;margin:0 auto}} h1{{font-size:26px;margin:.2em 0}} h2{{font-size:19px;margin:0 0 .4em}} h2 span{{color:var(--mut);font-weight:normal;font-size:16px;margin-left:.5em}}
.card,.intro{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin:16px 0}}
pre{{font:12.5px/1.35 ui-monospace,Menlo,monospace;overflow-x:auto;background:var(--bg);border:1px solid var(--line);border-radius:6px;padding:10px;white-space:pre}}
.what{{font-size:18px}} .view{{color:var(--mut);font-size:14px}} code{{font:12.5px ui-monospace,Menlo,monospace;word-break:break-all}}
fieldset{{border:2px solid var(--acc);border-radius:8px;padding:10px 14px}} legend{{font-weight:bold;padding:0 6px}}
label{{margin-right:22px;font-size:18px;cursor:pointer}} input[type=text]{{width:100%;margin-top:10px;font:15px Georgia,serif;padding:6px;box-sizing:border-box}}
#bar{{position:sticky;top:0;background:var(--bg);padding:8px 0;border-bottom:1px solid var(--line);z-index:2}}
button{{font:16px Georgia,serif;padding:8px 14px;border-radius:8px;border:1px solid var(--acc);background:var(--acc);color:#fff;cursor:pointer;margin-right:8px}}
textarea{{width:100%;height:120px;font:12.5px ui-monospace,Menlo,monospace;box-sizing:border-box}} summary{{cursor:pointer;color:var(--mut)}}
</style></head><body><main>
<h1>Kill check: 30 kills, one question each</h1>
<div class="intro">
<p><b>What this is.</b> For each kill below you see what the model read, what it answered, and what its bullet did. The question is always the same: <b>did the hints point the model to this shot?</b></p>
<p><b>Answer Yes</b> if the text named that enemy as what a bullet would hit in the direction the model fired (see LINES OF FIRE), or listed the shooting spot the model then drove to for that enemy (see WHERE TO SHOOT FROM).</p>
<p><b>Answer No</b> if the text did not offer that shot: the model lined it up some other way, or fired where the enemy was going to be.</p>
<p>My own label for each kill is not on this page. A tank is two cells wide. About one or two minutes a kill. When you are done, press <b>Save my answers</b> and send me the file, or copy the text from the box and paste it into the chat.</p>
</div>
<div id="bar"><span id="count">0 of {len(cards)} answered</span> &nbsp; <button id="save">Save my answers</button><button id="show">Show as text</button></div>
{''.join(body)}
<div class="intro"><p><b>Your answers as text</b> (copy this into the chat if saving a file does not work):</p><textarea id="out" readonly></textarea></div>
</main><script>
const N={len(cards)};const KEY='killcheck-v1';
function collect(){{const a={{}};for(let i=1;i<=N;i++){{const r=document.querySelector('input[name=q'+i+']:checked');const t=document.querySelector('input[name=note'+i+']');a[i]={{answer:r?r.value:null,note:t.value||''}};}}return a;}}
function refresh(){{const a=collect();let n=0;for(const k in a)if(a[k].answer)n++;document.getElementById('count').textContent=n+' of '+N+' answered';document.getElementById('out').value=JSON.stringify(a);try{{localStorage.setItem(KEY,JSON.stringify(a));}}catch(e){{}}}}
try{{const s=JSON.parse(localStorage.getItem(KEY)||'null');if(s)for(const k in s){{if(s[k].answer){{const r=document.querySelector('input[name=q'+k+'][value='+s[k].answer+']');if(r)r.checked=true;}}const t=document.querySelector('input[name=note'+k+']');if(t)t.value=s[k].note||'';}}}}catch(e){{}}
document.addEventListener('change',refresh);document.addEventListener('input',refresh);refresh();
document.getElementById('show').onclick=()=>{{refresh();document.getElementById('out').scrollIntoView();document.getElementById('out').select();}};
document.getElementById('save').onclick=()=>{{refresh();const b=new Blob([JSON.stringify(collect(),null,1)],{{type:'application/json'}});const u=URL.createObjectURL(b);const l=document.createElement('a');l.href=u;l.download='kill-check-answers.json';document.body.appendChild(l);l.click();l.remove();URL.revokeObjectURL(u);}};
</script></body></html>"""
    (OUT / "check.html").write_text(page)
    print(len(cards), "cards;", {k: len(v) for k, v in pool.items()}, "kills to draw from;", (OUT / "check.html").stat().st_size, "bytes")


if __name__ == "__main__":
    main(sys.argv[1])
