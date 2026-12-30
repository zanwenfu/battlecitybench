"""Kills and lost lives under the rule changes against each model's own classic games on the same maps, sorted as in
sections 13 and 15 (free; reads turn tables and the kill and death replays; exploratory, 11 Nov 2026).

    python3 -I results/2026-11-10-moments/tools/rules_compare.py RULE_TABLES RULE_OUT CLASSIC_TABLES OUTFILE [6|6-8]

RULE_TABLES holds turns_<Model>-<rule>.jsonl.gz (rules_prepare.py), RULE_OUT kill_frames_<Model>-<rule>.jsonl
(kill_frames.py) and death_whatif_<Model>-<rule>.jsonl (rules_deaths.py); CLASSIC_TABLES the base games' tables
(turn_table.py), whose kill and death replays are this folder's outputs/. Rules: am = limited bullets (prompt
1.2-ammo2, 35 maps), st2 = standing still, count only (1.2-still2, the 12 core maps), st = standing still with the
warning (1.2-still), st+st2 = both standing-still versions together (two games a map). The classic games are the same
model's base games on the same maps, variation 6 (the rule games' variation; default) or variations 6-8 ('6-8').
Kills: kill_report.classify. Lost lives: death_report.classify; a life the standing-still rule took is counted apart, and
so is one whose stand-in (stay) was itself destroyed by that rule (the stand-in then says nothing about the bullets).
Also from the tables: answers that fire, split into shots in place at an enemy LINES OF FIRE showed, shots in place at
a line where it showed none ('empty-line shots': shooting ahead, at bricks or at nothing) and drives that fire; the
shooting-ahead moments of section 10 (ahead_moments.ahead) and how often the answer fired ahead; answers that stay. Rates per 1,000 answers (or per 100 firing answers);
intervals 95%, maps resampled (2,000 draws, seed 5), paired: the rule games and the classic games of the drawn maps.
"""
import gzip
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import death_report as DR  # noqa: E402
import kill_report as KR  # noqa: E402
from ahead_moments import ahead, face_after  # noqa: E402

CLASSIC_OUT = Path(__file__).resolve().parents[1] / "outputs"
MODELS = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM", "Jev"]
RULES = {"am": ["am"], "st2": ["st2"], "st": ["st"], "st+st2": ["st", "st2"]}
DIRS = ("up", "down", "left", "right")
BEYOND = ["own line", "led", "at a spawn"]
EASY = ["shown", "offered"]


def units_for(tabledir, label, outdir, variations=None):
    """(map, variation) -> Counter of everything counted in that game."""
    rows, per_game = KR.table(tabledir, label)
    u = {k: Counter(answers=n, games=1) for k, n in per_game.items() if variations is None or k[1] in variations}
    for (mp, var, _), r in rows.items():
        if (mp, var) not in u or not r.get("me"):
            continue
        c = u[(mp, var)]
        mv, cells, tf, fire = r["a"]
        in_place = mv == "stop" or (mv or "").startswith("face_")
        c["stays"] += in_place
        if fire:
            c["fire"] += 1
            fa = face_after(r["a"], r["me"])
            line = r["lof"].get(fa) if fa else None
            c["empty-line shot"] += in_place and not (line and line[0] == "enemy")
            c["shot at a shown enemy"] += in_place and bool(line and line[0] == "enemy")
            c["drive and fire"] += not in_place
        if r["me"][4] == "ready" and not any(v[0] == "enemy" for v in r["lof"].values()):
            opts = {d for d in DIRS if ahead(r, d)}
            if opts:
                c["ahead moments"] += 1
                c["fired ahead"] += bool(fire and in_place and face_after(r["a"], r["me"]) in opts)
    for k in map(json.loads, open(Path(outdir) / f"kill_frames_{label}.jsonl")):
        key = (k["map"], k["variation"])
        if key not in u:
            continue
        row = rows.get((k["map"], k["variation"], k.get("fired_turn")))
        kind, letter = KR.classify(k, row)
        c = u[key]
        c["kills"] += 1
        c["k:" + kind] += 1
        if kind in ("own line", "led") and row:
            letter = letter or KR.letter_at(row, k.get("target_at_start"))
            c["k:named"] += bool(letter and re.search(rf"\b{letter}\b", row.get("plan") or ""))
            c["k:own or led"] += 1
    for d in map(json.loads, open(Path(outdir) / f"death_whatif_{label}.jsonl")):
        key = (d["map"], d["variation"])
        if key not in u:
            continue
        c = u[key]
        c["lives"] += 1
        if not d["check"]:
            c["d:failed check"] += 1
            continue
        if d["real"].get("by_rule"):
            c["d:lost to the rule"] += 1
            continue
        row = rows.get((d["map"], d["variation"], d["turn"]))
        prev = rows.get((d["map"], d["variation"], d["turn"] - 1))
        kind, why, attack = DR.classify(d, row, prev)
        if d["stay"].get("by_rule") or (d.get("stay_prev") or {}).get("by_rule"):
            kind = "stand-in hit the rule"
        c["d:" + kind] += 1
        c["d:" + why] += 1
        c["d:attack"] += attack
    return u


