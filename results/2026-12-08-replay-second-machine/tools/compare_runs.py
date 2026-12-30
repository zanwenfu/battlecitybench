"""Compare everything A2 produced against the pass criterion (plan section 6, criteria 1-8) and the project-rule check.
Adapted from results/2026-11-08-replay-newer/tools/compare_runs.py, keyed by the list instead of a manifest.

    python3 -I compare_runs.py --list game_list.tsv --codes code_map.tsv --pass1 P1a.jsonl[.xz] P1b... --pass2 P2
        --current CUR --laptop LAPTOP.jsonl --breaks B... --rerender rerender.json --duke-copies duke_copies.json
        --code-hashes H1 H2 H3 --out compare.md [--universe pass1]

Rows are matched by (where, source, member, role). Criteria 1-4 use the "played" rows (the code that played each
game); the 1 Nov games' "also" rows (code24) are reported beside them, never counted in their place (plan section 4).
--universe pass1 limits the list to the games pass 1 holds (the laptop dry run only).

Amendment 2:
- criterion 3 also fails on every replay with no error that compared fewer checkpoints than its log holds (in real
  time, fewer than the log's frames with a checkpoint, as the check compares one state per frame; two checkpoint
  records at one frame must agree), in either pass or on the laptop;
- a row counts only if its code is the code map's code for its game and role; any other row (another code, or a game
  not in the list) is listed under criterion 1, and its game then counts as missing;
- criterion 5 also needs both rows of each model game to have read the listed bytes.

Every run of this tool also proves it can fail: in copies of the data it plants one changed hash, one missing game,
one replay that compared a checkpoint fewer, one row made by another code and, when laptop rows exist, one laptop row
that read other bytes, and checks that each criterion finds exactly the planted problem. Exit 0 only if every
criterion passes.
"""
import argparse, collections, copy, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a2common as A  # noqa: E402

N_MODEL = 2118


def keyed(rows, what):
    out, dup = {}, []
    for r in rows:
        k = (A.gid(r), r["role"])
        if k in out:
            dup.append((what, k))
        out[k] = r
    return out, dup


def checkpoint_gap(r):
    """Why a replay with no error did not compare every checkpoint of its log, or None (criterion 3, Amendment 2)."""
    if "error" in r:
        return None
    need = r.get("checkpoint_frames") if r.get("checkpoint_frames") is not None else r.get("checkpoints_in_log")
    got = r.get("checkpoints_compared")
    if need is None or got is None:
        return "the row holds no checkpoint counts"
    if r.get("checkpoint_conflicts"):
        return f"{r['checkpoint_conflicts']} checkpoint records disagree with another record of the same frame"
    if need > got:
        return f"{got} of {need} checkpoints compared" + (" (frames, real time)" if r.get("checkpoint_frames") is not None else "")
    return None


def code_map_of(lst, cmap):
    """{(game id, role): code id} for every game of the list and every role it is replayed in."""
    return {(A.gid(r), role): cid for r in lst for role, cid in A.codes_for(r, cmap)}


