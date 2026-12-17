#!/bin/bash
# Runs this machine's part of an SVT-AV2 list with runner.py, then summarizes it.
#
#   bash ci_run.sh <run folder> nightly|weekend|validate
#
# nightly / weekend: the cases of split_<mode>_4m/<hostname>.txt, 30 frames; exit 1 if a case is not PASS.
# validate:          every case at 5 frames and M5, accept/reject only (~45 min); exit 1 on an unexpected NOT PASS.
set -uo pipefail
RUN=$(cd "${1:?run folder}" && pwd)
MODE=${2:?nightly, weekend or validate}
J=${TEST_JOBS:-30}
H=$(hostname)
SUM=${GITHUB_STEP_SUMMARY:-/dev/null}
cd "$RUN"

case "$MODE" in
  validate)
    nice -n 5 python3 -u runner.py --list all --validate --jobs "$J" 2>&1 | tee run.log
    # buffered_input #1 is --nb 30: rejected only because validate encodes 5 frames (it passes in the real runs)
    KNOWN='^buffered_input__p[0-5]__c480_yuv#1$'
    bad=$(awk '/^  NOT PASS/ {print $3}' run.log | grep -v -E "$KNOWN" || true)
    { echo "### SVT-AV2 validate on $H"; grep '^DONE' run.log; echo
      if [ -n "$bad" ]; then echo "Unexpected NOT PASS:"; echo '```'; echo "$bad"; echo '```'; else echo "No unexpected NOT PASS."; fi
    } >> "$SUM"
    grep -q '^DONE' run.log && [ -z "$bad" ]
    ;;
  nightly|weekend)
    L=split_${MODE}_4m/$H.txt
    [ -f "$L" ] || { echo "no $L: $H has no part in the $MODE list"; exit 1; }
    nice -n 5 python3 -u runner.py --list "$L" --jobs "$J" 2>&1 | tee run.log
    python3 summarize.py --list "$L" --out . --title "SVT-AV2 $MODE on $H" results
    rc=$?
    cat summary.md >> "$SUM"
    exit $rc
    ;;
  *) echo "unknown mode $MODE"; exit 2;;
esac
