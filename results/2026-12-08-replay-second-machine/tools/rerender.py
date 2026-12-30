"""Re-ask prompts re-rendered word for word (plan section 5.5). For each re-ask, its tool's own build step is run in a
scratch copy of the commit that added its saved prompts file, first with that commit's code ("made"), then with the
current code b992566 ("current", through the tools' BCB_PYTHON switch). The rebuilt prompts file is compared with the
saved one after decompression.

- made: the whole decompressed text must be byte for byte the same, with the planned number of prompts, and the
  system-text record the same (criterion 7);
- current: version A (the text the tank saw) at every moment and the system texts must be the same; any other change
  is listed and explained, and does not fail A2.

    python3 -I rerender.py COMMITS_DIR CURRENT_PY WORKDIR OUTDIR PYTHON
COMMITS_DIR holds reask-<sha40>.tar.gz (git archive of the commit's python/ and the results folders the tool reads).
Writes OUTDIR/rerender.json and OUTDIR/rerender.md. Free: the build steps call no model.
"""
import json, lzma, os, shutil, subprocess, sys, tarfile, time
from pathlib import Path

# (name, commit, results folder, build command inside it, saved prompts file, prompts, has version A); plan 5.5's table
REASKS = [
    ("talk-probes", "1008287474e366a55747e4fd812682686c4e9306", "results/2026-11-16-talk-probes",
     ["tools/probe.py", "build"], "outputs/prompts.jsonl.xz", 1540, True),
    ("listening-probes", "c340a67fab171dbd5fae88a15e077175c5ac248c", "results/2026-11-16-listening-probes",
     ["tools/probe2.py", "build"], "outputs/prompts2.jsonl.xz", 745, False),
    ("content-probes", "3a901e0958ae7b60e0a57f0c4e48d5ea3728cfe6", "results/2026-11-17-content-probes",
     ["tools/probe4.py", "build"], "outputs/prompts4.jsonl.xz", 1155, False),
    ("authorship-probes", "bca3f27a079d3ca97a1369cb4353f1b4eb78de45", "results/2026-11-17-authorship-probes",
     ["tools/probe3.py", "build"], "outputs/prompts3.jsonl.xz", 770, False),
    ("luna-probe", "f56a052eaa90225e1a84e5b8ec5e46aa4bee6c8d", "results/2026-11-17-luna-teams-talk",
     ["tools/luna_probe.py", "build"], "outputs/probe_prompts.jsonl.xz", 1925, True),
]
KEEP_ENV = ("PATH", "HOME", "LANG", "LC_ALL", "TMPDIR")


def lines(path):
    with lzma.open(path, "rt", encoding="utf-8") as f:
        text = f.read()
    rows = [json.loads(x) for x in text.splitlines() if x.strip()]
    return text, rows[0], {(r["id"], r["version"]): r for r in rows[1:]}, len(rows) - 1


def build(archive, folder, cmd, py, code_py, scratch, pfile):
    shutil.rmtree(scratch, ignore_errors=True)
    os.makedirs(scratch)
    with tarfile.open(archive) as tf:
        tf.extractall(scratch, filter="data")
    # The saved prompts file is removed from the scratch copy first, so the file compared below can only be the one
    # the build step wrote (the dry run of 8 Dec: without this, a build that wrote nothing would pass unseen).
    os.unlink(os.path.join(scratch, folder, pfile))
    env = {k: os.environ[k] for k in KEEP_ENV if k in os.environ}
    env["BCB_PYTHON"] = code_py or os.path.join(scratch, "python")
    t0 = time.time()
    p = subprocess.run([py, "-I", *cmd], cwd=os.path.join(scratch, folder), env=env, capture_output=True, text=True,
                       timeout=600)
    return p.returncode, round(time.time() - t0, 1), (p.stdout + p.stderr)[-1500:]


