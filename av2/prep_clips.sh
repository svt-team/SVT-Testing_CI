#!/bin/bash
# Makes the test clips in $ROOT/clips from the CI clip library (read only); only the clips that are missing.
#   1. the clips of the SVT-AV1 tests (av1_clips.tsv): the first 30 frames; the .yuv clips wrapped as y4m
#   2. the AV2-only special clips, made from them: 4:2:2/4:4:4, multi-view, small sizes, raw .yuv copies, ...
set -euo pipefail
ROOT=$(cd "$(dirname "$0")" && pwd)
S=/home/svt_test/stream/weekend_run_set
FF=/home/CI_Script/scripts/tools/ffmpeg
T="python3 $ROOT/y4mtool.py"
C=$ROOT/clips
mkdir -p "$C"
cd "$C"
ff() { nice -n 10 "$FF" -hide_banner -loglevel error -y "$@"; }

# 1. SVT-AV1 clips (key, pool, file, w, h, bits, fps, sets, frames)
while IFS=$'\t' read -r key pool src w h bits fps sets n; do
  case "$key" in '#'* | '') continue ;; esac
  [ -s "$key.y4m" ] && continue
  case "$src" in
    *.y4m) $T cut "$S/$src" "$key.y4m" 0 "$n" ;;
    *.yuv) if [ "$bits" = 10 ]; then fmt=420p10; else fmt=420jpeg; fi
           $T wrapcut "$S/$src" "$key.y4m" "$w" "$h" "$fps" "$fmt" "$n" ;;
    *) echo "av1_clips.tsv: $src: not a .y4m or .yuv"; exit 1 ;;
  esac
done < "$ROOT/av1_clips.tsv"

# 2. AV2-only special clips (c480 = Sarnoff, c480r = RAND, c478_10 = BalloonFestival, c720 = LiveMusic, sc1080 = Slides1)
# 10-bit screen content at 720p, for the Debug build test
if [ ! -s sc720_10.y4m ]; then
  $T cut $S/8bit/Spreadsheet_1920x1080_30fps_8bit_420.y4m sheet1080.y4m 0 30
  ff -i sheet1080.y4m -vf scale=1280:720:flags=lanczos -pix_fmt yuv420p10le -strict -1 -f yuv4mpegpipe sc720_10.y4m
  rm sheet1080.y4m
fi
# small and odd sizes
for s in "200 100 177 145 o177x145" "300 200 66 34 o66x34" "400 200 16 16 t16x16" "400 200 8 8 t8x8" \
         "400 200 2 2 t2x2" "400 200 1 1 t1x1"; do
  set -- $s; [ -s $5.y4m ] || $T crop c480.y4m $5.y4m $1 $2 $3 $4
done
# content stress
[ -s black480.y4m ] || $T gen black480.y4m 852 480 30 black
[ -s noise480.y4m ] || $T gen noise480.y4m 852 480 30 noise
if [ ! -s scene480.y4m ]; then
  $T cut c480.y4m a15.y4m 0 15; $T cut c480r.y4m b15.y4m 0 15
  $T concat scene480.y4m a15.y4m b15.y4m && rm a15.y4m b15.y4m
fi
# 4:2:2 / 4:4:4
for f in "c480 yuv422p c480_422" "c480 yuv444p c480_444" "c480 yuv422p10le c480_422_10" "c480 yuv444p10le c480_444_10" \
         "c720 yuv422p c720_422" "c720 yuv444p10le c720_444_10" "sc1080 yuv444p sc1080_444"; do
  set -- $f; [ -s $3.y4m ] || ff -i $1.y4m -pix_fmt $2 -strict -1 -f yuv4mpegpipe $3.y4m
done
# multi-view (crops of the same picture, a few pixels apart)
[ -s mv2_480.y4m ] || $T views mv2_480.y4m 832 480 0,16 c480.y4m
[ -s mv3_480.y4m ] || $T views mv3_480.y4m 832 480 0,8,16 c480.y4m
[ -s mv4_480.y4m ] || $T views mv4_480.y4m 832 480 0,6,12,18 c480.y4m
[ -s mv2_478_10.y4m ] || $T views mv2_478_10.y4m 832 478 0,16 c478_10.y4m
[ -s mv2_720.y4m ] || $T views mv2_720.y4m 1248 720 0,16 c720.y4m
[ -s mv_v0.y4m ] || $T crop c480.y4m mv_v0.y4m 0 0 832 480
[ -s mv_v1.y4m ] || $T crop c480.y4m mv_v1.y4m 16 0 832 480
# raw yuv copies (raw input tests), --skip reference
[ -s c480.yuv ] || $T toyuv c480.y4m c480.yuv
[ -s c478_10.yuv ] || $T toyuv c478_10.y4m c478_10.yuv
[ -s c480_422.yuv ] || $T toyuv c480_422.y4m c480_422.yuv
[ -s c480_tail15.y4m ] || $T cut c480.y4m c480_tail15.y4m 15 15

for f in *.y4m; do $T info $f; done > clips_info.txt
md5sum *.y4m *.yuv > clips.md5
du -sh "$C"
echo "clips OK: $(ls *.y4m *.yuv | wc -l) files"
