# A3b machine time and cost (plan section 10)

Every A3b machine runs under the author's $15 of AWS credit (yes of 8 Dec 2026, about 12:20 am ET) and A3b's own stop of
about $3.20 (Amendment 1, "Yes, all", about 3:05 pm ET). Prices at list price, from AWS's public price file, on-demand
Linux, us-east-1, published 2026-12-07T19:42:34Z (`aws_pkg/prices/`): c7i.4xlarge $0.714 an hour ($0.0119 a minute);
gp3 disk $0.08 a GB-month; public IPv4 address $0.005 an hour; S3 requests and storage about $0.002 a run.

## Batch 1: ran (Tue 8 Dec 2026, 5:09-5:58 pm ET)

Launched by the main session at 5:09:38 pm ET (22:09:38 UTC; the author's "Yes, all"): i-07ce260bf4d91ac6d, c7i.4xlarge,
us-east-1a, 16 GB disk, hard stop 90 minutes, job limit 70 minutes, upload window 10 minutes, 16 games at once, inputs
from commit 98f0fe1. Its outputs are in `batch1/` (`out/` unpacked from `out.tar.gz`; `log.txt` holds the machine's BCB
lines up to the upload; `console_bcb_lines.txt` what each watch saw).
- **Times (ET).** START line 5:09:47 pm; setup done and job started 5:10:23 pm; identity gate passed 5:13:57 pm; counted
  games 5:13:57-5:55:02 pm; VERDICT PASS and READY-FOR-UPLOAD at 5:55:04 pm (`out_bytes` 12,112,508, `out_sha256`
  `58fc7b5b...ad51`). Upload links handed over through the tags at about 5:56:58 pm: the relay saw `out.tar.gz` in S3 at
  the READY size after 12 s and deleted all 13 tags; none left. The machine uploaded at 5:57:10 pm ET and shut itself
  down (state reason: instance-initiated shutdown). The first watch that showed it `terminated` ran at 5:58:20 pm ET.
- **Machine time:** about 47.7 min (5:09:38 to about 5:57:20 pm ET, the upload plus the few seconds earlier runs needed
  to power off), at most 48.7 min (to the terminated watch). At $0.0119 a minute: **about $0.57** (bounds $0.57-0.58).
- Disk: 16 GB gp3 for about 49 min: $0.001. Public address: $0.004.
- S3: `inputs.tar` (17,922,048 bytes, STANDARD) for under an hour, the two 43-byte placeholders, the outputs (12,112,508
  bytes) and log (5,432 bytes), and the relay's tags object (deleted by the relay at once): about $0.002.
- **Batch 1 in all: about $0.58** (bounds $0.58-0.59). The 90-minute timer's full cost (about $1.13) was not reached.
- **Measured for batch 2's timer (Amendment 2, item 4):** setup and identity gate 4.2 min (START line to gate passed; gate
  search games 190.6 s for 8 games); counted games 41.1 min (search games 2,422 s with 16 at once, heeding games 5 s,
  harness 34.5 s, completeness and replay check 3.9 s).

