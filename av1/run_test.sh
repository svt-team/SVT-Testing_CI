#!/bin/bash
# Runs one SVT-AV1 test (PyFeaturesControl.py) and keeps its output for the job summary (av1/job_summary.py).
#   bash ci/av1/run_test.sh "<test label>" python2 PyFeaturesControl.py -t ... -d ... -p ... -m ...
# The command runs exactly as given; its exit code is the step's exit code, except that a step where
# av1/hang_watch.py found and killed a hung encode fails.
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
  echo "start=$(date +%s)"
} > "$f.meta"
# hang detector (Linux): finds encodes of this runner folder that stopped working, logs them and kills them
W=
if [ -d /proc/self/task ] && command -v python3 >/dev/null; then
  python3 "$(dirname "$0")/hang_watch.py" "$PWD" "$f" $$ &
  W=$!
fi
"$@" 2>&1 | tee -a "$f.log"
rc=${PIPESTATUS[0]}
[ -n "$W" ] && kill $W 2>/dev/null
hung=0; [ -s "$f.hang" ] && hung=$(wc -l < "$f.hang" | tr -d ' ')
[ "$hung" -gt 0 ] && [ "$rc" -eq 0 ] && rc=1   # a hung encode was killed: the test did not really pass
{
  echo "end=$(date +%s)"
  echo "rc=$rc"
  echo "hung=$hung"
  echo "bins=$(find bitstreams -name '*.bin' -newer "$f.start" 2>/dev/null | wc -l | tr -d ' ')"
} >> "$f.meta"
exit "$rc"
