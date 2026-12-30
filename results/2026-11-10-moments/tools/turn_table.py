"""One row per answer, for every base game: what the turn text showed and what the player did (free; reads the archived
base-game logs; exploratory, 11 Nov 2026).

    nice -n 10 python3 -I results/2026-11-10-moments/tools/turn_table.py OUTDIR PLAYER [PLAYER ...]     # repo root

Writes OUTDIR/turns_<PLAYER>.jsonl.gz: a 'game' row per game (map, variation, result, kills, deaths, ice cells), then a
'turn' row per answer given while the player's tank was on the field (turn text present). Everything is parsed from the
turn text the model saw, the answer it gave and the logged outcome; nothing is replayed. The table is derived and can be
rebuilt from the logs at any time, so it is kept out of the repository (see README).
Fields of a turn row:
  t turn, gt game time (s); me: r c face stars gun ('ready' | 'busy' | 'reload') shield (turns) lives;
  st: killed on_field appearing to_come carriers (k of 'the k-th of them') frozen; open: open sides of the eagle's wall;
  rn: RIGHT NOW items (first 90 characters each); lof: dir -> [kind, cells, enemy letter or None];
  drv: dir -> [free cells, cells before an enemy's line or None, that enemy]; spots: [letter, type, way, cells, axis,
  value, face, faced, rest]; dng: [letter, type, hp, cells, lined (True/False/None: shot back would not hit), options, gun can't fire, its bullet already on the way];
  en: letter -> [type, hp, r, c, face, carries]; app: enemies appearing [r, c]; bl: [owner, r, c, dir]; pu: [type, r, c, route or None];
  a: the answer (move, cells, then_face, fire); act: the engine action; out: outcome text; rw: reward; died: the
  player's tank destroyed during the answer; kills: enemies destroyed; pu_pts: reward minus kill points (500 = a
  power-up taken); after: p1 position after (px) or None; plan.
"""
import gzip
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LABELS = {"Opus": "opus-v1.2", "Sol": "sol-v1.2-105", "Sonnet": "sonnet-v1.2-125", "Haiku": "haiku-v1.2-125",
          "Luna": "luna-v1.2-125", "GLM": "glm5-v1.2", "Jev": "jev-v1.2"}
F = r"([0-9.]+)"


HEADS = {"LINES OF FIRE": "\nLINES OF FIRE (", "DRIVING": "\nDRIVING (", "WHERE TO SHOOT FROM": "\nWHERE TO SHOOT FROM (",
         "DANGER:": "\nDANGER:", "ENEMIES ON THE FIELD:": "\nENEMIES ON THE FIELD:", "BULLETS:": "\nBULLETS:",
         "POWER-UPS:": "\nPOWER-UPS:"}


def block(p, head):
    """The lines of a section, found by its heading at the start of a line (the same words appear in RIGHT NOW)."""
    head = HEADS.get(head, head)
    if head not in p:
        return []
    return [ln for ln in p.split(head, 1)[1].split("\n\n", 1)[0].split("\n")[1:] if ln.strip()]


def num(s):
    return float(s) if s is not None else None


YOU = re.compile(r"^YOU \(P1\): row " + F + ", col " + F + r", facing (\w+) - (\d+) stars? - (.*?) - spare lives (\d+)", re.M)
SPOT = re.compile(r"^\s+Enemy ([A-Z]\w*) \((\w+),.*?\): drive (up|down|left|right) " + F +
                  r" cells to (row|col) " + F + r", then face (up|down|left|right)(.*)$")
TURN_SPOT = re.compile(r"^\s+Enemy ([A-Z]\w*) \((\w+),.*?\): (?:just )?(?:turn to )?face (up|down|left|right)(.*)$")
EN = re.compile(r"^\s+([A-Z]\w*): (\w+), (\d+) hp, row " + F + ", col " + F + r", facing (\w+)(.*)$")
DNG = re.compile(r"^\s+Enemy ([A-Z]\w*) is facing you with a clear shot, " + F + r" cells away \((\w+), (\d+) hp\)\.(.*)$")
# The same enemy when its bullet is already on the way (DANGER lists the bullet above it): no type in the line.
DNG2 = re.compile(r"^\s+Enemy ([A-Z]\w*) is facing you with a clear shot, " + F + r" cells away\. (.*)$")
LOF = re.compile(r"^\s+(up|down|left|right)\s+-> (.*)$")
DRV = re.compile(r"^\s+(up|down|left|right)\s+-> (?:blocked right in front of you|" + F + r" cells free)(.*)$")
BUL = re.compile(r"^\s+(your bullet|an earlier bullet|enemy ([A-Z]\w*)'s bullet|an enemy's bullet) at row " + F + ", col " + F + r", flying (\w+)")
PU = re.compile(r"^\s+(\w+) at row " + F + ", col " + F + r" \(")
KILLPTS = re.compile(r"destroyed \d+ enem(?:y|ies) \(\+(\d+) points\)")