**Clean-up after batch 1 (Tue 8 Dec 2026, about 5:58-6:03 pm ET).** The machine is terminated; no project disk, key pair,
security group or link tag is left (names only were read). The outputs are in `batch1/` (`out.tar.gz` SHA-256 equal to
the READY line's) and on Drive (`rclone check --one-way`: 0 differences). Then the 5 object versions under
`work/2026-12-08/a3b-batch1/` (`inputs.tar`, `out.tar.gz` and `log.txt` with their two 43-byte placeholders) were deleted
by version id, with no error; `work/` is empty (no version, no delete marker).

## Batch 2: ran (Tue 8 Dec 2026, 6:13-7:40 pm ET)

Launched by the main session at 6:13:26 pm ET (23:13:26 UTC; the author's "Yes, all"): i-0f90ce10b805c6837, c7i.4xlarge,
us-east-1a, 16 GB disk, hard stop 152 minutes, job limit 134 minutes, upload window 10 minutes, 16 games at once, inputs
from commit 98f0fe1, settings `batch2` (variations 18 and 19). Its outputs are in `batch2/` (`out/` unpacked from
`out.tar.gz`; `log.txt` holds the machine's BCB lines up to the upload; `console_bcb_lines.txt` what each watch saw).
- **Times (ET).** START line 6:13:37 pm; setup done and job started 6:14:11 pm; identity gate passed 6:17:43 pm (35 of
  35 heeding logs and 16 of 16 search plans and logs the same, 2 of 2 broken-on-purpose cases caught); counted games
  6:17:43-7:36:09 pm; VERDICT PASS and READY-FOR-UPLOAD at 7:36:12 pm (`out_bytes` 21,612,127, `out_sha256`
  `52e93080...0678`). Upload links tested with a 43-byte placeholder each (HTTP 200) and handed over through the tags at
  about 7:38:05 pm: the relay saw `out.tar.gz` in S3 at the READY size after 12 s and deleted all 13 tags; none left. The
  machine uploaded at 7:38:18 pm ET and shut itself down (state reason: instance-initiated shutdown). The first watch that
  showed it `terminated` ran at about 7:40:15 pm ET; the clock just after it read 7:40:28 pm, used as the end.
- **Machine time:** about 85.1 min (6:13:26 to about 7:38:30 pm ET, the upload plus a few seconds to power off), at most
  87.0 min (to the end above). At $0.0119 a minute: **about $1.01** (bounds $1.01-1.04).
- Disk: 16 GB gp3 for about 87 min: $0.003. Public address: $0.007.
- S3: `inputs.tar` (17,922,048 bytes, STANDARD) for under 1.5 hours, the two 43-byte placeholders, the outputs (21,612,127
  bytes) and log (8,062 bytes), and the relay's tags object (deleted by the relay at once): about $0.002.
- **Batch 2 in all: about $1.02** (bounds $1.02-1.05). The 152-minute timer's full cost (about $1.88) was not reached.
- **Measured:** setup and identity gate 4.1 min (START line to gate passed; gate search games 188.6 s for 8 games); counted
  games 78.4 min (search games 4,625.4 s with 16 at once, heeding games 9.3 s, harness 63.6 s, completeness and replay
  check 7.5 s); the job used 4,918 s (82.0 min) of its 134-minute limit, so no variation was cut short.

**Clean-up after batch 2 (Tue 8 Dec 2026, about 7:40-7:47 pm ET).** The machine is terminated; no project disk, key pair,
security group or link tag is left (names only were read). The outputs are in `batch2/` (`out.tar.gz` SHA-256 equal to
the READY line's) and on Drive (`rclone check --one-way` of the whole `outputs/` folder: 0 differences, 1,156 matching
files). Then the 5 object versions under `work/2026-12-08/a3b-batch2/` (`inputs.tar`, `out.tar.gz` and `log.txt` with
their two 43-byte placeholders) were deleted by version id, with no error; `work/` is empty (no version, no delete marker).

## The shared ledger (`aws_pkg/ledger/ledger.tsv`, closed 7:46 pm ET; end = the first watch that showed the machine terminated, an upper bound)

| Run | Project | Type | Launch (ET / UTC) | End (ET / UTC) | Minutes | Machine $ | Extras $ | Total $ | Note |
|---|---|---|---|---|---|---|---|---|---|
| a3b-batch1 | A3b | c7i.4xlarge | 5:09:38 pm ET / 2026-12-08T22:09:38Z | 5:58:20 pm ET / 2026-12-08T22:58:20Z | 48.70 | 0.5795 | 0.0075 | 0.5870 | A3b batch 1 (VERDICT PASS: identity gate 43 of 43 games the same; counted 175 games in 5 arms on variation 17, harness 140 of 140 as predicted, 0 replay problems, 0 errors); end = the first watch that showed it terminated (upload 22:57:10Z, power-off shortly after), an upper bound; other = S3 $0.002 |
| a3b-batch2 | A3b | c7i.4xlarge | 6:13:26 pm ET / 2026-12-08T23:13:26Z | 7:40:28 pm ET / 2026-12-09T00:40:28Z | 87.03 | 1.0357 | 0.0118 | 1.0475 | A3b batch 2 (VERDICT PASS: identity gate 43 of 43 games the same; counted 350 games in 5 arms on variations 18 and 19, harness 280 of 280 as predicted, 0 replay problems, 0 errors); end = the clock just after the first watch that showed it terminated (upload 00:38:18Z, power-off shortly after), an upper bound; other = S3 $0.002 |

All machines under the author's $15: $2.1629 (list prices: c7i.4xlarge $0.714 an hour, c7g.4xlarge $0.58; public IPv4 $0.005 an hour; gp3 $0.08 a GB-month; S3 $0.002 a run).

By the ledger's upper bounds: the 8 Dec test $0.0809, A2 $0.4476 (runs 1, 1b, 1c), A3b $1.6345 (batch 1 $0.5870, batch 2
$1.0475). **A3b in all $1.63 of its $3.20; all machines $2.16 of the $15.**
