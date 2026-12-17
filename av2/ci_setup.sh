#!/bin/bash
# Prepares one machine's SVT-AV2 run folder for runner.py:
#   the kit files, avmdec (AVM_TAG, built once and cached), the 30-frame test clips (made once from the CI clip
#   library and cached), and svtav2 Release + Debug built (static) from the SVT-AV2 source folder.
#
#   bash av2/ci_setup.sh <svt-av2 source folder> <run folder>
#
# Cache: $SVT_CI_CACHE (default ~/svt_ci_cache); delete it to rebuild avmdec and the clips.
set -euo pipefail
KIT=$(cd "$(dirname "$0")" && pwd)
SRC=$(cd "${1:?svt-av2 source folder}" && pwd)
RUN=${2:?run folder}
CACHE=${SVT_CI_CACHE:-$HOME/svt_ci_cache}
AVM_TAG=${AVM_TAG:-v1.0.0}
J=${BUILD_JOBS:-32}

rm -rf "$RUN"
mkdir -p "$RUN/bin/rel" "$RUN/bin/dbg" "$CACHE"
RUN=$(cd "$RUN" && pwd)
cp "$KIT"/runner.py "$KIT"/summarize.py "$KIT"/cases.jsonl "$KIT"/clips.json "$KIT"/prep_clips.sh "$KIT"/y4mtool.py "$RUN"/
cp -r "$KIT"/split_* "$RUN"/
chmod +x "$RUN"/*.sh

# one setup at a time per machine for the shared cache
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
ln -s "$AVM" "$RUN/bin/avmdec"
echo "avmdec: $AVM_TAG ($(md5sum < "$AVM" | cut -c1-8))"

echo "== clips"
mkdir -p "$CACHE/clips"
ln -s "$CACHE/clips" "$RUN/clips"
(cd "$RUN" && ./prep_clips.sh)          # makes only the clips that are missing
flock -u 9

echo "== building svtav2 from $SRC ($(git -C "$SRC" rev-parse --short=9 HEAD 2>/dev/null || echo '?'))"
for t in Release Debug; do
  nice -n 10 cmake -S "$SRC" -B "$SRC/Build/$t" -G "Unix Makefiles" -DCMAKE_BUILD_TYPE=$t -DBUILD_SHARED_LIBS=OFF \
    -DBUILD_TESTING=OFF -DEXCLUDE_HASH=ON > "$RUN/build_$t.log" 2>&1 || { tail -30 "$RUN/build_$t.log"; exit 1; }
  nice -n 10 cmake --build "$SRC/Build/$t" -j "$J" >> "$RUN/build_$t.log" 2>&1 || { tail -30 "$RUN/build_$t.log"; exit 1; }
done
cp "$SRC/Bin/Release/svtav2" "$RUN/bin/rel/svtav2"
cp "$SRC/Bin/Debug/svtav2" "$RUN/bin/dbg/svtav2"
for b in rel dbg; do
  echo "$b: $("$RUN/bin/$b/svtav2" --version 2>&1 | head -1), $(ldd "$RUN/bin/$b/svtav2" | grep -c -i svt) svt shared libs (want 0)"
done
echo SETUP_DONE
