#!/bin/bash
# SVT-AV2 Check job: checks the machine and prepares the shared inputs of the run.
#   bash av2/ci_check.sh <run id>
# Tools, disk, memory and the clip library; avmdec (AVM_TAG, built once and cached) and the 30-frame clips (made
# once from the clip library and cached) in $SVT_CI_CACHE (default ~/svt_ci_cache; delete it to rebuild them).
set -euo pipefail
KIT=$(cd "$(dirname "$0")" && pwd)
ID=${1:?run id}
CACHE=${SVT_CI_CACHE:-$HOME/svt_ci_cache}
AVM_TAG=${AVM_TAG:-v1.0.0}
J=${BUILD_JOBS:-32}
SUM=${GITHUB_STEP_SUMMARY:-/dev/null}
MIN_DISK_GB=${MIN_DISK_GB:-50}
bad=0
row() { echo "| $1 | $2 | $3 |" | tee -a "$SUM"; [ "$3" = OK ] || bad=1; }
{ echo "### SVT-AV2 Check on ${SVT_LABEL:-$(hostname)}"; echo "| Check | Found | |"; echo "|---|---|---|"; } | tee -a "$SUM"
for t in git cmake make gcc g++ ninja nasm python3 flock md5sum; do
  if command -v $t >/dev/null; then row "$t" "$($t --version 2>&1 | head -1 | cut -c1-60)" OK
  else row "$t" "missing" FAIL; fi
done
for p in /home/svt_test/stream/weekend_run_set /home/CI_Script/scripts/tools/ffmpeg; do
  [ -e "$p" ] && row "clip library" "$p" OK || row "clip library" "$p missing" FAIL
done
mkdir -p "$CACHE/run-$ID/bin/rel" "$CACHE/run-$ID/bin/dbg"
free=$(df -BG --output=avail "$CACHE" | tail -1 | tr -dc 0-9)
[ "$free" -ge "$MIN_DISK_GB" ] && row "disk free" "${free} GB" OK || row "disk free" "${free} GB (want $MIN_DISK_GB)" FAIL
mem=$(awk '/MemTotal/ {printf "%d", $2/1048576}' /proc/meminfo)
[ "$mem" -ge 32 ] && row "memory" "${mem} GB, $(nproc) threads" OK || row "memory" "${mem} GB" FAIL
[ $bad = 0 ] || { echo "the machine is not ready"; exit 1; }

# one at a time per machine for the shared cache
exec 9> "$CACHE/.lock"
flock 9
AVM=$CACHE/avmdec-$AVM_TAG
if [ ! -x "$AVM" ]; then
  echo "== building avmdec $AVM_TAG"
  rm -rf "$CACHE/avm-src" "$CACHE/avm-build"
  git clone -q --depth 1 -b "$AVM_TAG" https://github.com/AOMediaCodec/avm.git "$CACHE/avm-src"
  # the flags of SVT-AV2's own CI (.github/workflows/basic.yml); CONFIG_AV2_ENCODER=0 avoids the TFLite dependency
  cmake -S "$CACHE/avm-src" -B "$CACHE/avm-build" -G Ninja -DCMAKE_BUILD_TYPE=Release -DCONFIG_AV2_ENCODER=0 \
    -DENABLE_TESTS=0 -DENABLE_DOCS=0 -DENABLE_TESTDATA=0 -DENABLE_EXAMPLES=1 -DENABLE_TOOLS=0 > "$CACHE/avm-build.log" 2>&1
  nice -n 10 cmake --build "$CACHE/avm-build" --target avmdec -j "$J" >> "$CACHE/avm-build.log" 2>&1
  cp "$(find "$CACHE/avm-build" -name avmdec -type f -perm -u+x | head -1)" "$AVM.tmp"
  mv "$AVM.tmp" "$AVM"
  rm -rf "$CACHE/avm-src" "$CACHE/avm-build"
fi
row "avmdec" "AVM $AVM_TAG, md5 $(md5sum < "$AVM" | cut -c1-8)" OK
echo "== clips"
mkdir -p "$CACHE/clips" "$CACHE/kit"
cp "$KIT"/prep_clips.sh "$KIT"/y4mtool.py "$KIT"/av1_clips.tsv "$CACHE/kit/"
ln -sfn "$CACHE/clips" "$CACHE/kit/clips"
(cd "$CACHE/kit" && bash prep_clips.sh)          # makes only the clips that are missing
n=$(python3 -c "import json,os,sys; c=json.load(open('$KIT/clips.json')); m=[v['file'] for v in c.values() if not os.path.exists(os.path.join('$CACHE/clips', v['file']))]; print(len(c)-len(m), 'of', len(c), *m[:5])")
case "$n" in *" of "*" "*) row "clips" "$n missing" FAIL ;; *) row "clips" "$n" OK ;; esac
flock -u 9
[ $bad = 0 ]
