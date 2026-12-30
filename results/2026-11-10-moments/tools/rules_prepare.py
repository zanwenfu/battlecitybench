"""The rule-change games, made ready for the moment tools (free; no model; exploratory, 11 Nov 2026).

    python -I results/2026-11-10-moments/tools/rules_prepare.py WORKERS LOGROOT TABLEDIR RULE [RULE ...] [--only SPEC]
        RULE: am (limited bullets), st (standing still, with the warning), st2 (standing still, count only)
        --only Opus:10,Sol:1   only these models' games on these maps (a test)

The games, exactly as the tables of their folders count them (each (model, map) once, every one checked):
  am   prompt 1.2-ammo2 (30 bullets, one an answer), variation 6, all 35 maps for all seven models (245 games):
       the 12 core maps from results/2026-11-08-limited-bullets/logs-paid-once/ (as tools/paid_summary.py reads them),
       the 23 other maps from results/2026-11-08-final-runs/logs/final-results.tar.xz (six models; final_b.py) and,
       for Opus, results/2026-11-09-full-package/logs/full-results.tar.xz (opus_bullets.py).
  st   prompt 1.2-still (3 s, the turn line counts down), the 12 core maps, variation 6, seven models (84 games):
       results/2026-11-08-new-rules-2/logs/still-results.tar.xz (still_summary.py).
  st2  prompt 1.2-still2 (the count only), the same 84 settings: still2-results.tar.xz.
Each game is written to LOGROOT/<Model>-<rule>/, then replayed exactly with its own rule settings (replay._reset passes
ammo, fire_once and still_limit from the log's config), every turn checked against the logged state after it, the final
result against the summary's. The turn table TABLEDIR/turns_<Model>-<rule>.jsonl.gz is turn_table.py's format, parsed
from the turn text the model was shown (logged), like the base games' tables. As a check of the text, the turn text is
also rebuilt at every turn with the harness's render_turn from the replayed state (the rule lines come from the state:
bullets left, standing-still count; still_warning off for 1.2-still2) and compared with the logged text up to YOUR LAST
TURNS (the rebuild has no memory); the game row counts the turns that differ ('rebuilt_differs') and keeps the first.
"""
import gzip
import json
import sys
import tarfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from turn_table import ice_cells, make_row  # noqa: E402

R = ROOT / "results"
NAMES = {"claude-opus-5-5": "Opus", "global.openai.gpt-6.1-sol": "Sol", "claude-sonnet-5-5": "Sonnet",
         "claude-haiku-5-5": "Haiku", "global.openai.gpt-6-luna": "Luna", "zai.glm-5": "GLM", "jev-1.14.0": "Jev"}
MODELS = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM", "Jev"]
CORE = (1, 10, 12, 13, 15, 17, 20, 25, 28, 29, 30, 34)
# rule -> (prompt version, sources: (folder of loose logs | archive, member-name filter), maps)
RULES = {
    "am": ("1.2-ammo2", [(R / "2026-11-08-limited-bullets/logs-paid-once", None),
                         (R / "2026-11-08-final-runs/logs/final-results.tar.xz", "-am_"),
                         (R / "2026-11-09-full-package/logs/full-results.tar.xz", "-opus-am_")], tuple(range(1, 36))),
    "st": ("1.2-still", [(R / "2026-11-08-new-rules-2/logs/still-results.tar.xz", None)], CORE),
    "st2": ("1.2-still2", [(R / "2026-11-08-new-rules-2/logs/still2-results.tar.xz", None)], CORE),
}
DONE = ("won", "dead", "eagle", "ammo", "timeout")


def texts(src, filt):
    if src.is_dir():
        for p in sorted(src.glob("*.jsonl")):
            if not p.name.startswith("._"):
                yield p.name, p.read_text()
        return
    with tarfile.open(src) as tar:
        for m in tar:
            name = m.name.rsplit("/", 1)[-1]
            if m.isfile() and name.endswith(".jsonl") and not name.startswith("._") and (filt is None or filt in name):
                yield name, tar.extractfile(m).read().decode()


def pick(rule, only=None):
    """(model, map) -> (log name, text): the rule's games, each checked."""
    version, sources, maps = RULES[rule]
    out = {}
    for src, filt in sources:
        for name, text in texts(src, filt):
            lines = text.strip().splitlines()
            c, s = json.loads(lines[0]), json.loads(lines[-1])
            if c.get("prompt_version") != version:
                continue
            key = (NAMES[c["model"]], int(c["stage"]))
            if only is not None and key not in only:
                continue
            assert c.get("mode") == "turn" and int(c["seed"]) == 6 and key[1] in maps, (name, c.get("mode"), c["seed"])
            if rule == "am":
                assert c.get("ammo") == 30 and c.get("fire_once") is True, name
            else:
                assert c.get("still_limit") == 180 and not c.get("ammo"), name
            assert s.get("type") == "summary" and s.get("result") in DONE, (name, s.get("result"))
            assert key not in out, (key, name, out.get(key, ("",))[0])
            out[key] = (name, text)
    if only is None:
        assert len(out) == len(MODELS) * len(maps), (rule, len(out))
    return out