def evaluate(d):
    """Criteria 1-6 and 8, the project rule and the descriptive comparisons, from the loaded data d."""
    n_model = N_MODEL if d.get("universe", "all") == "all" else None   # a dry run's list is cut: no fixed count
    lst, cmap = d["list"], d["cmap"]
    mach = [r for r in lst if r["where"] != "laptop"]
    lap = [r for r in lst if r["where"] == "laptop"]
    want = [(A.gid(r), role) for r in mach for role, _ in A.codes_for(r, cmap) if role in ("played", "also")]
    want_set = set(want)
    # A row counts only if the code map gives its code for its game and role (Amendment 2)
    code_of, wrong = code_map_of(lst, cmap), []

    def right_code(rows, what):
        keep = {}
        for k, r in rows.items():
            if code_of.get(k) != r.get("code"):
                wrong.append((what, k, f"code {r.get('code')}, the code map says {code_of.get(k)}"))
            else:
                keep[k] = r
        return keep

    p1, p2, cur = right_code(d["p1"], "pass 1"), right_code(d["p2"], "pass 2"), right_code(d["cur"], "current")
    lt = []
    for r in d["laptop"]:
        k = (A.gid(r), r["role"])
        if code_of.get(k) != r.get("code"):
            wrong.append((r.get("run"), k, f"code {r.get('code')}, the code map says {code_of.get(k)}"))
        else:
            lt.append(r)
    res = collections.OrderedDict()
    # 1. both passes hold every game and read the same bytes; the list's SHA-256 (or size) holds
    miss = [("pass 1", k) for k in want if k not in p1] + [("pass 2", k) for k in want if k not in p2]
    lap_runs = {(A.gid(r), r["run"]): r for r in lt if r["role"] == "played"}
    miss += [(run, A.gid(r)) for r in lap for run in ("laptop-1", "laptop-2") if (A.gid(r), run) not in lap_runs]
    bytes_diff = [k for k in want if k in p1 and k in p2 and p1[k].get("log_sha256") != p2[k].get("log_sha256")]
    bytes_diff += [A.gid(r) for r in lap if len({(lap_runs.get((A.gid(r), x)) or {}).get("log_sha256") for x in ("laptop-1", "laptop-2")}) != 1]
    not_listed = [k for x in (p1, p2) for k, r in x.items() if k in want_set and r.get("bytes_as_listed") is False]
    not_listed += [k for k, r in lap_runs.items() if r.get("bytes_as_listed") is False]
    res["1. every game in both passes, same bytes"] = (not miss and not bytes_diff and not not_listed and not wrong,
        f"{len(want)} replays a pass + {len(lap)} laptop files twice; missing {len(miss)}, bytes differ {len(bytes_diff)}, "
        f"not the listed bytes {len(not_listed)}, rows of another code or game (not counted) {len(wrong)}",
        miss + bytes_diff + not_listed + wrong)
    played = [k for k in want if k[1] == "played"]
    lap_played = list(lap_runs.values())
    err = [(n, k, x[k]["error"]) for n, x in (("pass 1", p1), ("pass 2", p2)) for k in played if k in x and "error" in x[k]]
    err += [(r["run"], A.gid(r), r["error"]) for r in lap_played if "error" in r]
    res["2. 0 errors"] = (not err, f"{len(err)} errors", err)
    prob = [(n, k, x[k]["problems"][:1]) for n, x in (("pass 1", p1), ("pass 2", p2)) for k in played
            if k in x and x[k].get("problems_n")]
    prob += [(r["run"], A.gid(r), r["problems"][:1]) for r in lap_played if r.get("problems_n")]
    gap = [(n, k, why) for n, x in (("pass 1", p1), ("pass 2", p2)) for k in played if k in x
           for why in [checkpoint_gap(x[k])] if why]
    gap += [(r["run"], A.gid(r), why) for r in lap_played for why in [checkpoint_gap(r)] if why]
    res["3. 0 checkpoint differences (code that played each game)"] = (not prob and not gap,
        f"{len(prob)} games with a difference; {len(gap)} replays that compared fewer checkpoints than the log holds",
        prob + gap)
    diff = [k for k in played if k in p1 and k in p2 and p1[k].get("digest") != p2[k].get("digest")]
    diff += [A.gid(r) for r in lap if len({(lap_runs.get((A.gid(r), x)) or {}).get("digest") for x in ("laptop-1", "laptop-2")}) != 1]
    res["4. 0 differences between passes"] = (not diff, f"{len(diff)} games differ", diff)
    model = [A.gid(r) for r in mach if r["where"] == "git" and "/model/" in r["kind"]]
    lcur = {A.gid(r): r for r in lt if r["role"] == "current"}
    c5 = [g for g in model if (g, "current") not in cur or g not in lcur or "digest" not in lcur[g]
          or lcur[g]["digest"] != cur[(g, "current")].get("digest")
          or lcur[g].get("bytes_as_listed") is not True or cur[(g, "current")].get("bytes_as_listed") is not True]
    res["5. laptop = run 2's current code on the 2,118 model games"] = (
        not c5 and (n_model is None or len(model) == n_model), f"{len(model)} model games"
        f"{'' if n_model is None else ' (2,118 expected)'}; {len(c5)} differ or are missing", c5)
    # 6. every family-kind pair broken, caught, and its plain replays agree
    kinds = {A.gid(r): (r["family"], r.get("kind")) for x in (p1, p2) for r in x.values() if r["where"] == "duke"}
    pairs = {(r["family"], kinds.get(A.gid(r), (None, r["kind"]))[1] if r["where"] == "duke" else r["kind"]) for r in lst}
    got = {}   # a pair may hold two broken logs (Amendment 2: its first log has no turn); every one must pass
    for b in d["breaks"]:
        got.setdefault((b["family"], b["kind"]), []).append(b)
    c6 = [p for p in sorted(pairs, key=str)
          if p not in got or not all(b.get("same_twice") and b.get("all_caught") for b in got[p])]
    alone = sum(1 for bs in got.values() for b in bs for x in b.get("breaks", []) if x.get("checkpoint_check_caught"))
    n_breaks = sum(len(b.get("breaks", [])) for bs in got.values() for b in bs)
    res["6. every broken game caught, plain replays agree"] = (not c6, f"{len(pairs)} family-kind pairs, {n_breaks} breaks; "
        f"failing or missing {len(c6)}; the checkpoint check alone caught {alone} of {n_breaks}", c6)
    rr = d["rerender"]
    res["7. re-ask prompts re-rendered byte for byte"] = (bool(rr.get("pass")), f"{rr.get('prompts_saved')} prompts "
        f"(6,135 planned), {rr.get('system_records')} system records", [r["reask"] for r in rr.get("reasks", [])
                                                                       if not (r["made"]["pass"] and r["current"]["pass"])])
    dc = d["duke_copies"]
    res["8. every Duke copy accounted for"] = (bool(dc.get("pass")), f"{dc.get('after_cut_logs')} logs after the cut + "
        f"{dc.get('archive_game_logs')} archive members; {dc.get('classes')}", [] if dc.get("pass") else ["see duke_copies.md"])
    # The project rule (reported apart): today's code verifies every listed log
    rule = [(k, (cur[k].get("error") or (cur[k].get("problems") or [""])[0] or checkpoint_gap(cur[k]))[:200]) for k in cur
            if "error" in cur[k] or cur[k].get("problems_n") or checkpoint_gap(cur[k])]
    rule += [(A.gid(r), (r.get("error") or (r.get("problems") or [""])[0] or checkpoint_gap(r))[:200]) for r in lcur.values()
             if r["where"] == "laptop" and ("error" in r or r.get("problems_n") or checkpoint_gap(r))]
    missing_cur = [A.gid(r) for r in mach if (A.gid(r), "current") not in cur] + [A.gid(r) for r in lap if A.gid(r) not in lcur]
    res["(project rule) current code verifies every log"] = (not rule and not missing_cur,
        f"{len(cur) + sum(1 for r in lcur.values() if r['where'] == 'laptop')} replays; failing {len(rule)}, missing {len(missing_cur)}",
        rule + missing_cur)
    return res


