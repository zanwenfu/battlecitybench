"""Which games each code replays in one stage of a run, written as one item file per code (plan sections 4, 5.2-5.4, 8).

    python3 -I plan_pass.py sample LIST CODEMAP OUT.tsv                         # laptop: fix run 1's 50 games
    python3 -I plan_pass.py pass LIST CODEMAP WORK INPUTS SELECT ROLES OUTDIR [SAMPLE.tsv]
    python3 -I plan_pass.py breaks LIST CODEMAP WORK INPUTS DUKE_LOGS.tsv OUTDIR [DRY_GAMES.tsv]

SELECT: sample (run 1), rest (run 2: every machine game not in the sample), all (run 3), or dry (the laptop dry run
only: the games named in the file given in place of SAMPLE.tsv; breaks take the same file as their last argument).
ROLES: played,also (passes 1 and 2) or current (the current-code run). Laptop logs never leave the laptop, so they are
never planned here.
OUTDIR gets plan.tsv (code, python folder, server, games, item file) and the item files.

The sample (plan section 8, run 1): in the list's order, (1) the first game of every code that played a machine game
(so every Duke folder the review named, and every 1 Nov commit), then (2) the first game of every kind not yet in,
then (3) the first game of every family-kind pair not yet in, until there are 50.

Breaks (plan section 5.4): for every family-kind pair, the first log in the list's order (where, source, member). A
Duke log's kind and turns are the ones read from its config on this machine (DUKE_LOGS.tsv from duke_counts.py).
Amendment 2: when that first log has no turn, the pair's first log with a turn is broken as well (a game with no turn
can only be broken by moving its map; see break_check.py).
"""
import json, os, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a2common as A  # noqa: E402

N_SAMPLE = 50


def machine_rows(lst):
    return [r for r in lst if r["where"] != "laptop"]   # the list file is already in (where, source, member) order


def make_sample(lst, cmap):
    rows = machine_rows(lst)
    played = {A.gid(r): A.codes_for(r, cmap)[0][1] for r in rows}
    pick, codes, kinds, pairs = [], set(), set(), set()

    def add(r):
        pick.append(r)
        codes.add(played[A.gid(r)]); kinds.add(r["kind"]); pairs.add((r["family"], r["kind"]))

    for r in rows:
        if played[A.gid(r)] not in codes:
            add(r)
    for test in (lambda r: r["kind"] not in kinds, lambda r: (r["family"], r["kind"]) not in pairs):
        for r in rows:
            if len(pick) < N_SAMPLE and r not in pick and test(r):
                add(r)
    missing = [f for f in A.DUKE_FOLDERS if "duke:" + f not in codes]
    if missing or len(pick) > N_SAMPLE:
        raise SystemExit(f"sample: {len(pick)} games, Duke folders missing {missing}")
    return pick


def write_plan(groups, work, outdir):
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, "plan.tsv"), "w") as fp:
        fp.write("code\tpython\tserver\tgames\titems\n")
        for i, (cid, items) in enumerate(sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[0]))):
            path = os.path.join(outdir, f"{i:02d}.jsonl")
            with open(path, "w") as f:
                for it in items:
                    f.write(json.dumps(it) + "\n")
            py, server = A.code_paths(cid, work)
            fp.write(f"{cid}\t{py}\t{server}\t{len(items)}\t{path}\n")
    print(f"{sum(len(v) for v in groups.values())} items for {len(groups)} codes in {outdir}/plan.tsv")


def item(r, role, cid, work, inputs):
    return {"where": r["where"], "source": r["source"], "member": r["member"], "tier": r["tier"], "folder": r["folder"],
            "family": r["family"], "kind": r["kind"], "list_sha256_or_bytes": r["sha256_or_bytes"], "role": role,
            "code": cid, "path": A.log_path(r, work, inputs)}


def main():
    cmd = sys.argv[1]
    lst, cmap = A.read_tsv(sys.argv[2]), A.read_tsv(sys.argv[3])
    if cmd == "sample":
        pick = make_sample(lst, cmap)
        with open(sys.argv[4], "w") as f:
            f.write("where\tsource\tmember\tcode\tfamily\tkind\n")
            for r in pick:
                f.write(f'{r["where"]}\t{r["source"]}\t{r["member"]}\t{A.codes_for(r, cmap)[0][1]}\t{r["family"]}\t{r["kind"]}\n')
        print(f"sample of {len(pick)} games, {len({A.codes_for(r, cmap)[0][1] for r in pick})} codes -> {sys.argv[4]}")
        return
    work, inputs = sys.argv[4], sys.argv[5]
    groups = {}
    if cmd == "pass":
        select, roles, outdir = sys.argv[6], sys.argv[7].split(","), sys.argv[8]
        rows = machine_rows(lst)
        if select == "dry":
            keep = {A.gid(r) for r in A.read_tsv(sys.argv[9])}
            rows = [r for r in rows if A.gid(r) in keep]
            if len(rows) != len(keep):
                raise SystemExit(f"dry: {len(keep)} games named, {len(rows)} found in the list")
        elif select in ("sample", "rest"):
            fixed = {A.gid(r) for r in A.read_tsv(sys.argv[9])}
            if fixed != {A.gid(r) for r in make_sample(lst, cmap)}:
                raise SystemExit("the sample file is not the sample the rule gives")
            rows = [r for r in rows if (A.gid(r) in fixed) == (select == "sample")]
        elif select != "all":
            raise SystemExit("SELECT is sample, rest or all")
        for r in rows:
            for role, cid in A.codes_for(r, cmap):
                if role in roles:
                    groups.setdefault(cid, []).append(item(r, role, cid, work, inputs))
    elif cmd == "breaks":
        duke = {r["member"]: r for r in A.read_tsv(sys.argv[6])}
        outdir = sys.argv[7]
        first, with_turn = {}, {}
        rows = machine_rows(lst)
        if len(sys.argv) > 8:   # the laptop dry run: only the games it named
            keep = {A.gid(r) for r in A.read_tsv(sys.argv[8])}
            rows = [r for r in rows if A.gid(r) in keep]

        def turns(r):   # turn records of a log: the Duke count, or read from the git log on this machine
            if r["where"] == "duke":
                t = duke[r["member"]]["turns"]
                return int(t) if t.isdigit() else 0
            data = Path(A.log_path(r, work, inputs)).read_bytes()
            cfg = A.first_record(data)
            return A.checkpoints(cfg, data)[0] if cfg else 0

        for r in rows:
            kind = duke[r["member"]]["kind"] if r["where"] == "duke" else r["kind"]
            pair = (r["family"], kind)
            if pair not in first:
                first[pair] = dict(r, kind=kind, n_turns=turns(r))
            elif first[pair]["n_turns"] == 0 and pair not in with_turn and turns(r) > 0:
                with_turn[pair] = dict(r, kind=kind)   # Amendment 2
        chosen = [(p, 0, r) for p, r in first.items()] + [(p, 1, r) for p, r in with_turn.items()]
        for pair, _, r in sorted(chosen, key=lambda x: (x[0], x[1])):
            cid = A.codes_for(r, cmap)[0][1]
            groups.setdefault(cid, []).append(item(r, "played", cid, work, inputs))
        print(f"{len(first)} family-kind pairs ({sum(1 for r in first.values() if r['where'] == 'git')} from git logs); "
              f"first log with no turn: {sum(1 for r in first.values() if r['n_turns'] == 0)}, of which "
              f"{len(with_turn)} also break their first log with a turn")
    else:
        raise SystemExit(__doc__)
    write_plan(groups, work, outdir)


if __name__ == "__main__":
    main()
