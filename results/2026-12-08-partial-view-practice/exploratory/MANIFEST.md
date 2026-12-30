# Exploratory: the full-use reader (not part of the pre-registered design)

Practice games only (maps 1-35 x practice variations 1-3), R = 4, 6 and 8, played on the laptop on 8 Dec 2026 from
1:13 to 1:32 am ET (one process, nice 10, 27 batches of 35 games; a chain stop at about 1:15 am ET after the first three
batches, resumed at 1:19:27 am ET; nothing lost). No test variation was played. These games are inputs to no registered
rule. The author said yes at about 1:25 am ET to taking the full-use reader forward as a separate design. These
practice games then showed no gain at any size (chance P1 holds about 0.035%), so it is not tested. The diagnosis
(`diagnosis.md`) explains why: most deaths at a small view come from enemies neither tank saw in time.

- `fulluse_runs.tar.xz`: the 945 game logs (share, share nothing and scrambled at R = 4, 6 and 8). They were played under
  the registered names `pv-<team>_r<R>_stage<m>_seed<v>.jsonl` and renamed `pvfu-...` when moved here, so they can never
  be mixed with the registered logs. The logs' contents are unchanged: a scrambled game's config still names its donor
  by the old name (`pv-share_...`), and `donor_sha256` still matches the donor's content. `fulluse_runs.sha256` holds the
  SHA-256 of every log; every one was checked against the archive.
- `rows/`: one row a game, per batch. `fulluse_batch_log.jsonl`: the batches with times, load and memory before each.
  `fulluse_driver_stdout.txt`: the driver's own output, with the stop and the resume.
- `fulluse_report.json`: the registered rules applied with the registered tools' functions (rules (a) and (b), the tie
  rule, the scramble checks at the chosen R, the gate's thresholds and the power statement at every size).
- `tools/`: copies of `pv_fulluse.py` (the reader and its runner), `pv_fulluse_report.py` (the report) and
  `pv_variants.py` (four more reader variants: trusting, guard, avoid, no exploring; written, smoke-tested on 6 games in
  scratch, never played here). To rerun the report: unpack the archive, rename `pvfu-` back to `pv-` into
  `runs_fulluse/` beside `runs/`, and run `tools/pv_fulluse_report.py` from the repo root.