def parse(p):
    row = {}
    m = re.search(r"^TURN (\d+) - game time " + F + " s", p, re.M)
    row["gt"] = num(m[2]) if m else None
    y = YOU.search(p)
    if y:
        mid = y[5]
        gun = "ready" if "gun ready" in mid else "busy" if "can't fire" in mid else "reload" if "reloading" in mid else mid[:20]
        sh = re.search(r"shield for " + F + " turns?", mid)
        row["me"] = [num(y[1]), num(y[2]), y[3], int(y[4]), gun, num(sh[1]) if sh else 0.0, int(y[6])]
    else:
        row["me"] = None  # destroyed, or reappearing (spawn animation)
    st = {}
    m = re.search(r"Enemy tanks: (\d+) of 20 destroyed.*?; (\d+) on the field(?: and (\d+) appearing)?; (\d+) still to come", p)
    if m:
        st = {"killed": int(m[1]), "on_field": int(m[2]), "appearing": int(m[3] or 0), "to_come": int(m[4])}
    m = re.search(r"Still to come with a power-up: (.*)$", p, re.M)
    st["carriers"] = [int(k) for k in re.findall(r"the (\d+)(?:st|nd|rd|th) of them", m[1])] if m else []
    st["frozen"] = "ALL ENEMIES ARE FROZEN" in p
    row["st"] = st
    m = re.search(r"^EAGLE: .*?Its wall: (.*)$", p, re.M)
    row["open"] = re.findall(r"(top|left|right|bottom) OPEN", m[1]) if m else []
    rn = p.split("RIGHT NOW", 1)[1].split("\n\n", 1)[0] if "RIGHT NOW" in p else ""
    row["rn"] = [ln.strip()[2:92] for ln in rn.split("\n") if ln.strip().startswith("- ")]
    lof = {}
    for ln in block(p, "LINES OF FIRE"):
        m = LOF.match(ln)
        if m:
            what = m[2]
            e = re.match(r"enemy ([A-Z]\w*)", what)
            d = re.search(r" at " + F + " cells", what)
            kind = ("enemy" if e else "eagle" if "EAGLE" in what else "teammate" if "TEAMMATE" in what.upper() else
                    re.split(r" at | \(", what)[0].replace("the ", "").strip())
            lof[m[1]] = [kind, num(d[1]) if d else None, e[1] if e else None, "clear shot" in what]
    row["lof"] = lof
    drv = {}
    for ln in block(p, "DRIVING"):
        m = DRV.match(ln)
        if m:
            d = re.search(r"DANGER after " + F + r" cells: enemy ([A-Z]\w*)'s line", m[3] or "")
            drv[m[1]] = [num(m[2]) if m[2] else 0.0, num(d[1]) if d else None, d[2] if d else None]
    row["drv"] = drv
    spots = []
    for ln in block(p, "WHERE TO SHOOT FROM"):
        m = SPOT.match(ln)
        if m:
            spots.append([m[1], m[2], m[3], num(m[4]), m[5], num(m[6]), m[7], "It faces that spot" in ln, m[8][:160]])
            continue
        m = TURN_SPOT.match(ln)
        if m:
            spots.append([m[1], m[2], None, 0.0, None, None, m[3], "It faces that spot" in ln, m[4][:160]])
    row["spots"] = spots
    dng = []
    en_types = {m[1]: [m[2], int(m[3])] for m in (EN.match(ln) for ln in block(p, "ENEMIES ON THE FIELD:")) if m}
    dl = block(p, "DANGER:")
    for i, ln in enumerate(dl):
        m = DNG.match(ln)
        m2 = None if m else DNG2.match(ln)
        if m2:
            info = en_types.get(m2[1], ["?", 0])
            m = [ln, m2[1], m2[2], info[0], str(info[1]), " (bullet already on the way) " + m2[3]]
        if m:
            rest = m[5]
            lined = True if "Exactly lined up" in rest else False if "Not exactly lined up" in rest else None
            opts = []
            for o in dl[i + 1:]:
                om = re.match(r"^\s+(Safest|Or|Only way): (shoot it|move (up|down|left|right))", o)
                if not om:
                    if o.startswith("    "):
                        continue
                    break
                opts.append("shoot" if om[2] == "shoot it" else om[3])
            dng.append([m[1], m[3], int(m[4]), num(m[2]), lined, opts, "can't shoot it first" in rest or "can't fire" in rest,
                        "already on the way" in rest])
    row["dng"] = dng
    en = {}
    for ln in block(p, "ENEMIES ON THE FIELD:"):
        m = EN.match(ln)
        if m:
            en[m[1]] = [m[2], int(m[3]), num(m[4]), num(m[5]), m[6], "carries a power-up" in m[7]]
    row["en"] = en
    row["app"] = [[num(m[1]), num(m[2])] for m in (re.match(r"^\s+a new enemy is appearing at row " + F + ", col " + F, ln)
                                                   for ln in block(p, "ENEMIES ON THE FIELD:")) if m]
    bl = []
    for ln in block(p, "BULLETS:"):
        m = BUL.match(ln)
        if m:
            bl.append(["me" if m[1] == "your bullet" else (m[2] or "?"), num(m[3]), num(m[4]), m[5]])
    row["bl"] = bl
    pu = []
    for ln in block(p, "POWER-UPS:"):
        m = PU.match(ln)
        if m:
            r = re.search(r"To take it: drive (.*?) \(about", ln)
            pu.append([m[1], num(m[2]), num(m[3]), r[1] if r else None])
    row["pu"] = pu
    return row