def describe(d):
    """Descriptive lines: the 1 Nov second code, the current code against pass 1, logs with no checkpoint, kinds."""
    p1, cur = d["p1"], d["cur"]
    out = []
    also = [k for k in p1 if k[1] == "also"]
    only_later = [k[0] for k in also if (k[0], "played") in p1 and ("error" in p1[(k[0], "played")] or
                  p1[(k[0], "played")].get("problems_n")) and "error" not in p1[k] and not p1[k].get("problems_n")]
    out.append(f"- 1 Nov games with code24 beside their own commit: {len(also)}; replay only with the later code "
               f"(code24): {len(only_later)} {only_later[:10]}")
    also_bad = [k[0] for k in also if "error" in p1[k] or p1[k].get("problems_n") or checkpoint_gap(p1[k])]
    out.append(f"- code24 rows (not counted) with an error, a checkpoint difference or a checkpoint not compared: "
               f"{len(also_bad)} {also_bad[:10]}")
    same = collections.Counter()
    for k, r in cur.items():
        a = p1.get((k[0], "played"))
        if a and "digest" in a and "digest" in r:
            same[(a["family"], a["digest"] == r["digest"])] += 1
    out.append("- Current code against pass 1, whole-state hash (family: same / different): " +
               "; ".join(f"{f}: {same[(f, True)]} / {same[(f, False)]}" for f in sorted({f for f, _ in same})))
    noc = sorted(k[0] for k, r in p1.items() if k[1] == "played" and "error" not in r
                 and (r.get("no_checkpoints") or r.get("checkpoints_compared") == 0))   # what the check compared
    out.append(f"- Logs with no checkpoint to compare (only the two machines agree on them): {len(noc)} {noc[:10]}")
    gaps = [k[0] for k, r in cur.items() if checkpoint_gap(r)]
    out.append(f"- Current-code replays that compared fewer checkpoints than the log holds (in the project-rule check): "
               f"{len(gaps)} {gaps[:10]}")
    nf = [b for b in d["breaks"] if b.get("breaks") and no_effective_fire(b)]
    none_fired = [b for b in nf if not b.get("fired_answers")]
    out.append(f"- Broken logs where no fire press changed the game, so the variation or the map move broke them "
               f"(\"no effective fire found\", plan 5.4): {len(nf)} of {len(d['breaks'])}; no answer fired: "
               f"{len(none_fired)}; every press tried did nothing: {len(nf) - len(none_fired)} (break.md lists them)")
    km = [k[0] for k, r in p1.items() if r["where"] == "git" and r.get("kind") and r.get("kind") != r.get("kind_listed")]
    out.append(f"- Git logs whose kind read here differs from the list's: {len(km)} {km[:5]}")
    hashes = d["code_hashes"]
    if len(hashes) > 1:
        base, diffs = hashes[0], []
        for i, h in enumerate(hashes[1:], 2):
            diffs += [(i, k) for k in set(base) | set(h) if base.get(k) != h.get(k)]
        out.append(f"- Code files and servers, the same in every run: {'yes' if not diffs else 'NO ' + str(diffs[:10])} "
                   f"({len(base)} files; runs compared: {len(hashes)})")
    return out