def total(us, keys):
    return sum(u[k] for u in us for k in keys)


def ratio(us, num, den, scale):
    d = total(us, den)
    return scale * total(us, num) / d if d else float("nan")


def paired(rule_by_map, classic_by_map, num, den, scale, draws=2000, seed=5):
    maps = sorted(set(rule_by_map) & set(classic_by_map))
    a = ratio([u for m in maps for u in rule_by_map[m]], num, den, scale)
    b = ratio([u for m in maps for u in classic_by_map[m]], num, den, scale)
    rnd = random.Random(seed)
    diffs = []
    for _ in range(draws):
        pick = [maps[rnd.randrange(len(maps))] for _ in maps]
        x = ratio([u for m in pick for u in rule_by_map[m]], num, den, scale)
        y = ratio([u for m in pick for u in classic_by_map[m]], num, den, scale)
        if x == x and y == y:
            diffs.append(x - y)
    diffs.sort()
    lo, hi = (diffs[int(0.025 * len(diffs))], diffs[int(0.975 * len(diffs)) - 1]) if diffs else (float("nan"),) * 2
    return b, a, lo, hi


KILLS = [("all kills", ["kills"], ["answers"], 1000), ("from the text (shown + offered)", ["k:" + k for k in EASY], ["answers"], 1000),
         ("beyond the text (own line + led + spawn)", ["k:" + k for k in BEYOND], ["answers"], 1000),
         ("  own line", ["k:own line"], ["answers"], 1000), ("  led", ["k:led"], ["answers"], 1000),
         ("  at a spawn", ["k:at a spawn"], ["answers"], 1000),
         ("share of kills beyond the text, %", ["k:" + k for k in BEYOND], ["kills"], 100),
         ("own line + led whose plan names the target, %", ["k:named"], ["k:own or led"], 100)]
SHOTS = [("answers that fire", ["fire"], ["answers"], 1000),
         ("kills from the text per 100 firing answers", ["k:" + k for k in EASY], ["fire"], 100),
         ("kills beyond the text per 100 firing answers", ["k:" + k for k in BEYOND], ["fire"], 100),
         ("in place at an enemy LINES OF FIRE showed, % of firing answers", ["shot at a shown enemy"], ["fire"], 100),
         ("empty-line shots (in place, no enemy shown that way), % of firing answers", ["empty-line shot"], ["fire"], 100),
         ("drive and fire, % of firing answers", ["drive and fire"], ["fire"], 100),
         ("shooting-ahead moments", ["ahead moments"], ["answers"], 1000),
         ("  fired ahead, % of those moments", ["fired ahead"], ["ahead moments"], 100),
         ("answers that stay (no drive)", ["stays"], ["answers"], 1000)]
