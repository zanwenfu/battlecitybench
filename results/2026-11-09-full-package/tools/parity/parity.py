"""Prompt parity check: re-play an old run log through the CURRENT runner with stand-in players that give back, turn by
turn, exactly the decisions the old log recorded, and capture every (system, user) text the runner hands to decide().
Then compare with the texts the old log recorded. Free: no model API, no keys, no network. Read-only for the repo.

    python parity.py solo   <log.jsonl | archive.tar.xz::member> <out_dir>
    python parity.py versus <...> <out_dir>
    python parity.py arena  <...> <out_dir>
"""
from __future__ import annotations

import dataclasses
import json
import os
import subprocess
import sys
import tarfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "python"))

for key in ("ANTHROPIC_API_KEY", "AWS_BEARER_TOKEN_BEDROCK", "TYPESAFE_API_KEY", "OPENAI_API_KEY", "META_API_KEY",
            "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL"):
    os.environ.pop(key, None)

from battle_city_bench.llm.claude import Decision  # noqa: E402
from battle_city_bench.llm.run import run_episode  # noqa: E402
from battle_city_bench.llm import arena as arena_mod  # noqa: E402

FIELDS = {f.name for f in dataclasses.fields(Decision)}
CONTEXT = 300
PERTURB = os.environ.get("PARITY_PERTURB")  # negative controls: "prompt" (one logged prompt changed by one character) or "setting"


