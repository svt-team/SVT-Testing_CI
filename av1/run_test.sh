#!/bin/bash
# Runs one SVT-AV1 test (PyFeaturesControl.py) and keeps its output for the job summary (av1/job_summary.py).
#   bash ci/av1/run_test.sh "<test label>" python2 PyFeaturesControl.py -t ... -d ... -p ... -m ...
# The command runs exactly as given; its exit code is the step's exit code.
LABEL=$1; shift
R=${RUNNER_TEMP:-/tmp}/av1_results   # RUNNER_TEMP is emptied by the runner before every job
mkdir -p "$R"
n=$(ls "$R"/*.meta 2>/dev/null | wc -l | tr -d ' ')
f=$(printf '%s/%02d' "$R" $((n + 1)))
touch "$f.start"
{
  echo "label=$LABEL"
  echo "test=${test:-}"
  echo "debug=${debug:-0}"
  echo "params=${special_param:-}"
  echo "host=$(hostname)"
  echo "start=$(date +%s)"
} > "$f.meta"
"$@" 2>&1 | tee "$f.log"
rc=${PIPESTATUS[0]}
{
  echo "end=$(date +%s)"
  echo "rc=$rc"
  echo "bins=$(find bitstreams -name '*.bin' -newer "$f.start" 2>/dev/null | wc -l | tr -d ' ')"
} >> "$f.meta"
exit "$rc"
