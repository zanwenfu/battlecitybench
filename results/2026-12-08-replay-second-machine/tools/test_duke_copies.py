"""Tests of duke_copies.py (plan section 5.6; Amendment 4). Free and light: a few small files in a temporary folder.

A small Duke folder is laid out as on the machine: listed Duke logs (one written after the cut, one before it, as the
side-bias logs are), after-cut logs that equal a git log, a listed log or nothing, and the two Duke archives with no git
twin. Then:
1. Every file accounted for, every listed Duke log read: exit 0, PASS.
2. Amendment 4: a listed Duke log that cannot be read (missing, or a folder in its place) is named in the .md, the .json
   and on the console, and stops the check (exit 1). The tool as committed before Amendment 4 (read from git) passes the
   same folder: it skipped such a log without a word. This is the defect the change fixes.
3. Two listed Duke logs with the same bytes: both are read, the check passes, and the group is reported (counts by path).
4. An after-cut log that equals nothing is UNMATCHED and stops the check, as before.

    nice -n 10 python3 -I results/2026-12-08-replay-second-machine/tools/test_duke_copies.py -v
"""
import csv, hashlib, io, json, os, shutil, subprocess, sys, tarfile, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
A2 = HERE.parent
REPO = A2.parents[1]
TOOL = Path(os.environ.get("A2_TEST_DUKE_COPIES") or HERE / "duke_copies.py")   # another copy, for planted rounds
COLS = ["where", "source", "member", "sha256_or_bytes", "tier", "folder", "family", "kind", "stage", "seed", "complete",
        "copies"]


def log(tag, n=1):
    """A small game log: a config record first, as A.first_record reads it."""
    lines = [{"type": "config", "mode": "turn", "provider": "none", "stage": n, "seed": 6, "tag": tag}]
    lines += [{"type": "turn", "t": i, "after": {"tick": i}} for i in range(3)] + [{"type": "summary", "tag": tag}]
    return ("\n".join(json.dumps(x) for x in lines) + "\n").encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