def cut(p):
    return p.split("\nYOUR LAST TURNS:", 1)[0]


def table_job(path):
    from battle_city_bench import BattleCityEnv
    from battle_city_bench.llm.prompt import Labels, Memory, render_turn
    from battle_city_bench.llm.replay import _reset
    from battle_city_bench.llm.seats import same_state, state_of
    recs = [json.loads(line) for line in open(path)]
    cfg, turns = recs[0], [r for r in recs if r["type"] == "turn"]
    summ = next((r for r in recs if r["type"] == "summary"), {})
    stage, seed = int(cfg["stage"]), int(cfg["seed"])
    warn = cfg.get("prompt_version") != "1.2-still2"
    rows, differs, first, ice, end = [], 0, None, set(), None
    with BattleCityEnv() as env:
        obs = _reset(env, cfg, cfg["decision_ticks"])
        labels = Labels()
        deaths = 0
        for j, t in enumerate(turns):
            if end is not None:
                raise RuntimeError(f"{Path(path).name}: the replay ended ({end}) before turn {t['turn']}")
            p = t.get("prompt") or ""
            again = render_turn(obs, t["turn"], Memory(), labels, cfg["decision_ticks"], cfg["max_seconds"],
                                cfg.get("assist", True), deaths=deaths, still_warning=warn)
            if p:
                if cut(again) != cut(p):
                    differs += 1
                    if first is None:
                        a, b = cut(p).split("\n"), cut(again).split("\n")
                        k = next((i for i in range(min(len(a), len(b))) if a[i] != b[i]), min(len(a), len(b)))
                        first = {"turn": t["turn"], "logged": a[k] if k < len(a) else None,
                                 "rebuilt": b[k] if k < len(b) else None}
                if stage in (17, 24, 28, 32) or ":" in p.split("MAP (", 1)[-1][:2000]:
                    ice |= ice_cells(p)
                rows.append(make_row(t, p))
            obs, _, term, trunc, info = env.step(t["action"])
            deaths += info["events"][0]["deaths"]
            if "after" in t and not (term or trunc) and not same_state(t["after"], state_of(obs)):
                raise RuntimeError(f"{Path(path).name} turn {t['turn']}: replay out of step with the log")
            if term or trunc:
                end = info.get("result")
    if end != summ.get("result"):
        raise RuntimeError(f"{Path(path).name}: replay ended {end}, the log says {summ.get('result')}")
    head = {"type": "game", "player": None, "map": stage, "variation": seed, "result": summ.get("result"),
            "won": summ.get("won"), "kills": summ.get("kills"), "deaths": summ.get("deaths"),
            "game_seconds": summ.get("game_seconds"), "turns": len(turns), "ice": sorted(ice),
            "prompt_version": cfg.get("prompt_version"), "bullets_left": summ.get("bullets_left"),
            "still_deaths": summ.get("still_deaths"), "rebuilt_differs": differs, "first_difference": first,
            "replayed": True}
    return head, rows


def main(workers, logroot, tabledir, rules, only):
    for rule in rules:
        games = pick(rule, only)
        Path(tabledir).mkdir(parents=True, exist_ok=True)
        for model in MODELS:
            mine = {k: v for k, v in games.items() if k[0] == model}
            if not mine:
                continue
            name = f"{model}-{rule}"
            d = Path(logroot) / name
            d.mkdir(parents=True, exist_ok=True)
            for log, text in mine.values():
                (d / log).write_text(text)
            paths = sorted(d / log for log, _ in mine.values())
            n = differs = 0
            with ProcessPoolExecutor(max_workers=workers) as pool, \
                    gzip.open(Path(tabledir) / f"turns_{name}.jsonl.gz", "wt") as out:
                for head, rows in pool.map(table_job, paths):
                    head["player"] = name
                    differs += head["rebuilt_differs"]
                    out.write(json.dumps(head) + "\n")
                    for row in rows:
                        out.write(json.dumps(row, separators=(",", ":")) + "\n")
                        n += 1
            print(name, len(paths), "games replayed exactly,", n, "answers;", differs,
                  "turn texts differ from the rebuild", flush=True)


if __name__ == "__main__":
    args = sys.argv[1:]
    only = None
    if "--only" in args:
        i = args.index("--only")
        only = set()
        for spec in args[i + 1].split(","):
            who, mp = spec.split(":")
            only.add((who, int(mp)))
        args = args[:i] + args[i + 2:]
    main(int(args[0]), args[1], args[2], args[3:], only)