WHY = DR.WHY
DEATHS = [("lives lost", ["lives"], ["answers"], 1000),
          ("  warned (drove into a named line, named as facing you)", ["d:" + w for w in WHY[:2]], ["answers"], 1000),
          ("  foreseeable, not named", ["d:" + WHY[2]], ["answers"], 1000),
          ("  not foreseeable (turned, appeared, killer not found)", ["d:" + w for w in WHY[3:]], ["answers"], 1000),
          ("  of which head-on attacks", ["d:attack"], ["answers"], 1000),
          ("  moved in (standing still would have saved it)", ["d:moved in"], ["answers"], 1000),
          ("  put there (by the answer before)", ["d:put there"], ["answers"], 1000),
          ("  stood (standing still loses it too)", ["d:stood"], ["answers"], 1000),
          ("  stand-in destroyed by the standing-still rule", ["d:stand-in hit the rule"], ["answers"], 1000),
          ("  lost to the standing-still rule", ["d:lost to the rule"], ["answers"], 1000)]


def main(rule_tables, rule_out, classic_tables, outfile, variations="6"):
    cvars = {6} if variations == "6" else {6, 7, 8}
    L = []
    say = L.append
    say("Kills and lost lives under the rule changes, against the same model's classic games on the same maps")
    say(f"(rules_compare.py; classic variations {sorted(cvars)}). Each cell: classic -> rule (difference; 95% interval,")
    say("maps resampled, paired). Per 1,000 answers unless the measure says otherwise.")
    classic = {}
    for m in MODELS:
        played = any((Path(rule_tables) / f"turns_{m}-{p}.jsonl.gz").exists() for p in ("am", "st", "st2"))
        if played and (Path(classic_tables) / f"turns_{m}.jsonl.gz").exists():
            classic[m] = units_for(classic_tables, m, CLASSIC_OUT, cvars)
    for rule, parts in RULES.items():
        have = [m for m in MODELS if m in classic and all((Path(rule_tables) / f"turns_{m}-{p}.jsonl.gz").exists() for p in parts)]
        if not have:
            continue
        say("")
        say("=" * 118)
        say(f"Rule {rule}")
        rule_units, check = {}, Counter()
        for m in have:
            by_map = defaultdict(list)
            for p in parts:
                for line in gzip.open(Path(rule_tables) / f"turns_{m}-{p}.jsonl.gz", "rt"):
                    h = json.loads(line)
                    if h["type"] == "game":
                        check["games"] += 1
                        check["text differs"] += h.get("rebuilt_differs", 0)
                for (mp, _), u in units_for(rule_tables, f"{m}-{p}", rule_out).items():
                    by_map[mp].append(u)
            rule_units[m] = by_map
        say(f"{check['games']} rule games; turns whose logged text differs from the rebuild: {check['text differs']}"
            + ("  <-- CHECK" if check["text differs"] else ""))
        say(f"{'model':8}{'games':>7}{'answers':>9}  (rule; classic on the same maps)")
        for m in have:
            cbm = defaultdict(list)
            for (mp, _), u in classic[m].items():
                if mp in rule_units[m]:
                    cbm[mp].append(u)
            ru = [u for us in rule_units[m].values() for u in us]
            cu = [u for us in cbm.values() for u in us]
            say(f"{m:8}{total(ru, ['games']):>7}{total(ru, ['answers']):>9}  ({total(cu, ['games'])} games, "
                f"{total(cu, ['answers'])} answers; failed death checks: rule {total(ru, ['d:failed check'])}, "
                f"classic {total(cu, ['d:failed check'])})")
        for title, block in (("Kills", KILLS), ("Shots", SHOTS), ("Lost lives", DEATHS)):
            say("")
            say(f"{title}:")
            for name, num, den, scale in block:
                say(f"  {name}")
                for m in have:
                    cbm = defaultdict(list)
                    for (mp, _), u in classic[m].items():
                        if mp in rule_units[m]:
                            cbm[mp].append(u)
                    b, a, lo, hi = paired(rule_units[m], cbm, num, den, scale)
                    say(f"    {m:8}{b:7.1f} -> {a:6.1f}  ({a - b:+6.1f}; {lo:+6.1f} to {hi:+6.1f})")
    Path(outfile).write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(*sys.argv[1:6])
