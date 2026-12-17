# SVT stability tests

Nightly and weekend stability tests of [SVT-AV1](https://github.com/AOMediaCodec/SVT-AV1) and
[SVT-AV2](https://github.com/AOMediaCodec/SVT-AV2) on self-hosted runners: supermicro1-5 (labels Ubuntu10-14, 4
runners each) and the Mac mini jimmy (label R2R-Macos1, SVT-AV1 Mac jobs only).

## Running

Actions -> **Stability tests** -> Run workflow, with a run code. Runs are started by hand only, one at a time.

| Code | Run |
|---|---|
| 0A1 / 0A2 / 0A0 | nightly: SVT-AV1 / SVT-AV2 / both |
| 1A1 / 1A2 / 1A0 | weekend: SVT-AV1 / SVT-AV2 / both |
| QA1 / QA2 / QA0 | quick check on one machine: SVT-AV1 / SVT-AV2 / both |

With A0, SVT-AV2 starts when SVT-AV1 is done, so the two never share the machines.

| Run | SVT-AV1 | SVT-AV2 |
|---|---|---|
| nightly | 223 GitLab nightly jobs on supermicro1, 2, 3, 5 + 3 Mac jobs, ~16 h | M2 + M5, 1128 cases on supermicro2-5, ~1.5 h |
| weekend | 16 lanes on supermicro1, 2, 3, 5 + Mac, ~31 h | M0-M5, 3250 cases on supermicro2-5, ~9 h (one Debug M0 case ~15 h) |
| quick | Cleanup, builds, 4 short lanes + Mac, ~1 h | every case at 5 frames and M5, accept/reject only, ~45 min |

Inputs: the SVT-AV1 ref (or pull request number), the SVT-AV2 ref, whether to run the Mac jobs, and the quick-check
machine.

## Layout

- `.github/workflows/stability.yml`: the run-code dispatcher (the only workflow started by hand).
- `.github/workflows/av1-nightly.yml`, `av1-weekend.yml`, `av1-quick-check.yml`: SVT-AV1, translated from the
  GitLab CI (aom-testing ci-build-testing 0fc9092); the tests are PyFeaturesControl.py in /home/CI_Script.
- `.github/workflows/av2.yml`: SVT-AV2. Each machine builds SVT-AV2 Release + Debug (static) and runs its part of
  the list with `av2/runner.py`; bitstreams are decoded with avmdec from AVM v1.0.0.
- `av2/`: the SVT-AV2 tests. `make_tests.py` writes `cases.jsonl` and the per-machine splits (`split_*_4m/`);
  `TESTS_weekend.md` / `TESTS_nightly.md` list them. `ci_setup.sh` prepares a machine (avmdec and the 30-frame
  clips are cached in `~/svt_ci_cache`), `ci_run.sh` runs and summarizes, `summarize.py` aggregates (r2r and
  compare cases check md5s across their runs).
- `runners/setup_runners.sh`, `runners/setup_runner_mac.sh`: install the runners, or move them here from another
  repo (`sudo bash setup_runners.sh` on each supermicro, `sudo bash setup_runner_mac.sh` on jimmy).

## SVT-AV2 results

Each machine's job summary has its table; the `SVT-AV2 <run> summary` job has the table of all machines and
fails if a case is not PASS. Artifacts: `av2-<run>-<label>` (results, logs, the work folders of failed cases) and
`av2-<run>-summary` (summary.md, summary.csv).