def no_effective_fire(b):
    """A broken log whose chain ended at the variation or the map move (or found nothing): no fire press changed it."""
    if "no_effective_fire" in b:
        return bool(b["no_effective_fire"])
    end = next((x["break"] for x in reversed(b.get("breaks") or []) if x["break"] != "bullet"), "none")
    return end != "fire"


def selftest(d):
    """Plant faults in copies of the data; each must be found by its criterion, exactly once (twice for a row of
    another code, which is listed and then also missing)."""
    base = evaluate(d)
    n = lambda res, c: len(res[c][2])
    C1, C3, C4, C5 = ("1. every game in both passes, same bytes", "3. 0 checkpoint differences (code that played each game)",
                      "4. 0 differences between passes", "5. laptop = run 2's current code on the 2,118 model games")
    k = next((k for k in d["p1"] if k[1] == "played" and k in d["p2"] and "digest" in d["p2"][k]), None)
    if k is None:
        return "not run (no game in both passes)", False

    def with_p2(key, **change):
        x = copy.copy(d); x["p2"] = dict(d["p2"])
        if change.get("drop"):
            del x["p2"][key]
        else:
            x["p2"][key] = dict(d["p2"][key], **change)
        return evaluate(x)

    out, ok = [], True
    for label, res, c, plus in (("planted difference", with_p2(k, digest="0" * 64), C4, 1),
                                ("missing game", with_p2(k, drop=True), C1, 1),
                                ("row of another code", with_p2(k, code="git:000000000000"), C1, 2)):
        good = n(res, c) == n(base, c) + plus
        out.append(f"{label} flagged: {'yes' if good else 'NO'}"); ok &= good
    def exact(r):   # the check compared exactly the checkpoints the log holds, at least one
        need = r.get("checkpoint_frames") if r.get("checkpoint_frames") is not None else r.get("checkpoints_in_log")
        return ("error" not in r and not checkpoint_gap(r) and isinstance(need, int) and need > 0
                and r.get("checkpoints_compared") == need)

    kc =next((x for x in d["p2"] if x[1] == "played" and exact(d["p2"][x])), None)
    if kc is None:
        out.append("checkpoint skipped: not run (no replay compared a checkpoint)"); ok = False
    else:
        good = n(with_p2(kc, checkpoints_compared=d["p2"][kc]["checkpoints_compared"] - 1), C3) == n(base, C3) + 1
        out.append(f"checkpoint skipped flagged: {'yes' if good else 'NO'}"); ok &= good
    li = next((i for i, r in enumerate(d["laptop"]) if r["role"] == "current" and r["where"] == "git"), None)
    if li is not None:
        x = copy.copy(d); x["laptop"] = list(d["laptop"]); x["laptop"][li] = dict(d["laptop"][li], bytes_as_listed=False)
        good = n(evaluate(x), C5) == n(base, C5) + 1
        out.append(f"laptop row with other bytes flagged: {'yes' if good else 'NO'}"); ok &= good
    return "; ".join(out), ok