def one(spec, commits, current_py, work, py):
    name, sha, folder, cmd, pfile, n_want, has_a = spec
    archive = os.path.join(commits, f"reask-{sha}.tar.gz")
    made = os.path.join(work, name + "-made")
    code, secs, log = build(archive, folder, cmd, py, None, made, pfile)
    saved_copy = os.path.join(work, name + "-saved.jsonl.xz")
    with tarfile.open(archive) as tf:   # the saved file, straight from the commit (the build overwrote its copy)
        Path(saved_copy).write_bytes(tf.extractfile(f"{folder}/{pfile}").read())
    s_text, s_sys, s_rows, s_n = lines(saved_copy)
    r = {"reask": name, "commit": sha, "saved_prompts": s_n, "planned_prompts": n_want}
    rebuilt = os.path.join(made, folder, pfile)
    r["made"] = {"exit": code, "seconds": secs, "log_tail": log[-400:]}
    if code == 0 and os.path.isfile(rebuilt):
        m_text, m_sys, m_rows, m_n = lines(rebuilt)
        r["made"].update(prompts=m_n, identical_text=m_text == s_text, systems_same=m_sys == s_sys,
                         rows_differing=sum(1 for k in s_rows if m_rows.get(k) != s_rows[k]) + len(set(m_rows) - set(s_rows)))
    r["made"]["pass"] = bool(r["made"].get("identical_text")) and s_n == n_want == r["made"].get("prompts")
    cur = os.path.join(work, name + "-current")
    code, secs, log = build(archive, folder, cmd, py, current_py, cur, pfile)
    r["current"] = {"exit": code, "seconds": secs, "log_tail": log[-400:]}
    rebuilt = os.path.join(cur, folder, pfile)
    if code == 0 and os.path.isfile(rebuilt):
        c_text, c_sys, c_rows, c_n = lines(rebuilt)
        by_v = {}
        for k in set(s_rows) | set(c_rows):
            v = by_v.setdefault(k[1], {"same": 0, "different": 0, "missing": 0, "extra": 0})
            v["missing" if k not in c_rows else "extra" if k not in s_rows else
              "same" if c_rows[k] == s_rows[k] else "different"] += 1
        a = by_v.get("A", {})
        r["current"].update(prompts=c_n, systems_same=c_sys == s_sys, by_version=by_v,
                            identical_text=c_text == s_text,
                            version_a_same=(a.get("same") == sum(a.values())) if has_a else None)
    r["current"]["pass"] = bool(r["current"].get("systems_same")) and r["current"].get("version_a_same") is not False \
        and "by_version" in r["current"]
    shutil.rmtree(made, ignore_errors=True)
    shutil.rmtree(cur, ignore_errors=True)
    return r


def main():
    commits, current_py, work, out, py = sys.argv[1:6]
    os.makedirs(out, exist_ok=True)
    results, ok = [], True
    os.makedirs(work, exist_ok=True)
    for spec in REASKS:
        try:
            r = one(spec, commits, current_py, work, py)
        except Exception as e:  # noqa: BLE001 -- a re-ask that cannot be rebuilt is a failed row, not a crash
            r = {"reask": spec[0], "commit": spec[1], "saved_prompts": 0, "planned_prompts": spec[5],
                 "made": {"exit": None, "pass": False, "error": f"{type(e).__name__}: {str(e)[:300]}"},
                 "current": {"exit": None, "pass": False}}
        ok &= r["made"]["pass"] and r["current"]["pass"]
        results.append(r)
        print(f"{r['reask']}: made {r['made']['pass']}, current {r['current']['pass']}", flush=True)
    total = sum(r["saved_prompts"] for r in results)
    summary = {"reasks": results, "prompts_saved": total, "prompts_planned": 6135, "system_records": len(results),
               "pass": ok and total == 6135}
    json.dump(summary, open(os.path.join(out, "rerender.json"), "w"), indent=1)
    L = ["# Re-ask prompts re-rendered (plan section 5.5)", "",
         "| Re-ask | Code | Prompts saved / planned | With its code: rebuilt, same text, same system texts | "
         "With the current code: version A same, system texts same, other versions changed |", "|---|---|---|---|---|"]
    for r in results:
        m, c = r["made"], r["current"]
        changed = {v: x["different"] + x["missing"] + x["extra"] for v, x in c.get("by_version", {}).items() if v != "A"}
        L.append(f"| {r['reask']} | {r['commit'][:12]} | {r['saved_prompts']} / {r['planned_prompts']} | "
                 f"{m.get('prompts', 'build failed (exit ' + str(m['exit']) + ')')}, {m.get('identical_text')}, {m.get('systems_same')} | "
                 f"{c.get('version_a_same', 'build failed (exit ' + str(c['exit']) + ')')}, {c.get('systems_same')}, {changed} |")
    L += ["", f"**{'PASS' if summary['pass'] else 'FAIL'}: {total} prompts saved (6,135 planned) and "
              f"{len(results)} system-text records.**"]
    Path(out, "rerender.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    sys.exit(0 if summary["pass"] else 1)


if __name__ == "__main__":
    main()
