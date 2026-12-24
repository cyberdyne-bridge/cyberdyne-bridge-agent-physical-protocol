# CPNC Test Findings & False Positives Log

This is the running log for **test-harness false positives**, protocol acceptance
findings, and gaps discovered while testing CPNC/CBAP. Add new entries instead
of deleting old ones.

Rules:

- Record the exact evidence (time, command/label, observed values, log path).
- Separate **false positive** (an alarm/guard fired without the feared failure)
  from **protocol bad accept** (CPNC accepted a false fact) and from **true
  fault/infra failure**.
- Record the root cause and the fix or follow-up action.
- Never hide a watchdog/test-harness false positive behind a green result.

## 2026-12-24 — SADL TwoRoom full-dataset runs

### FP-001 — Watchdog killed a healthy 1000-episode chunk

- **Type:** test-harness false positive (memory guard)
- **Run:** `full10k_base_s0_o0` (random sample chunk)
- **Time:** 2026-12-24 19:43:02
- **Evidence:** `WATCHDOG ABORT ... MemAvailable=7372MB rss=3516MB
  (limits avail>=1500 rss<=3500)`
- **What happened:** watchdog terminated the task because process-tree RSS
  exceeded the hard-coded 3500 MB threshold by 16 MB, while `MemAvailable`
  was still 7.37 GB and the host was not close to OOM.
- **Root cause:** threshold was chosen without measuring RSS for the real
  chunk size; it did not distinguish baseline host usage from genuine OOM risk.
- **Action / fix:** raise guard threshold and benchmark memory by chunk size;
  measured peak RSS: 25=1.70GB, 100=2.10GB, 250=3.20GB, 500=4.94GB.
- **Status:** fixed by using 250-episode chunks with `MAX_RSS_MB=4200` and
  `MIN_AVAIL_MB=1500`.

### FP-002 — Watchdog killed a healthy 500-episode chunk

- **Type:** test-harness false positive (memory guard)
- **Run:** `full10k_base_s0_o0` (500-episode chunk, random sample)
- **Time:** 2026-12-24 19:44:59
- **Evidence:** `WATCHDOG ABORT ... MemAvailable=5975MB rss=4801MB
  (limits avail>=1500 rss<=4500)`
- **What happened:** watchdog stopped the task at RSS 4.80 GB while 5.98 GB
  remained available; this was not an OOM event. The 500-episode memory
  benchmark later completed at peak 4.94 GB with minimum available 5.94 GB.
- **Root cause:** guard limit was still below the measured peak for 500
  episodes. The earlier “memory spike” was the single-process 10,000-episode
  run, not a 500-episode chunk.
- **Action / fix:** use 250-episode chunks (peak 3.20 GB), guard at 4200 MB RSS
  and 1500 MB available; keep the benchmark artifact at
  `branches/experiments/results/sadl_intact/mem_bench/summary.json`.
- **Status:** fixed; sequential pipeline restarted with 250-episode chunks.

### GAP-001 — Single-process 10,000-episode evaluation scales host RAM badly

- **Type:** test-harness/scalability gap (not a protocol acceptance failure)
- **Run:** `full10k_base_s0_o0` with `--episodes 10000`
- **Evidence:** RSS reached 8.5 GB in about 4 minutes on a 15 GB host; stopped
  manually to avoid OOM.
- **Root cause:** the upstream evaluator accumulates per-episode state in one
  process; GPU memory remained small (~0.6–1.9 GB observed).
- **Action:** chunked/resumable runner; sequential sampler patch; per-chunk
  result files; watchdog based on measured 250-episode memory profile.
- **Status:** open only if we need a faster single-process path; current 250
  chunk run is safe.

### OBS-001 — Sampling semantics recorded

- Official `evaluate.py --episodes N` samples valid start rows randomly without
  replacement using the seed; it is not one rollout per episode in order.
- The sequential variant evaluates episodes `0..9999` in sorted episode order,
  one start per episode (step 0), with goal offset 25.
- Sequential results must be reported separately from the official random-start
  protocol results.
- **Status:** documented in `docs/SADL-FULL-TWOROOM-EVAL-PREP.md`; current
  sequential run uses `full10k_sequential/`.

---

## Entry template

```text
### FP-xxx / BAD-xxx / GAP-xxx — short title
- Type: false positive | protocol bad accept | true fault | infra gap
- Run:
- Time:
- Evidence:
- What happened:
- Root cause:
- Action / fix:
- Status:
```
