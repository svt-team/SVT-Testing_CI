#!/bin/bash
# SVT-AV2 Build job: builds svtav2 (static) and checks it with one short encode decoded by avmdec.
#   bash av2/ci_build.sh <svt-av2 source folder> Release|Debug <run id>
# The binary goes to $SVT_CI_CACHE/run-<run id>/bin/rel|dbg, where the test jobs of the run (other runner
# folders of the same machine) take it.
set -euo pipefail
SRC=$(cd "${1:?svt-av2 source folder}" && pwd)
T=${2:?Release or Debug}
ID=${3:?run id}
CACHE=${SVT_CI_CACHE:-$HOME/svt_ci_cache}
AVM=$CACHE/avmdec-${AVM_TAG:-v1.0.0}
J=${BUILD_JOBS:-32}
SUM=${GITHUB_STEP_SUMMARY:-/dev/null}
B=$([ "$T" = Debug ] && echo dbg || echo rel)
OUT=$CACHE/run-$ID/bin/$B
[ -d "$CACHE/run-$ID" ] || { echo "no $CACHE/run-$ID: the Check job did not run"; exit 1; }
mkdir -p "$OUT"
LOG=$PWD/build_$T.log
echo "== building svtav2 $T from $(git -C "$SRC" rev-parse --short=9 HEAD)"
nice -n 10 cmake -S "$SRC" -B "$SRC/Build/$T" -G "Unix Makefiles" -DCMAKE_BUILD_TYPE=$T -DBUILD_SHARED_LIBS=OFF \
  -DBUILD_TESTING=OFF -DEXCLUDE_HASH=ON > "$LOG" 2>&1 || { tail -40 "$LOG"; exit 1; }
nice -n 10 cmake --build "$SRC/Build/$T" -j "$J" >> "$LOG" 2>&1 || { tail -40 "$LOG"; exit 1; }
grep -i -E 'warning:' "$LOG" | sort -u | head -20 || true
cp "$SRC/Bin/$T/svtav2" "$OUT/svtav2.tmp" && mv "$OUT/svtav2.tmp" "$OUT/svtav2"
libs=$(ldd "$OUT/svtav2" | grep -c -i svt || true)
[ "$libs" = 0 ] || { echo "svtav2 links $libs SVT shared libraries (want a static build)"; exit 1; }

# smoke check: 5 frames of the 240p clip (mozzoom, SVT-AV1 8bit set) at M5, decoded by avmdec, decode = reconstruction
W=$(mktemp -d)
"$OUT/svtav2" -i "$CACHE/clips/mozzoom_240p.y4m" -b "$W/out.ivf" -n 5 --progress 0 --preset 5 -o "$W/recon.yuv" > "$W/enc.log" 2>&1 \
  || { cat "$W/enc.log"; echo "the smoke encode failed"; exit 1; }
"$AVM" --rawvideo --skip-film-grain -o "$W/dec.yuv" "$W/out.ivf" > "$W/dec.log" 2>&1 || { cat "$W/dec.log"; exit 1; }
r=$(md5sum < "$W/recon.yuv" | cut -c1-8); d=$(md5sum < "$W/dec.yuv" | cut -c1-8)
rm -rf "$W"
{ echo "### SVT-AV2 Build $T on ${SVT_LABEL:-$(hostname)}"
  echo "| | |"; echo "|---|---|"
  echo "| Commit | \`$(git -C "$SRC" rev-parse --short=9 HEAD)\` $(git -C "$SRC" log -1 --format=%s | sed 's/|/\\|/g') |"
  echo "| Version | $("$OUT/svtav2" --version 2>&1 | head -1) |"
  echo "| Static | yes (no SVT shared library) |"
  echo "| Smoke check | 5 frames 240p M5: recon $r, avmdec $d $([ "$r" = "$d" ] && echo '= match' || echo '**MISMATCH**') |"
} | tee -a "$SUM"
[ "$r" = "$d" ]
