#!/bin/bash
# SVT-AV2 Cleanup job: makes the machine ready for a new SVT-AV2 run.
#   bash av2/ci_cleanup.sh <run id>
# Kills SVT-AV2 encoders/decoders left by a cancelled run (only this user's: the CI user), deletes the binaries of
# earlier runs ($SVT_CI_CACHE/run-*) and the run folders of the old one-job-per-machine layout. Keeps the cache
# (avmdec, clips). Never touches /dev/shm or other users' processes.
set -uo pipefail
ID=${1:?run id}
CACHE=${SVT_CI_CACHE:-$HOME/svt_ci_cache}
ME=$(id -un)
SUM=${GITHUB_STEP_SUMMARY:-/dev/null}
mkdir -p "$CACHE"
echo "== ${SVT_LABEL:-$(hostname)}, user $ME, run $ID"
for p in svtav2 avmdec; do
  pids=$(pgrep -u "$ME" -x "$p" | tr '\n' ' ')
  if [ -n "$pids" ]; then echo "killing leftover $p of $ME: $pids"; kill -9 $pids 2>/dev/null; fi
done
for d in "$CACHE"/run-* "$HOME"/actions-runner-*/_work/SVT-Testing_CI/SVT-Testing_CI/run; do
  [ -e "$d" ] && [ "$d" != "$CACHE/run-$ID" ] && { echo "deleting $d ($(du -sh "$d" 2>/dev/null | cut -f1))"; rm -rf "$d"; }
done
mkdir -p "$CACHE/run-$ID" "$CACHE/slots"
{ echo "### SVT-AV2 Cleanup on ${SVT_LABEL:-$(hostname)}"
  echo "| | |"; echo "|---|---|"
  echo "| Disk free ($CACHE) | $(df -h --output=avail "$CACHE" | tail -1 | tr -d ' ') |"
  echo "| Memory available | $(awk '/MemAvailable/ {printf "%.0f GB", $2/1048576}' /proc/meminfo) |"
  echo "| Load (1/5/15 min) | $(cut -d' ' -f1-3 /proc/loadavg), $(nproc) threads |"
} | tee -a "$SUM"