def perturb_prompts(prompts: list[str]) -> list[str]:
    """Insert one character in the middle of the last logged prompt: the check must report exactly that call."""
    if PERTURB == "prompt" and prompts:
        last = prompts[-1]
        prompts = prompts[:-1] + [last[: len(last) // 2] + "#" + last[len(last) // 2:]]
    return prompts


def load(source: str) -> list[dict]:
    if "::" in source:
        archive, member = source.split("::", 1)
        with tarfile.open(archive, "r|xz") as tar:
            for m in tar:
                if m.name == member:
                    text = tar.extractfile(m).read().decode("utf-8")
                    break
            else:
                raise SystemExit(f"{member} not in {archive}")
    else:
        text = Path(source).read_text(encoding="utf-8")
    return [json.loads(line) for line in text.splitlines() if line.strip()]


class Replayer:
    """A stand-in player: returns the logged decisions in order, and records what it was shown."""

    def __init__(self, model: str, provider: str | None, decisions: list[dict], name: str) -> None:
        self.model, self.provider, self.decisions, self.name = model, provider, decisions, name
        self.calls: list[tuple[str, str]] = []
        self.unknown_keys: set[str] = set()

    def decide(self, system: str, user: str) -> Decision:
        self.calls.append((system, user))
        i = len(self.calls) - 1
        if i >= len(self.decisions):
            raise RuntimeError(f"{self.name}: asked a {i + 1}th time, but the old log has only {len(self.decisions)} decisions")
        d = self.decisions[i]
        self.unknown_keys |= set(d) - FIELDS
        return Decision(**{k: v for k, v in d.items() if k in FIELDS})


def first_diff(old: str, new: str) -> dict | None:
    if old == new:
        return None
    i = next((k for k, (a, b) in enumerate(zip(old, new)) if a != b), min(len(old), len(new)))
    lo = max(0, i - CONTEXT)
    return {"index": i, "old_len": len(old), "new_len": len(new),
            "old_context": old[lo:i + CONTEXT], "new_context": new[lo:i + CONTEXT]}


def compare_prompts(label: str, old: list[str], new: list[str]) -> dict:
    n = max(len(old), len(new))
    differing = []
    first = None
    for k in range(n):
        a = old[k] if k < len(old) else None
        b = new[k] if k < len(new) else None
        if a != b:
            differing.append(k + 1)
            if first is None:
                first = {"call": k + 1, **(first_diff(a, b) if a is not None and b is not None else
                                           {"missing": "old" if a is None else "new"})}
    return {"seat": label, "old_calls": len(old), "new_calls": len(new), "identical": not differing,
            "differing_calls": len(differing), "differing_list_head": differing[:20], "first_difference": first}


def strip(record: dict, drop: tuple[str, ...]) -> dict:
    return {k: v for k, v in record.items() if k not in drop}


def compare_records(old: list[dict], new: list[dict], kinds: tuple[str, ...], drop: tuple[str, ...]) -> dict:
    """Every non-config record of the given types, compared field by field (prompt fields dropped: compared separately)."""
    o = [r for r in old if r["type"] in kinds]
    n = [r for r in new if r["type"] in kinds]
    diffs = []
    for k, (a, b) in enumerate(zip(o, n)):
        a2, b2 = strip(a, drop), strip(b, drop)
        if "p2" in a2 and isinstance(a2["p2"], dict):
            a2["p2"] = strip(a2["p2"], drop)
        if "p2" in b2 and isinstance(b2["p2"], dict):
            b2["p2"] = strip(b2["p2"], drop)
        if a2 != b2:
            keys = sorted(x for x in set(a2) | set(b2) if a2.get(x) != b2.get(x))
            diffs.append({"index": k, "type": a["type"], "turn": a.get("turn"), "keys": keys,
                          "old": {x: a2.get(x) for x in keys}, "new": {x: b2.get(x) for x in keys}})
    return {"old_count": len(o), "new_count": len(n), "same_count": len(o) == len(n), "differing": len(diffs),
            "first_differences": diffs[:3]}


def summary_diff(old: dict, new: dict) -> dict:
    volatile = {"wall_seconds"}
    keys = sorted(k for k in set(old) | set(new) if k not in volatile and old.get(k) != new.get(k))
    return {"old_result": old.get("result"), "new_result": new.get("result"), "differing_keys": keys,
            "old": {k: old.get(k) for k in keys}, "new": {k: new.get(k) for k in keys}}


def config_diff(old: dict, new: dict) -> dict:
    keys = sorted(k for k in set(old) | set(new) if k not in ("system", "p2_system") and old.get(k) != new.get(k))
    return {k: {"old": old.get(k), "new": new.get(k)} for k in keys}


def run_solo_or_versus(kind: str, records: list[dict], out: Path) -> dict:
    cfg = records[0]
    assert cfg["type"] == "config" and cfg.get("mode", "turn") == "turn"
    turns = [r for r in records if r["type"] == "turn"]
    summary = next(r for r in records if r["type"] == "summary")
    p1 = Replayer(cfg["model"], cfg.get("provider"), [t["decision"] for t in turns], "P1")
    old_prompts = {"P1": perturb_prompts([t["prompt"] for t in turns])}
    kwargs = dict(stage=cfg["stage"], seed=cfg["seed"], decision_ticks=cfg["decision_ticks"], max_seconds=cfg["max_seconds"],
                  assist=cfg.get("assist", True), log_path=out / "new.jsonl", log_prompts=True, max_turns=None,
                  max_cost_usd=None, progress_every=0,
                  config={k: cfg[k] for k in ("options", "p2_options", "series") if k in cfg} or None)
    if kind == "versus":
        p2 = Replayer(cfg["p2"]["model"], cfg["p2"].get("provider"), [t["p2"]["decision"] for t in turns], "P2")
        old_prompts["P2"] = [t["p2"]["prompt"] for t in turns]
        kwargs.update(p2=p2, versus=True, versus_game=cfg.get("versus_game", "duel"),
                      collect_hit=cfg.get("collect_hit", "respawn"), versus_prompt=cfg["prompt_version"],
                      mirrored=bool(cfg.get("mirrored", False)), fair_pickups=bool(cfg.get("fair_pickups", False)))
        players = {"P1": p1, "P2": p2}
        if PERTURB == "setting":
            kwargs["versus_prompt"] = "versus-3"  # versus-4 without the hit times (versus-5 differs only on drives under 0.05 cells)
    else:
        pv = cfg.get("prompt_version", "1.2")
        assert cfg["players"] == ["agent"], cfg["players"]
        kwargs.update(ammo=cfg.get("ammo"), fire_once=cfg.get("fire_once") is True, still_limit=cfg.get("still_limit"),
                      powerups_hurt=cfg.get("powerups_hurt") is True, still_warning=pv != "1.2-still2",
                      nohints=pv == "1.2-nohints", turn_lookahead=bool(cfg.get("turn_lookahead")),
                      v13=pv in ("1.3", "1.3b"), eagle_hints=pv != "1.3b")
        players = {"P1": p1}
        if PERTURB == "setting":
            kwargs["fire_once"] = not kwargs["fire_once"]
    run_episode(p1, **kwargs)
    new = [json.loads(line) for line in (out / "new.jsonl").read_text().splitlines() if line.strip()]
    ncfg = new[0]
    systems = {"P1": cfg["system"], **({"P2": cfg["p2_system"]} if "p2_system" in cfg else {})}
    report = {"settings_passed": {k: v for k, v in kwargs.items() if k not in ("p2", "log_path")}}
    report["system"] = {}
    for name, player in players.items():
        seen = {s for s, _ in player.calls}
        new_sys = ncfg["system"] if name == "P1" else ncfg.get("p2_system")
        report["system"][name] = {"identical_to_logged": new_sys == systems[name],
                                  "every_call_same_system": len(seen) == 1 and next(iter(seen)) == new_sys,
                                  "first_difference": first_diff(systems[name], new_sys or "")}
    report["user_prompts"] = [compare_prompts(name, old_prompts[name], [u for _, u in player.calls])
                              for name, player in players.items()]
    report["turn_records"] = compare_records(records, new, ("turn",), ("prompt",))
    report["error_records_new"] = [r for r in new if r["type"] == "error"]
    report["summary"] = summary_diff(summary, next(r for r in new if r["type"] == "summary"))
    report["config_other_keys"] = config_diff(cfg, ncfg)
    report["unknown_decision_keys"] = sorted(set().union(*(p.unknown_keys for p in players.values())))
    return report


def run_arena(records: list[dict], out: Path) -> dict:
    cfg = records[0]
    assert cfg["type"] == "config" and cfg["mode"] == "turn" and cfg.get("arena")
    summary = next(r for r in records if r["type"] == "summary")
    n = len(cfg["seats"])
    turns = [r for r in records if r["type"] == "turn"]
    players = []
    old_prompts = {}
    for s in cfg["seats"]:
        mine = [t for t in turns if t["player"] == s["slot"]]
        players.append(Replayer(s["model"], s.get("provider"), [t["decision"] for t in mine], f"tank {s['slot'] + 1}"))
        old_prompts[f"tank {s['slot'] + 1}"] = perturb_prompts([t["prompt"] for t in mine]) if s["slot"] == 0 else [t["prompt"] for t in mine]
    game = cfg["arena_game"]
    lone_side, lone_slot = summary.get("lone_side", 0), summary.get("lone_slot", 0)
    options = arena_mod.arena_options(game, n, lone_side, cfg["arena"]["lives"], lone_slot=lone_slot)
    kwargs = dict(game=game, stage=cfg["stage"], seed=cfg["seed"], mode="turn", lone_side=lone_side, lone_slot=lone_slot,
                  decision_ticks=cfg["decision_ticks"], max_seconds=cfg["max_seconds"], lives=cfg["arena"]["lives"],
                  log_path=out / "new.jsonl", log_prompts=True, max_cost_usd=None,
                  config={k: cfg[k] for k in ("names", "seat_settings", "seat_rotation", "commit", "dry_run") if k in cfg})
    if PERTURB == "setting":
        kwargs["max_seconds"] = cfg["max_seconds"] + 1  # one second longer: the clock line and the rules change
    arena_mod.run_arena_episode(players, **kwargs)
    new = [json.loads(line) for line in (out / "new.jsonl").read_text().splitlines() if line.strip()]
    ncfg = new[0]
    report = {"settings_passed": {k: v for k, v in kwargs.items() if k != "log_path"},
              "arena_options_match_logged": options == cfg["arena"]}
    seen = {s for p in players for s, _ in p.calls}
    report["system"] = {"all": {"identical_to_logged": ncfg["system"] == cfg["system"],
                                "every_call_same_system": len(seen) == 1 and next(iter(seen)) == ncfg["system"],
                                "first_difference": first_diff(cfg["system"], ncfg["system"])}}
    report["user_prompts"] = [compare_prompts(p.name, old_prompts[p.name], [u for _, u in p.calls]) for p in players]
    report["turn_records"] = compare_records(records, new, ("turn",), ("prompt",))
    report["step_records"] = compare_records(records, new, ("step",), ())
    report["error_records_new"] = [r for r in new if r["type"] == "error"]
    report["summary"] = summary_diff(summary, next(r for r in new if r["type"] == "summary"))
    report["config_other_keys"] = config_diff(cfg, ncfg)
    report["unknown_decision_keys"] = sorted(set().union(*(p.unknown_keys for p in players)))
    return report


def main() -> None:
    kind, source, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    records = load(source)
    report = run_arena(records, out) if kind == "arena" else run_solo_or_versus(kind, records, out)
    report = {"source": source, "kind": kind, "perturb": PERTURB, "code": subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "HEAD"],
                                                                       capture_output=True, text=True).stdout.strip(), **report}
    (out / "report.json").write_text(json.dumps(report, indent=1))
    prompts_ok = all(p["identical"] for p in report["user_prompts"])
    system_ok = all(s["identical_to_logged"] and s["every_call_same_system"] for s in report["system"].values())
    same_game = (report["turn_records"]["same_count"] and report["turn_records"]["differing"] == 0
                 and report["summary"]["old_result"] == report["summary"]["new_result"]
                 and (kind != "arena" or (report["step_records"]["same_count"] and report["step_records"]["differing"] == 0)))
    print(json.dumps({"perturb": PERTURB, "source": source.split("/")[-1], "system_identical": system_ok, "user_prompts_identical": prompts_ok,
                      "calls": {p["seat"]: [p["old_calls"], p["new_calls"], p["differing_calls"]] for p in report["user_prompts"]},
                      "same_game": same_game, "result": [report["summary"]["old_result"], report["summary"]["new_result"]],
                      "summary_differing_keys": report["summary"]["differing_keys"],
                      "turn_record_diffs": report["turn_records"]["differing"],
                      "config_other_keys": sorted(report["config_other_keys"]),
                      "unknown_decision_keys": report["unknown_decision_keys"]}))


if __name__ == "__main__":
    main()
