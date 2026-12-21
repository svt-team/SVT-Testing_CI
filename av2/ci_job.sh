#!/bin/bash
# One SVT-AV2 test job: runs one part of this machine's list (av2/ci_jobs.py) with runner.py, then summarizes it.
#   bash av2/ci_job.sh nightly|weekend|validate <runner label> <part> <run id> <job folder>
# nightly / weekend: 30 frames, every check; exit 1 if a case is not PASS.
# validate:          5 frames at M5, accept/reject only; exit 1 on an unexpected NOT PASS.
# The test jobs of a machine share it: at most SVT_SLOTS encodes at once over all of them (3/4 of the threads).
set -uo pipefail
KIT=$(cd "$(dirname "$0")" && pwd)
MODE=${1:?mode}; LABEL=${2:?label}; PART=${3:?part}; ID=${4:?run id}; D=${5:?job folder}
CACHE=${SVT_CI_CACHE:-$HOME/svt_ci_cache}
AVM=$CACHE/avmdec-${AVM_TAG:-v1.0.0}
SUM=${GITHUB_STEP_SUMMARY:-/dev/null}
H=$LABEL
# the run number shifts the clip rotation (every job of a run gets the same list; the next run takes the next clips)
if [ -n "${SVT_AV2_SEED:-}" ]; then python3 "$KIT/make_tests.py" --seed "$SVT_AV2_SEED" --quiet || exit 1; fi
rm -rf "$D"; mkdir -p "$D/bin"
cp "$KIT"/runner.py "$KIT"/summarize.py "$KIT"/cases.jsonl "$KIT"/clips.json "$D"/
ln -s "$CACHE/run-$ID/bin/rel" "$D/bin/rel"
ln -s "$CACHE/run-$ID/bin/dbg" "$D/bin/dbg"
ln -s "$AVM" "$D/bin/avmdec"
ln -s "$CACHE/clips" "$D/clips"
for b in rel dbg; do
  [ -x "$D/bin/$b/svtav2" ] || { echo "no $b svtav2 for run $ID on $H: the SVT-AV2 Build jobs did not finish"; exit 1; }
done
python3 "$KIT/ci_jobs.py" --mode "$MODE" --label "$LABEL" --part "$PART" --out "$D/part.txt" || exit 1
export SVT_SLOTS_DIR=$CACHE/slots SVT_SLOTS=${SVT_SLOTS:-$(( $(nproc) * 3 / 4 ))}
mkdir -p "$SVT_SLOTS_DIR"
cd "$D"
echo "$H: $MODE part $PART, $(wc -l < part.txt) cases, machine slots $SVT_SLOTS"
if [ "$MODE" = validate ]; then
  nice -n 5 python3 -u runner.py --list part.txt --validate --jobs "$SVT_SLOTS" 2>&1 | tee run.log
  # buffered_input #1 is --nb 30: rejected only because validate encodes 5 frames (it passes in the real runs)
  KNOWN='^buffered_input__p[0-5]__c480_yuv#1$'
  bad=$(awk '/^  NOT PASS/ {print $3}' run.log | grep -v -E "$KNOWN" || true)
  ok=0; grep -q '^DONE' run.log && [ -z "$bad" ] && ok=1
  { if [ $ok = 1 ]; then echo "## ✅ PASS: SVT-AV2 validate $PART on $H"; else echo "## ❌ FAIL: SVT-AV2 validate $PART on $H"; fi
    echo; grep '^DONE' run.log || echo "runner.py did not finish"; echo
    if [ -n "$bad" ]; then echo "Unexpected NOT PASS:"; echo '```'; echo "$bad"; echo '```'; else echo "No unexpected NOT PASS."; fi
  } >> "$SUM"
  touch .summary_done
  [ $ok = 1 ]
else
  nice -n 5 python3 -u runner.py --list part.txt --jobs "$SVT_SLOTS" 2>&1 | tee run.log
  python3 summarize.py --list part.txt --out . --title "SVT-AV2 $MODE $PART on $H" results
  rc=$?
  { python3 "$KIT/verdict.py" summary.csv "SVT-AV2 $MODE $PART on $H"; echo; cat summary.md; } >> "$SUM"
  touch .summary_done
  exit $rc
fi
