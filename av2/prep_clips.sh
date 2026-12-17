#!/bin/bash
# Makes the 30-frame test clips in $ROOT/clips from the CI clip library (read only).
set -euo pipefail
ROOT=$(cd "$(dirname "$0")" && pwd)
S=/home/inteladmin/stream/weekend_run_set
FF=/home/CI_Script/scripts/tools/ffmpeg
T="python3 $ROOT/y4mtool.py"
C=$ROOT/clips
mkdir -p "$C"
cd "$C"
ff() { nice -n 10 "$FF" -hide_banner -loglevel error -y "$@"; }
cut() { [ -s "$2" ] || $T cut "$1" "$2" "${3:-0}" "${4:-30}"; }

# natural 8-bit / 10-bit
cut $S/8bit/Sarnoff_852x480_8bit_60Hz_P420_100frame.y4m c480.y4m
cut $S/8bit/RAND_852x480_8bit_30Hz_P420_100frame.y4m c480r.y4m
cut $S/8bit/LiveMusic_1080P-14af_horizontal_clip_0_k_6_1280x720.y4m c720.y4m
cut $S/8bit/Netflix_BoxingPractice_1920x1080_8bit_60Hz_P420.y4m c1080.y4m
cut $S/10bit/BalloonFestival_854x478_24fps_10bit.y4m c478_10.y4m
# extra low-resolution clips (rotated with c480/c480r/c478_10)
if [ ! -s c360.y4m ]; then
  $T wrap $S/8bit/station2_360p25_60f.yuv st2_full.y4m 640 360 25 420jpeg
  $T cut st2_full.y4m c360.y4m 0 30 && rm st2_full.y4m
fi
cut $S/8bit/mozzoom_240p.y4m c240.y4m
if [ ! -s c360_10.y4m ]; then
  $T wrap $S/10bit/red_kayak_360p_60f_10bit.yuv kayak_full.y4m 640 360 60 420p10
  $T cut kayak_full.y4m c360_10.y4m 0 30 && rm kayak_full.y4m
fi
[ -s c720_10.y4m ] || ff -i c720.y4m -pix_fmt yuv420p10le -strict -1 -f yuv4mpegpipe c720_10.y4m
if [ ! -s c1080_10.y4m ]; then
  $T wrap $S/10bit/Netflix_Boat_1920x1080_60fps_8bit_420_60f_10bit.yuv boat_full.y4m 1920 1080 60 420p10
  $T cut boat_full.y4m c1080_10.y4m 0 30 && rm boat_full.y4m
fi
# screen content
cut $S/sc_test_set/Slides1_1920x1080_30fps_8bit_420.y4m sc1080.y4m
cut $S/sc_test_set/MobileDeviceScreenSharing_1080p.y4m sc1080b.y4m
if [ ! -s sc720_10.y4m ]; then
  cut $S/sc_test_set/Spreadsheet_1920x1080_30fps_8bit_420.y4m sheet1080.y4m
  ff -i sheet1080.y4m -vf scale=1280:720:flags=lanczos -pix_fmt yuv420p10le -strict -1 -f yuv4mpegpipe sc720_10.y4m
  rm sheet1080.y4m
fi
# portrait, tiny
cut $S/8bit/VerticalVideo_360P-52c1.y4m vert360.y4m
cut $S/8bit/Vertical_Frog_24p_1080x1920.y4m vert1080.y4m
cut $S/8bit/Meridian_UHD4k5994_HDR_P3PQ_1920x1080_8_128x64.y4m t128x64.y4m
cut $S/8bit/Meridian_UHD4k5994_HDR_P3PQ_1920x1080_8_64x128.y4m t64x128.y4m
for s in "200 100 177 145 o177x145" "300 200 66 34 o66x34" "400 200 16 16 t16x16" "400 200 8 8 t8x8" \
         "400 200 2 2 t2x2" "400 200 1 1 t1x1"; do
  set -- $s; [ -s $5.y4m ] || $T crop c480.y4m $5.y4m $1 $2 $3 $4
done
# content stress, still
[ -s black480.y4m ] || $T gen black480.y4m 852 480 30 black
[ -s noise480.y4m ] || $T gen noise480.y4m 852 480 30 noise
cut $S/8bit/corrupted_source_852x480_100frame.y4m corrupt480.y4m
if [ ! -s scene480.y4m ]; then
  $T cut c480.y4m a15.y4m 0 15; $T cut c480r.y4m b15.y4m 0 15
  $T concat scene480.y4m a15.y4m b15.y4m && rm a15.y4m b15.y4m
fi
cut $S/all_intra/BlueSky_360p25.y4m still360.y4m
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
# raw yuv copies, --skip reference
[ -s c480.yuv ] || $T toyuv c480.y4m c480.yuv
[ -s c478_10.yuv ] || $T toyuv c478_10.y4m c478_10.yuv
[ -s c480_422.yuv ] || $T toyuv c480_422.y4m c480_422.yuv
[ -s c480_tail15.y4m ] || $T cut c480.y4m c480_tail15.y4m 15 15

for f in *.y4m; do $T info $f; done > clips_info.txt
md5sum *.y4m *.yuv > clips.md5
du -sh "$C"
echo "clips OK: $(ls *.y4m *.yuv | wc -l) files"