def main():
    ap = argparse.ArgumentParser()
    for a in ("list", "codes", "pass2", "current", "laptop", "rerender", "duke_copies", "out"):
        ap.add_argument("--" + a.replace("_", "-"), required=a in ("list", "codes", "out"))
    for a in ("pass1", "breaks", "code_hashes"):
        ap.add_argument("--" + a.replace("_", "-"), nargs="*", default=[])
    ap.add_argument("--universe", choices=("all", "pass1"), default="all")
    a = ap.parse_args()
    rows = lambda paths: [r for p in paths if p for r in A.read_jsonl(p)]
    d = {"list": A.read_tsv(a.list), "cmap": A.read_tsv(a.codes)}
    p1, dup1 = keyed(rows(a.pass1), "pass 1")
    p2, dup2 = keyed(rows([a.pass2]), "pass 2")
    cur, dupc = keyed(rows([a.current]), "current")
    d.update(p1=p1, p2=p2, cur=cur, laptop=rows([a.laptop]), breaks=rows(a.breaks),
             rerender=json.load(open(a.rerender)) if a.rerender else {},
             duke_copies=json.load(open(a.duke_copies)) if a.duke_copies else {},
             code_hashes=[{(r["code"], r["file"]): r["sha256"] for r in A.read_tsv(p)} for p in a.code_hashes])
    if a.universe == "pass1":
        held = {k[0] for k in p1}
        d["list"] = [r for r in d["list"] if A.gid(r) in held or r["where"] == "laptop"]
    d["universe"] = a.universe
    res = evaluate(d)
    st, st_ok = selftest(d)
    ok = all(v[0] for v in res.values()) and not (dup1 or dup2 or dupc)
    L = ["# A2: the pass criterion (plan section 6)", "",
         f"Games in the list compared: {len(d['list'])} ({a.universe}). Pass 1 rows {len(p1)}, pass 2 rows {len(p2)}, "
         f"current-code rows {len(cur)}, laptop rows {len(d['laptop'])}, break rows {len(d['breaks'])}.", "",
         "| Criterion | Result | Numbers |", "|---|---|---|"]
    L += [f"| {name} | {'PASS' if v[0] else 'FAIL'} | {v[1]} |" for name, v in res.items()]
    L += ["", f"Duplicate rows: {(dup1 + dup2 + dupc)[:10] or 'none'}.", f"Self-test of this tool: {st}.", ""]
    L += describe(d) + [""]
    for name, v in res.items():
        if v[2]:
            L += [f"## {name}: {len(v[2])} (first 30)", ""] + [f"- {x}" for x in v[2][:30]] + [""]
    L.append(f"**{'A2 PASSES: every criterion holds.' if ok and st_ok else 'A2 DOES NOT PASS (see above).'}**")
    Path(a.out).write_text("\n".join(L) + "\n")
    nf = [b for b in d["breaks"] if b.get("breaks") and no_effective_fire(b)]
    B = ["# Broken on purpose (plan section 5.4)", "",
         "For each family-kind pair, the first log in the list's order; when that log has no turn, also the pair's first "
         "log with a turn (Amendment 2), so a pair can have two logs. Each log is broken by the first change in this "
         "order that changes the game: each player's fire presses (P1's first, 20 at most each), the variation, the map. "
         "Logs with a bullet limit also get one bullet more.", "",
         f"No effective fire found (no fire press changed the game, so the variation or the map broke it): {len(nf)} of "
         f"{len(d['breaks'])} logs; of these, no answer fired in {sum(1 for b in nf if not b.get('fired_answers'))}.", "",
         "| Family | Kind | Log | Steps | Same hash twice | Break | Caught by the hash | Caught by the checkpoint check alone | Game first differs at step | Fire presses tried that did nothing | Note |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for b in sorted(d["breaks"], key=lambda b: (b["family"], b["kind"])):
        tried = b.get("fire_presses_tried")
        tried_nothing = None if tried is None else tried - (0 if no_effective_fire(b) else 1)
        note = ""
        if b.get("breaks") and no_effective_fire(b):
            note = "no effective fire found" + ("; no answer fired" if not b.get("fired_answers") else "")
        for x in b.get("breaks") or [{"break": "none", "change": b.get("error", "no break"), "caught": False}]:
            B.append(f"| {b['family']} | {b['kind']} | {b['member'] or b['source']} | {b.get('steps')} | "
                     f"{'yes' if b.get('same_twice') else 'NO'} | {x.get('change', x['break'])} | {'yes' if x['caught'] else 'NO'} | "
                     f"{'yes' if x.get('checkpoint_check_caught') else 'no'} | {x.get('first_diff_step')} | "
                     f"{'-' if tried_nothing is None or x['break'] == 'bullet' else tried_nothing} | {'' if x['break'] == 'bullet' else note} |")
    Path(a.out).with_name("break.md").write_text("\n".join(B) + "\n")
    print("\n".join(L[:len(res) + 9]))
    sys.exit(0 if ok and st_ok else 1)


if __name__ == "__main__":
    main()
