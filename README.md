# SVT stability tests

Nightly and weekend stability tests of [SVT-AV1](https://github.com/AOMediaCodec/SVT-AV1) and
[SVT-AV2](https://github.com/AOMediaCodec/SVT-AV2) on self-hosted runners: 5 Linux machines (labels Ubuntu10-14, 4
runners each) and a Mac (label R2R-Macos1, SVT-AV1 Mac jobs only).

## Start a run

**[▶ Open the run page](https://github.com/svt-team/SVT-Testing_CI/actions/workflows/stability.yml)**, then
**Run workflow** (top right of the list) and pick:

| Field | What to put |
|---|---|
| Run | nightly / weekend / quick check, for SVT-AV1, SVT-AV2 or both |
| SVT-AV1 branch, tag or commit | `main` by default |
| SVT-AV1 pull request number | optional: tests that pull request instead of the branch (nightly/weekend) |
| SVT-AV2 branch, tag or commit | `master` by default |
| Run the SVT-AV1 Mac jobs (R2R-Macos1) | on by default |
| Quick check machine | only used by the quick checks |

Then the green **Run workflow** button. The first job of the run, *What this run tests*, shows the exact commits and
machines (and stops the run if a branch or commit does not exist); every job of the run tests those commits, even if
the branch moves while it runs. Runs go one at a time: a second one waits until the first ends.

## Stop a run

Open the run (Actions -> the run) and click **Cancel workflow**, top right. The runners kill the jobs' processes on
the machines. A single job can be re-run from its own page.

## Run codes

| Code | Run |
|---|---|
| 0A1 / 0A2 / 0A0 | nightly: SVT-AV1 / SVT-AV2 / both |
| 1A1 / 1A2 / 1A0 | weekend: SVT-AV1 / SVT-AV2 / both |
| QA1 / QA2 / QA0 | quick check on one machine: SVT-AV1 / SVT-AV2 / both |

SVT-AV2 runs like SVT-AV1, job by job, on each of its machines:

1. **SVT-AV2 Cleanup**: kills SVT-AV2 processes left by a cancelled run, deletes the binaries of earlier runs.
2. **SVT-AV2 Check**: tools, disk, memory, clip library; avmdec and the 30-frame clips (cached, ~20 GB).
3. **SVT-AV2 Build Release** and **Build Debug** (static), each checked with a short encode decoded by avmdec.
4. **The test jobs**: one per test group (R2R, RateControl, Tools, GOP, ...; the big groups in parts, about 17
   jobs per machine), 4 at a time on the machine's 4 runners, sharing its cores and memory. Each job has its own
   table of cases and its own artifact.

Steps 1-3 start with the run. With 0A0 and 1A0 the test jobs of a machine start as soon as that machine's own
SVT-AV1 jobs are done (pass or fail), and Ubuntu13, which has no SVT-AV1 job, starts at once: a machine never
runs the two test sets together, and no machine waits for the slowest one. With QA0 the SVT-AV2 tests start when
the SVT-AV1 quick check is done (same machine).

| Run | SVT-AV1 | SVT-AV2 |
|---|---|---|
| nightly | 223 GitLab nightly jobs on Ubuntu10, 11, 12, 14 + 3 Mac jobs, ~16 h | M0-M5, 3250 cases on Ubuntu11-14, ~12 h per machine (with SVT-AV1: all done ~18 h) |
| weekend | 16 lanes on Ubuntu10, 11, 12, 14 + Mac, ~31 h | M0-M5, 6369 cases (twice the clips per test) on Ubuntu11-14, ~24 h per machine (with SVT-AV1: all done ~45 h) |
| quick | Cleanup, builds, 4 short lanes + Mac, ~1 h | every case of the nightly list at 5 frames and M5, accept/reject only, ~45 min |

## Layout

- `.github/workflows/stability.yml`: the run form and dispatcher (the only workflow started by hand).
- `.github/workflows/av1-nightly.yml`, `av1-weekend.yml`, `av1-quick-check.yml`: SVT-AV1, translated from the
  GitLab CI (aom-testing ci-build-testing 0fc9092); the tests are PyFeaturesControl.py in /home/CI_Script.
- `.github/workflows/av2-prep.yml` (Cleanup, Check, Builds), `av2-test.yml` (the test jobs of one machine),
  `av2-summary.yml` (all machines): SVT-AV2; bitstreams are decoded with avmdec from AVM v1.0.0.
- `av2/`: the SVT-AV2 tests. `make_tests.py` writes `cases.jsonl` and the per-machine splits (`split_*_4m/`);
  `TESTS_weekend.md` / `TESTS_nightly.md` list them (run number 0). Clips: the clips of the SVT-AV1 tests,
  `av1_clips.tsv` (made by `av1_clip_list.py` from PyFeaturesControl.py; .yuv clips are wrapped as y4m, 4K left
  out), rotating from test to test; the run number shifts the rotation, so successive runs go through all of
  them. AV2-only clips (4:2:2/4:4:4, multi-view, small sizes, raw .yuv input) are made from SVT-AV1 clips. `ci_cleanup.sh`, `ci_check.sh` (avmdec and the 30-frame
  clips are cached in `~/svt_ci_cache`), `ci_build.sh` are the first jobs; `ci_jobs.py` cuts a machine's list into
  test jobs, `ci_job.sh` runs one with `runner.py`; `summarize.py` aggregates (r2r and compare cases check md5s
  across their runs).
- `runners/setup_runners.sh`, `runners/setup_runner_mac.sh`: install the runners, or move them here from another
  repo (`sudo bash setup_runners.sh <label>` on each Linux machine, `sudo bash setup_runner_mac.sh` on the Mac).

## Results

Every job's summary (the job page, or the run page: GitHub shows a few summaries and a *Load summary* link for
the others) starts with **✅ PASS** or **❌ FAIL**:

- SVT-AV1 test jobs: a table of the job's tests (result, build, presets, encodes, time) and, for each failed test,
  why: crash, run-to-run mismatch, bad decode, bitrate deviation, PSNR, missing clips or a script error, with the
  bitstreams and command lines PyFeaturesControl.py reported (`av1/run_test.sh`, `av1/job_summary.py`).
- SVT-AV2 test jobs: how many cases passed, then the table of the cases that did not, with the reason and the
  command line (`av2/verdict.py`, `av2/summarize.py`).
- Cleanup, Check and Build jobs: on a failure, the error lines and the last lines of the output
  (`av1/job_result.sh`). A job stopped by a timeout or a cancel says so, with the last lines of its output.

The `SVT-AV2 summary (all machines)` job has the table of all machines and fails if a case is not PASS. SVT-AV2
artifacts: `av2-<run>-<label>-<part>` (results, logs, the work folders of failed cases) and `av2-<run>-summary`
(summary.md, summary.csv).
