# SVT stability tests

Nightly and weekend stability tests of [SVT-AV1](https://github.com/AOMediaCodec/SVT-AV1) and
[SVT-AV2](https://github.com/AOMediaCodec/SVT-AV2) on self-hosted runners: supermicro1-5 (labels Ubuntu10-14, 4
runners each) and the Mac mini jimmy (label R2R-Macos1, SVT-AV1 Mac jobs only).

## Start a run

**[▶ Open the run page](https://github.com/svt-team/SVT-Testing_CI/actions/workflows/stability.yml)**, then
**Run workflow** (top right of the list) and pick:

| Field | What to put |
|---|---|
| Run | nightly / weekend / quick check, for SVT-AV1, SVT-AV2 or both |
| SVT-AV1 branch, tag or commit | `main` by default |
| SVT-AV1 pull request number | optional: tests that pull request instead of the branch (nightly/weekend) |
| SVT-AV2 branch, tag or commit | `master` by default |
| Run the SVT-AV1 Mac jobs (jimmy) | on by default |
| Quick check machine | only used by the quick checks |

Then the green **Run workflow** button. The first job of the run, *What this run tests*, shows the exact commits and
machines (and stops the run if a branch or commit does not exist); every job of the run tests those commits, even if
the branch moves while it runs. Runs go one at a time: a second one waits until the first ends.

**SVT-AV1 runs empty `/dev/shm/bitstreams`** on the machines they use (supermicro1, 2, 3 and 5, or the quick-check
machine): check nobody needs it first.

## Stop a run

Open the run (Actions -> the run) and click **Cancel workflow**, top right. The runners kill the jobs' processes on
the machines. A single job can be re-run from its own page.

## Run codes

| Code | Run |
|---|---|
| 0A1 / 0A2 / 0A0 | nightly: SVT-AV1 / SVT-AV2 / both |
| 1A1 / 1A2 / 1A0 | weekend: SVT-AV1 / SVT-AV2 / both |
| QA1 / QA2 / QA0 | quick check on one machine: SVT-AV1 / SVT-AV2 / both |

With 0A0 and 1A0, each machine starts SVT-AV2 as soon as its own SVT-AV1 jobs are done (pass or fail), and
supermicro4, which has no SVT-AV1 job, starts at once: a machine never runs the two together, and no machine waits
for the slowest one. With QA0, SVT-AV2 starts when SVT-AV1 is done (same machine).

| Run | SVT-AV1 | SVT-AV2 |
|---|---|---|
| nightly | 223 GitLab nightly jobs on supermicro1, 2, 3, 5 + 3 Mac jobs, ~16 h | M2 + M5, 1128 cases on supermicro2-5, ~1.5 h |
| weekend | 16 lanes on supermicro1, 2, 3, 5 + Mac, ~31 h | M0-M5, 3250 cases on supermicro2-5, ~9 h (one Debug M0 case ~15 h) |
| quick | Cleanup, builds, 4 short lanes + Mac, ~1 h | every case at 5 frames and M5, accept/reject only, ~45 min |

## Layout

- `.github/workflows/stability.yml`: the run form and dispatcher (the only workflow started by hand).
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