def make_row(t, p):
    """The table row of logged turn record t, whose turn text is p."""
    row = {"type": "turn", "t": t["turn"]}
    row.update(parse(p))
    d = t.get("decision") or {}
    row["a"] = [d.get("move"), d.get("cells"), d.get("then_face"), d.get("fire")]
    row["act"] = t.get("action")
    out_text = t.get("outcome") or ""
    row["out"] = out_text[:160]
    row["rw"] = t.get("reward") or 0
    row["died"] = "YOU WERE DESTROYED" in out_text
    row["kills"] = sum(int(k) for k in re.findall(r"destroyed (\d+) enem", out_text))
    row["pu_pts"] = row["rw"] - sum(int(k) for k in KILLPTS.findall(out_text))
    row["after"] = (t.get("after") or {}).get("p1")
    row["plan"] = (d.get("plan") or "")[:300]
    return row


def ice_cells(p):
    if "MAP (" not in p:
        return set()
    out = set()
    for ln in p.split("MAP (", 1)[1].split("\n\n", 1)[0].split("\n")[3:]:
        m = re.match(r"^\s*(\d+)  (.*)$", ln)
        if m:
            out |= {(int(m[1]), c) for c, ch in enumerate(m[2]) if ch == ":"}
    return out


def main(outdir, players):
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    for player in players:
        manifest = json.loads(next((ROOT / "results").glob(f"*/sweeps/{LABELS[player]}.json")).read_text())
        n = 0
        with gzip.open(outdir / f"turns_{player}.jsonl.gz", "wt") as out:
            for g in manifest["games"]:
                stage, seed = int(g["stage"]), int(g["seed"])
                if not (1 <= stage <= 35 and 6 <= seed <= 8):
                    continue
                recs = [json.loads(l) for l in open(ROOT / "runs" / g["log"])]
                turns = [r for r in recs if r["type"] == "turn"]
                summ = next((r for r in recs if r["type"] == "summary"), {})
                ice = set()
                rows = []
                for t in turns:
                    p = t.get("prompt") or ""
                    if not p:
                        continue
                    if stage in (17, 24, 28, 32) or ":" in p.split("MAP (", 1)[-1][:2000]:
                        ice |= ice_cells(p)
                    rows.append(make_row(t, p))
                head = {"type": "game", "player": player, "map": stage, "variation": seed, "result": summ.get("result"),
                        "won": summ.get("won"), "kills": summ.get("kills"), "deaths": summ.get("deaths"),
                        "game_seconds": summ.get("game_seconds"), "turns": len(turns), "ice": sorted(ice)}
                out.write(json.dumps(head) + "\n")
                for row in rows:
                    out.write(json.dumps(row, separators=(",", ":")) + "\n")
                    n += 1
        print(player, n, "answers", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:] or list(LABELS))