class DukeCopies(unittest.TestCase):
    def setUp(self):
        self.t = Path(tempfile.mkdtemp(prefix="a2-duke-copies-"))
        self.root = self.t / "duke"
        self.listed = {   # listed Duke logs: path -> bytes
            "moments-2026-11-11/aware_runs/aware-thrifty_turn_stage2_seed6.jsonl": log("aware", 2),
            "repo/runs/x_sb-engine-a_turn_stage1_seed1.jsonl": log("side-bias", 1),   # before the cut, not in after
        }
        self.git_bytes = log("in git", 5)
        self.after = {    # after-cut, game-named Duke logs: path -> bytes
            "moments-2026-11-11/aware_runs/aware-thrifty_turn_stage2_seed6.jsonl": self.listed[
                "moments-2026-11-11/aware_runs/aware-thrifty_turn_stage2_seed6.jsonl"],
            "final/a/s_turn_stage5_seed6.jsonl": self.git_bytes,                          # equals a git log
            "moments-2026-11-11/scripts35_runs/ammo-thrifty_turn_stage2_seed6.jsonl": self.listed[
                "moments-2026-11-11/aware_runs/aware-thrifty_turn_stage2_seed6.jsonl"],  # bytes of a listed log
        }
        self.write_all()

    def tearDown(self):
        shutil.rmtree(self.t, ignore_errors=True)

    def write_all(self):
        if self.root.exists():
            shutil.rmtree(self.root)
        for p, b in {**self.listed, **self.after}.items():
            f = self.root / p
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(b)
        (self.root / "full").mkdir(parents=True, exist_ok=True)
        for name, members in (("full-samples-half1.tar.xz", [("half1/g_turn_stage5_seed6.jsonl", self.git_bytes),
                                                               ("half1/manifest.json", b"{}\n")]),
                              ("full-records.tar.xz", [("records/summary.tsv", b"a\tb\n")])):
            with tarfile.open(self.root / "full" / name, "w:xz") as tf:
                for n, b in members:
                    ti = tarfile.TarInfo(n); ti.size = len(b); tf.addfile(ti, io.BytesIO(b))
        with open(self.t / "list.tsv", "w") as f:
            f.write("\t".join(COLS) + "\n")
            for p, b in self.listed.items():
                f.write("\t".join(["duke", "bcb-duke-final.tar.gz", p, str(len(b)), "A", "x", "y", "z", "1", "6", "None",
                                   ""]) + "\n")
        with open(self.t / "after.tsv", "w") as f:
            f.write("path\tbytes\n" + "".join(f"{p}\t{len(b)}\n" for p, b in self.after.items()))
        with open(self.t / "git.tsv", "w") as f:
            f.write("sha256\tbytes\tcontainer\tmember\n")
            f.write(f"{sha(self.git_bytes)}\t{len(self.git_bytes)}\tresults/x/logs.tar.xz\tg_turn_stage5_seed6.jsonl\n")

    def run_tool(self, tool=TOOL):
        out = self.t / "out"
        shutil.rmtree(out, ignore_errors=True)
        p = subprocess.run([sys.executable, "-I", str(tool), str(self.t / "list.tsv"), str(self.root),
                            str(self.t / "after.tsv"), str(self.t / "git.tsv"), str(out), str(len(self.after))],
                           capture_output=True, text=True)
        js = json.loads((out / "duke_copies.json").read_text()) if (out / "duke_copies.json").exists() else {}
        md = (out / "duke_copies.md").read_text() if (out / "duke_copies.md").exists() else ""
        return p, js, md

    def test_1_all_accounted_for(self):
        p, js, md = self.run_tool()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertTrue(js["pass"])
        self.assertEqual((js["listed_duke_logs"], js["listed_duke_logs_read"], js["listed_unreadable"]), (2, 2, []))
        self.assertEqual(js["classes"], {"in the list": 2, "equals a git log": 2})
        self.assertIn("PASS", md)

    def check_unreadable(self, how):
        victim = "repo/runs/x_sb-engine-a_turn_stage1_seed1.jsonl"
        (self.root / victim).unlink()
        if how == "folder":
            (self.root / victim).mkdir()
        p, js, md = self.run_tool()
        self.assertEqual(p.returncode, 1, p.stdout)
        self.assertFalse(js["pass"])
        self.assertEqual([u["file"] for u in js["listed_unreadable"]], [victim])
        self.assertEqual(js["listed_duke_logs_read"], 1)
        self.assertIn(f"listed, cannot be read: {victim}", md)
        self.assertIn(f"LISTED DUKE LOG CANNOT BE READ: {victim}", p.stdout)
        self.assertIn("STOP", md)
        return victim

    def test_2a_unreadable_listed_log_missing(self):
        self.check_unreadable("missing")

    def test_2b_unreadable_listed_log_is_a_folder(self):
        self.check_unreadable("folder")

    def test_2c_the_tool_before_amendment_4_passed_it(self):
        old = self.t / "old_tool" / "duke_copies.py"
        old.parent.mkdir()
        for name in ("duke_copies.py", "a2common.py"):
            r = subprocess.run(["git", "-C", str(REPO), "show",
                                f"bd0106d:results/2026-12-08-replay-second-machine/tools/{name}"],
                               capture_output=True, check=True)
            (old.parent / name).write_bytes(r.stdout)
        (self.root / "repo/runs/x_sb-engine-a_turn_stage1_seed1.jsonl").unlink()
        p, js, md = self.run_tool(old)
        self.assertEqual(p.returncode, 0, "the old tool was expected to skip the unreadable log silently")
        self.assertTrue(js["pass"])
        self.assertNotIn("x_sb-engine-a", md + p.stdout)

    def test_3_listed_logs_with_the_same_bytes(self):
        twin = "moments-2026-11-11/scripts35_runs/ammo-thrifty_turn_stage2_seed6.jsonl"
        self.listed[twin] = self.after[twin]
        self.write_all()
        p, js, md = self.run_tool()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual((js["listed_duke_logs"], js["listed_duke_logs_read"], js["listed_duke_distinct_sha256"]), (3, 3, 2))
        self.assertEqual(js["listed_same_bytes"],
                         [sorted(["moments-2026-11-11/aware_runs/aware-thrifty_turn_stage2_seed6.jsonl", twin])])
        self.assertIn("share their bytes with another listed Duke log: 2 in 1 groups", md)

    def test_4_unmatched_after_cut_log_stops_it(self):
        self.after["moments-2026-11-11/scripts35_runs/ammo-turret_turn_stage1_seed6.jsonl"] = log("nothing", 9)
        self.write_all()
        p, js, md = self.run_tool()
        self.assertEqual(p.returncode, 1)
        self.assertEqual(js["classes"].get("UNMATCHED"), 1)
        self.assertIn("ammo-turret_turn_stage1_seed6.jsonl: UNMATCHED", md)


if __name__ == "__main__":
    unittest.main()
