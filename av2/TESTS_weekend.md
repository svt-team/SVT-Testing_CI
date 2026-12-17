# SVT-AV2 stability run (weekend list: M0, M1, M2, M3, M4, M5)

Encoder: SVT-AV2 master (built Release and Debug on each machine). Decoder: libavm `avmdec` v1.0.0 (the AV2 reference decoder; the same version SVT-AV2's own CI uses).

Every encode is 30 frames (multi-view: 30 time instants), on 1 to 3 clips per test. The low-resolution clips rotate from test to test (8-bit: c480, c360, c480r, c240; 10-bit: c478_10, c360_10). 360 tests, 3250 cases, about 4634 encodes, split over the supermicro machines.

Base command: `svtav2 -i <clip> -b out.ivf -n 30 --progress 0 --preset <P> <options> -o recon.yuv`

## Checks

| Check | Pass when |
|---|---|
| conform | the encode succeeds and avmdec decodes the stream to exactly the encoder's reconstruction (bit-exact) |
| r2r | 6 identical encodes give the same bitstream md5; run 1 is also checked for conformance |
| compare | every variant gives the same bitstream (for --obu/--ivf: the same decoded pictures); variant 1 conform |
| reject | the encoder refuses the command line with an error: exit code 1-127, no crash signal, no bitstream |
| nocrash | conform, or a clean rejection: never a crash or a hang |
| multipass | `--pass 1` then `--pass 2` with the same `--stats` file; pass 2 conform |

A crash (signal), a hang (timeout: 2 h; 4 h at M0; 6 h for the Debug build, 24 h at M0/M1), a decode error or a recon/decode mismatch fails any test. Some tests also require a warning in the encoder output (column Warn).

## Clips

| Clip | Content |
|---|---|
| `c480` | Sarnoff 852x480 8-bit natural, 852x480 |
| `c480r` | RAND 852x480 8-bit (high-detail synthetic), 852x480 |
| `c360` | station2 640x360 8-bit natural, 640x360 |
| `c240` | mozzoom 426x240 8-bit (zoom motion), 426x240 |
| `c720` | LiveMusic UGC 1280x720 8-bit, 1280x720 |
| `c1080` | Netflix BoxingPractice 1920x1080 8-bit, 1920x1080 |
| `c478_10` | BalloonFestival 854x478 10-bit (odd height), 854x478 |
| `c360_10` | red_kayak 640x360 10-bit natural, 640x360 |
| `c720_10` | LiveMusic 1280x720 converted to 10-bit, 1280x720 |
| `c1080_10` | Netflix Boat 1920x1080 10-bit, 1920x1080 |
| `sc1080` | Slides1 1920x1080 8-bit screen content, 1920x1080 |
| `sc1080b` | MobileDeviceScreenSharing 1920x1080 8-bit screen content, 1920x1080 |
| `sc720_10` | Spreadsheet 1280x720 converted to 10-bit screen content, 1280x720 |
| `vert360` | VerticalVideo 202x360 (portrait, odd width/2), 202x360 |
| `vert1080` | Vertical Frog 1080x1920 (portrait), 1080x1920 |
| `t128x64` | 128x64 tiny, 128x64 |
| `t64x128` | 64x128 tiny, 64x128 |
| `o177x145` | 177x145 odd size (crop of c480), 177x145 |
| `o66x34` | 66x34 odd size, 66x34 |
| `t16x16` | 16x16, 16x16 |
| `t8x8` | 8x8, 8x8 |
| `t2x2` | 2x2, 2x2 |
| `t1x1` | 1x1 (4:2:0 with odd size), 1x1 |
| `black480` | flat black 852x480, 852x480 |
| `noise480` | random noise 852x480, 852x480 |
| `scene480` | 15 frames Sarnoff + 15 frames RAND (hard scene cut), 852x480 |
| `corrupt480` | corrupted_source 852x480 from the AV1 junk test, 852x480 |
| `still360` | BlueSky 360p (still image tests, 1 frame used), 640x360 |
| `c480_422` | c480 as 4:2:2 8-bit, 852x480 |
| `c480_444` | c480 as 4:4:4 8-bit, 852x480 |
| `c480_422_10` | c480 as 4:2:2 10-bit, 852x480 |
| `c480_444_10` | c480 as 4:4:4 10-bit, 852x480 |
| `c720_422` | c720 as 4:2:2 8-bit, 1280x720 |
| `c720_444_10` | c720 as 4:4:4 10-bit, 1280x720 |
| `sc1080_444` | Slides1 as 4:4:4 8-bit (screen content), 1920x1080 |
| `mv2_480` | 2 views interleaved (c480 crops, 16 px apart), 832x480 |
| `mv3_480` | 3 views interleaved, 832x480 |
| `mv4_480` | 4 views interleaved, 832x480 |
| `mv2_478_10` | 2 views interleaved, 10-bit (c478_10 crops), 832x478 |
| `mv2_720` | 2 views interleaved (c720 crops), 1248x720 |
| `c480_yuv` | c480 as raw .yuv, 852x480 |
| `c478_10_yuv` | c478_10 as raw .yuv, 854x478 |
| `c480_422_yuv` | c480 4:2:2 raw .yuv, 852x480 |
| `c480_tail15` | frames 15-29 of c480 (reference for --skip 15), 852x480 |

## R2R (20 tests)

| Test | Check | Options | Presets | Clips | Warn |
|---|---|---|---|---|---|
| r2r_ra_crf_default_lp | r2r | `(defaults)` | M0,M1,M2,M3,M4,M5 | c480, c478_10 |  |
| r2r_ra_crf_lp1 | r2r | `--lp 1` | M0,M1,M2,M3,M4,M5 | c360, c360_10 |  |
| r2r_ra_crf_lp6 | r2r | `--lp 6` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 |  |
| r2r_ra_cqp | r2r | `--aq-mode 0 -q 120` | M0,M1,M2,M3,M4,M5 | c240, c360_10 |  |
| r2r_vbr_1pass | r2r | `--rc 1 --tbr 1000` | M0,M1,M2,M3,M4,M5 | c480, c478_10 |  |
| r2r_vbr_2pass | r2r | `--passes 2 --rc 1 --tbr 1000` | M0,M1,M2,M3,M4,M5 | c360, c360_10 |  |
| r2r_capped_crf | r2r | `--mbr 1500` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 |  |
| r2r_ld_cbr | r2r | `--pred-struct 1 --rc 2 --tbr 1000` | M0,M1,M2,M3,M4,M5 | c240, c360_10 | experimental |
| r2r_ld_crf | r2r | `--pred-struct 1` | M0,M1,M2,M3,M4,M5 | c480, c478_10 | experimental |
| r2r_ai | r2r | `--pred-struct 0` | M0,M1,M2,M3,M4,M5 | c360, c360_10 | experimental |
| r2r_fd1 | r2r | `--fast-decode 1` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 |  |
| r2r_fd2 | r2r | `--fast-decode 2` | M0,M1,M2,M3,M4,M5 | c240, c360_10 |  |
| r2r_tune_vmaf | r2r | `--tune 5` | M0,M1,M2,M3,M4,M5 | c480, c478_10 |  |
| r2r_422 | r2r | `(defaults)` | M0,M1,M2,M3,M4,M5 | c480_422, c480_422_10 |  |
| r2r_444 | r2r | `(defaults)` | M0,M1,M2,M3,M4,M5 | c480_444, c480_444_10 |  |
| r2r_multiview2 | r2r | `--num-views 2 --multiview-interleaved-input 1 --multiview-recon-interleaved 1` | M0,M1,M2,M3,M4,M5 | mv2_480, mv2_478_10 |  |
| r2r_multiview4 | r2r | `--num-views 4 --multiview-interleaved-input 1 --multiview-recon-interleaved 1` | M0,M1,M2,M3,M4,M5 | mv4_480 |  |
| r2r_screen_content | r2r | `(defaults)` | M0,M1,M2,M3,M4,M5 | sc1080, sc720_10 |  |
| r2r_hd | r2r | `(defaults)` | M0,M1,M2,M3,M4,M5 | c1080, c1080_10 |  |
| r2r_tiles | r2r | `--tile-columns 2 --tile-rows 1` | M0,M1,M2,M3,M4,M5 | c1080, c1080_10 |  |

## Presets and Formats (24 tests)

| Test | Check | Options | Presets | Clips | Warn |
|---|---|---|---|---|---|
| preset_sweep | conform | `--lp 1` | M0,M1,M2,M3,M4,M5 | c360, c360_10, vert360 |  |
| preset_sweep_sc | conform | `(defaults)` | M0,M1,M2,M3,M4,M5 | sc1080 |  |
| preset_sweep_hd | conform | `(defaults)` | M0,M1,M2,M3,M4,M5 | c1080, c720_10 |  |
| preset_6_clamped | compare | `--preset 5 \| --preset 6` | - | c480r |  |
| preset_8_clamped | compare | `--preset 5 \| --preset 8` | - | c240 |  |
| preset_11_clamped | compare | `--preset 5 \| --preset 11` | - | c480 |  |
| preset_13_clamped | compare | `--preset 5 \| --preset 13` | - | c360 |  |
| chroma_422_444_all_presets | conform | `--lp 1` | M0,M1,M2,M3,M4,M5 | c480_422, c480_444, c480_422_10, c480_444_10 |  |
| chroma_hd | conform | `--lp 1` | M0,M1,M2,M3,M4,M5 | c720_422, c720_444_10, sc1080_444 |  |
| profile422_3 | conform | `--profile 3` | M0,M1,M2,M3,M4,M5 | c480_422, c480_422_10 |  |
| profile422_31 | conform | `--profile 31` | M0,M1,M2,M3,M4,M5 | c480_422, c480_422_10 |  |
| profile444_4 | conform | `--profile 4` | M0,M1,M2,M3,M4,M5 | c480_444, c480_444_10 |  |
| profile444_31 | conform | `--profile 31` | M0,M1,M2,M3,M4,M5 | c480_444, c480_444_10 |  |
| profile420_0 | conform | `--profile 0` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 |  |
| profile420_1 | conform | `--profile 1` | M0,M1,M2,M3,M4,M5 | c240, c360_10 |  |
| profile420_2 | conform | `--profile 2` | M0,M1,M2,M3,M4,M5 | c480, c478_10 |  |
| profile420_31 | conform | `--profile 31` | M0,M1,M2,M3,M4,M5 | c360, c360_10 |  |
| profile_auto_422 | conform | `--profile 0` | M0,M1,M2,M3,M4,M5 | c480_422 | Automatically updating to profile 3 |
| profile_auto_444 | conform | `--profile 3` | M0,M1,M2,M3,M4,M5 | c480_444 | Automatically updating to profile 4 |
| raw_yuv_input | conform | `(defaults)` | M0,M1,M2,M3,M4,M5 | c480_yuv, c478_10_yuv, c480_422_yuv |  |
| y4m_vs_yuv | compare | `(none) \| @YUV` | M0,M1,M2,M3,M4,M5 | c480 |  |
| stdin_vs_file | compare | `(none) \| @STDIN` | M0,M1,M2,M3,M4,M5 | c480r |  |
| obu_vs_ivf | compare | `--ivf \| --obu` | M0,M1,M2,M3,M4,M5 | c240 |  |
| portrait | conform | `--lp 1` | M0,M1,M2,M3,M4,M5 | vert360, vert1080 |  |

## RateControl (76 tests)

| Test | Check | Options | Presets | Clips | Warn |
|---|---|---|---|---|---|
| qindex_0 | conform | `-q 0` | M0,M1,M2,M3,M4,M5 | c480, c478_10 |  |
| qindex_1 | conform | `-q 1` | M0,M1,M2,M3,M4,M5 | c360, c360_10 |  |
| qindex_40 | conform | `-q 40` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 |  |
| qindex_120 | conform | `-q 120` | M0,M1,M2,M3,M4,M5 | c240, c360_10 |  |
| qindex_200 | conform | `-q 200` | M0,M1,M2,M3,M4,M5 | c480, c478_10 |  |
| qindex_255 | conform | `-q 255` | M0,M1,M2,M3,M4,M5 | c360, c360_10 |  |
| qindex10_-48 | conform | `-q -48` | M0,M1,M2,M3,M4,M5 | c478_10, c720_10 |  |
| qindex10_-20 | conform | `-q -20` | M0,M1,M2,M3,M4,M5 | c478_10, c720_10 |  |
| crf_60 | conform | `--crf 60` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 |  |
| crf_180 | conform | `--crf 180` | M0,M1,M2,M3,M4,M5 | c240, c360_10 |  |
| cqp_60@aq-mode_0 | conform | `--aq-mode 0 --cqp 60` | M0,M1,M2,M3,M4,M5 | c480, c478_10 |  |
| cqp_180@aq-mode_0 | conform | `--aq-mode 0 --cqp 180` | M0,M1,M2,M3,M4,M5 | c360, c360_10 |  |
| tbr_100@rc_1 | conform | `--rc 1 --tbr 100` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 |  |
| tbr_1000@rc_1 | conform | `--rc 1 --tbr 1000` | M0,M1,M2,M3,M4,M5 | c240, c360_10 |  |
| tbr_10000@rc_1 | conform | `--rc 1 --tbr 10000` | M0,M1,M2,M3,M4,M5 | c480, c478_10 |  |
| tbr_100@pred-struct_1_rc_2 | conform | `--pred-struct 1 --rc 2 --tbr 100` | M0,M1,M2,M3,M4,M5 | c360, c360_10 | experimental |
| tbr_1000@pred-struct_1_rc_2 | conform | `--pred-struct 1 --rc 2 --tbr 1000` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 | experimental |
| tbr_5000@pred-struct_1_rc_2 | conform | `--pred-struct 1 --rc 2 --tbr 5000` | M0,M1,M2,M3,M4,M5 | c240, c360_10 | experimental |
| vbr_multipass | multipass | `--rc 1 --tbr 1000` | M0,M1,M2,M3,M4,M5 | c480, c478_10 |  |
| vbr_passes2 | conform | `--passes 2 --rc 1 --tbr 1000` | M0,M1,M2,M3,M4,M5 | c360, c360_10 |  |
| mbr_300@rc_0 | conform | `--rc 0 --mbr 300` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 |  |
| mbr_1500@rc_0 | conform | `--rc 0 --mbr 1500` | M0,M1,M2,M3,M4,M5 | c240, c360_10 |  |
| mbr_100000@rc_0 | conform | `--rc 0 --mbr 100000` | M0,M1,M2,M3,M4,M5 | c480, c478_10 |  |
| mbr-overshoot-pct_0@rc_0_mbr_800 | conform | `--rc 0 --mbr 800 --mbr-overshoot-pct 0` | M0,M1,M2,M3,M4,M5 | c360, c360_10 |  |
| mbr-overshoot-pct_50@rc_0_mbr_800 | conform | `--rc 0 --mbr 800 --mbr-overshoot-pct 50` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 |  |
| mbr-overshoot-pct_100@rc_0_mbr_800 | conform | `--rc 0 --mbr 800 --mbr-overshoot-pct 100` | M0,M1,M2,M3,M4,M5 | c240, c360_10 |  |
| min-qp_1@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --min-qp 1` | M0,M1,M2,M3,M4,M5 | c480, c478_10 |  |
| min-qp_100@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --min-qp 100` | M0,M1,M2,M3,M4,M5 | c360, c360_10 |  |
| max-qp_100@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --max-qp 100` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 |  |
| max-qp_255@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --max-qp 255` | M0,M1,M2,M3,M4,M5 | c240, c360_10 |  |
| undershoot-pct_0@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --undershoot-pct 0` | M0,M1,M2,M3,M4,M5 | c480, c478_10 |  |
| undershoot-pct_50@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --undershoot-pct 50` | M0,M1,M2,M3,M4,M5 | c360, c360_10 |  |
| undershoot-pct_100@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --undershoot-pct 100` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 |  |
| overshoot-pct_0@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --overshoot-pct 0` | M0,M1,M2,M3,M4,M5 | c240, c360_10 |  |
| overshoot-pct_50@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --overshoot-pct 50` | M0,M1,M2,M3,M4,M5 | c480, c478_10 |  |
| overshoot-pct_100@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --overshoot-pct 100` | M0,M1,M2,M3,M4,M5 | c360, c360_10 |  |
| minsection-pct_0@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --minsection-pct 0` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 |  |
| minsection-pct_100@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --minsection-pct 100` | M0,M1,M2,M3,M4,M5 | c240, c360_10 |  |
| maxsection-pct_0@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --maxsection-pct 0` | M0,M1,M2,M3,M4,M5 | c480, c478_10 |  |
| maxsection-pct_500@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --maxsection-pct 500` | M0,M1,M2,M3,M4,M5 | c360, c360_10 |  |
| maxsection-pct_10000@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --maxsection-pct 10000` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 |  |
| max-intra-bitrate-pct_0@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --max-intra-bitrate-pct 0` | M0,M1,M2,M3,M4,M5 | c240, c360_10 |  |
| max-intra-bitrate-pct_100@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --max-intra-bitrate-pct 100` | M0,M1,M2,M3,M4,M5 | c480, c478_10 |  |
| max-intra-bitrate-pct_300@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --max-intra-bitrate-pct 300` | M0,M1,M2,M3,M4,M5 | c360, c360_10 |  |
| max-inter-bitrate-pct_0@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --max-inter-bitrate-pct 0` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 |  |
| max-inter-bitrate-pct_300@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --max-inter-bitrate-pct 300` | M0,M1,M2,M3,M4,M5 | c240, c360_10 |  |
| recode-loop_0@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --recode-loop 0` | M0,M1,M2,M3,M4,M5 | c480, c478_10 |  |
| recode-loop_1@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --recode-loop 1` | M0,M1,M2,M3,M4,M5 | c360, c360_10 |  |
| recode-loop_2@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --recode-loop 2` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 |  |
| recode-loop_4@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --recode-loop 4` | M0,M1,M2,M3,M4,M5 | c240, c360_10 |  |
| gop-constraint-rc_1@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --gop-constraint-rc 1` | M0,M1,M2,M3,M4,M5 | c480, c478_10 |  |
| buf-sz_20@pred-struct_1_rc_2_tbr_1000 | conform | `--pred-struct 1 --rc 2 --tbr 1000 --buf-sz 20` | M0,M1,M2,M3,M4,M5 | c360, c360_10 | experimental |
| buf-sz_1000@pred-struct_1_rc_2_tbr_1000 | conform | `--pred-struct 1 --rc 2 --tbr 1000 --buf-sz 1000` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 | experimental |
| buf-sz_10000@pred-struct_1_rc_2_tbr_1000 | conform | `--pred-struct 1 --rc 2 --tbr 1000 --buf-sz 10000` | M0,M1,M2,M3,M4,M5 | c240, c360_10 | experimental |
| buf-initial-sz_20@pred-struct_1_rc_2_tbr_1000 | conform | `--pred-struct 1 --rc 2 --tbr 1000 --buf-initial-sz 20` | M0,M1,M2,M3,M4,M5 | c480, c478_10 | experimental |
| buf-initial-sz_1000@pred-struct_1_rc_2_tbr_1000 | conform | `--pred-struct 1 --rc 2 --tbr 1000 --buf-initial-sz 1000` | M0,M1,M2,M3,M4,M5 | c360, c360_10 | experimental |
| buf-initial-sz_10000@pred-struct_1_rc_2_tbr_1000 | conform | `--pred-struct 1 --rc 2 --tbr 1000 --buf-initial-sz 10000` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 | experimental |
| buf-optimal-sz_20@pred-struct_1_rc_2_tbr_1000 | conform | `--pred-struct 1 --rc 2 --tbr 1000 --buf-optimal-sz 20` | M0,M1,M2,M3,M4,M5 | c240, c360_10 | experimental |
| buf-optimal-sz_1000@pred-struct_1_rc_2_tbr_1000 | conform | `--pred-struct 1 --rc 2 --tbr 1000 --buf-optimal-sz 1000` | M0,M1,M2,M3,M4,M5 | c480, c478_10 | experimental |
| buf-optimal-sz_10000@pred-struct_1_rc_2_tbr_1000 | conform | `--pred-struct 1 --rc 2 --tbr 1000 --buf-optimal-sz 10000` | M0,M1,M2,M3,M4,M5 | c360, c360_10 | experimental |
| max-inter-bitrate-pct_100@pred-struct_1_rc_2_tbr_1000 | conform | `--pred-struct 1 --rc 2 --tbr 1000 --max-inter-bitrate-pct 100` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 | experimental |
| use-fixed-qindex-offsets_1 | conform | `--use-fixed-qindex-offsets 1` | M0,M1,M2,M3,M4,M5 | c240, c360_10 |  |
| use-fixed-qindex-offsets_2 | conform | `--use-fixed-qindex-offsets 2` | M0,M1,M2,M3,M4,M5 | c480, c478_10 |  |
| key-frame-qindex-offset_-64@use-fixed-qindex-offsets_1 | conform | `--use-fixed-qindex-offsets 1 --key-frame-qindex-offset -64` | M0,M1,M2,M3,M4,M5 | c360, c360_10 |  |
| key-frame-qindex-offset_0@use-fixed-qindex-offsets_1 | conform | `--use-fixed-qindex-offsets 1 --key-frame-qindex-offset 0` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 |  |
| key-frame-qindex-offset_63@use-fixed-qindex-offsets_1 | conform | `--use-fixed-qindex-offsets 1 --key-frame-qindex-offset 63` | M0,M1,M2,M3,M4,M5 | c240, c360_10 |  |
| qindex-offsets_0_4_8_12_16@hierarchical-levels_4_use-fixed-qindex-offsets_1 | conform | `--hierarchical-levels 4 --use-fixed-qindex-offsets 1 --qindex-offsets 0,4,8,12,16` | M0,M1,M2,M3,M4,M5 | c480, c478_10 |  |
| qindex-offsets_-64_-32_0_32_63@hierarchical-levels_4_use-fixed-qindex-offsets_1 | conform | `--hierarchical-levels 4 --use-fixed-qindex-offsets 1 --qindex-offsets -64,-32,0,32,63` | M0,M1,M2,M3,M4,M5 | c360, c360_10 |  |
| lambda-scale-factors_128_128_128_128_128_128_128 | conform | `--lambda-scale-factors 128,128,128,128,128,128,128` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 |  |
| lambda-scale-factors_64_128_256_128_128_128_512 | conform | `--lambda-scale-factors 64,128,256,128,128,128,512` | M0,M1,M2,M3,M4,M5 | c240, c360_10 |  |
| qpfile | conform | `--use-q-file 1 --qpfile @QPFILE` | M0,M1,M2,M3,M4,M5 | c480, c478_10 |  |
| aq-mode_0@rc_0 | conform | `--rc 0 --aq-mode 0` | M0,M1,M2,M3,M4,M5 | c360, c360_10 |  |
| aq-mode_2@rc_0 | conform | `--rc 0 --aq-mode 2` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 |  |
| startup-qp-offset_-63 | conform | `--startup-qp-offset -63` | M0,M1,M2,M3,M4,M5 | c240, c360_10 |  |
| startup-qp-offset_0 | conform | `--startup-qp-offset 0` | M0,M1,M2,M3,M4,M5 | c480, c478_10 |  |
| startup-qp-offset_63 | conform | `--startup-qp-offset 63` | M0,M1,M2,M3,M4,M5 | c360, c360_10 |  |

## GOP (33 tests)

| Test | Check | Options | Presets | Clips | Warn |
|---|---|---|---|---|---|
| pred-struct_0 | conform | `--pred-struct 0` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 | experimental |
| pred-struct_1 | conform | `--pred-struct 1` | M0,M1,M2,M3,M4,M5 | c240, c360_10 | experimental |
| pred-struct_2 | conform | `--pred-struct 2` | M0,M1,M2,M3,M4,M5 | c480, c478_10 |  |
| keyint_-2 | conform | `--keyint -2` | M0,M1,M2,M3,M4,M5 | c360, c360_10 |  |
| keyint_-1 | conform | `--keyint -1` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 |  |
| keyint_0 | conform | `--keyint 0` | M0,M1,M2,M3,M4,M5 | c240, c360_10 |  |
| keyint_8 | conform | `--keyint 8` | M0,M1,M2,M3,M4,M5 | c480, c478_10 |  |
| keyint_16 | conform | `--keyint 16` | M0,M1,M2,M3,M4,M5 | c360, c360_10 |  |
| keyint_1s | conform | `--keyint 1s` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 |  |
| keyint_1 | conform | `--keyint 1` | M0,M1,M2,M3,M4,M5 | c240, c360_10 | experimental |
| irefresh-type_1@keyint_16 | conform | `--keyint 16 --irefresh-type 1` | M0,M1,M2,M3,M4,M5 | c480, c478_10 |  |
| irefresh-type_2@keyint_16 | conform | `--keyint 16 --irefresh-type 2` | M0,M1,M2,M3,M4,M5 | c360, c360_10 |  |
| hierarchical-levels_0 | conform | `--hierarchical-levels 0` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 |  |
| hierarchical-levels_1 | conform | `--hierarchical-levels 1` | M0,M1,M2,M3,M4,M5 | c240, c360_10 |  |
| hierarchical-levels_2 | conform | `--hierarchical-levels 2` | M0,M1,M2,M3,M4,M5 | c480, c478_10 |  |
| hierarchical-levels_3 | conform | `--hierarchical-levels 3` | M0,M1,M2,M3,M4,M5 | c360, c360_10 |  |
| hierarchical-levels_4 | conform | `--hierarchical-levels 4` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 |  |
| hierarchical-levels_5 | conform | `--hierarchical-levels 5` | M0,M1,M2,M3,M4,M5 | c240, c360_10 |  |
| enable-dg_0 | conform | `--enable-dg 0` | M0,M1,M2,M3,M4,M5 | c480, c478_10 |  |
| enable-dg_1 | conform | `--enable-dg 1` | M0,M1,M2,M3,M4,M5 | c360, c360_10 |  |
| startup-mg-size_0 | conform | `--startup-mg-size 0` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 |  |
| startup-mg-size_2 | conform | `--startup-mg-size 2` | M0,M1,M2,M3,M4,M5 | c240, c360_10 |  |
| startup-mg-size_3 | conform | `--startup-mg-size 3` | M0,M1,M2,M3,M4,M5 | c480, c478_10 |  |
| startup-mg-size_4 | conform | `--startup-mg-size 4` | M0,M1,M2,M3,M4,M5 | c360, c360_10 |  |
| lookahead_-1 | conform | `--lookahead -1` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 |  |
| lookahead_0 | conform | `--lookahead 0` | M0,M1,M2,M3,M4,M5 | c240, c360_10 |  |
| lookahead_16 | conform | `--lookahead 16` | M0,M1,M2,M3,M4,M5 | c480, c478_10 |  |
| lookahead_120 | conform | `--lookahead 120` | M0,M1,M2,M3,M4,M5 | c360, c360_10 |  |
| force-key-frames_5f | conform | `--force-key-frames 5f` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 |  |
| force-key-frames_5f_12f | conform | `--force-key-frames 5f,12f` | M0,M1,M2,M3,M4,M5 | c240, c360_10 |  |
| force-key-frames_0.5s | conform | `--force-key-frames 0.5s` | M0,M1,M2,M3,M4,M5 | c480, c478_10 |  |
| ld_hl0 | conform | `--pred-struct 1 --hierarchical-levels 0` | M0,M1,M2,M3,M4,M5 | c360, c360_10 | experimental |
| scene_cut | conform | `--lp 1` | M0,M1,M2,M3,M4,M5 | scene480 |  |

## Tools (68 tests)

| Test | Check | Options | Presets | Clips | Warn |
|---|---|---|---|---|---|
| tile-columns_0 | conform | `--tile-columns 0` | M0,M1,M2,M3,M4,M5 | c1080, c1080_10 |  |
| tile-columns_1 | conform | `--tile-columns 1` | M0,M1,M2,M3,M4,M5 | c1080, c1080_10 |  |
| tile-columns_2 | conform | `--tile-columns 2` | M0,M1,M2,M3,M4,M5 | c1080, c1080_10 |  |
| tile-columns_3 | conform | `--tile-columns 3` | M0,M1,M2,M3,M4,M5 | c1080, c1080_10 |  |
| tile-rows_0 | conform | `--tile-rows 0` | M0,M1,M2,M3,M4,M5 | c1080, c1080_10 |  |
| tile-rows_1 | conform | `--tile-rows 1` | M0,M1,M2,M3,M4,M5 | c1080, c1080_10 |  |
| tile-rows_2 | conform | `--tile-rows 2` | M0,M1,M2,M3,M4,M5 | c1080, c1080_10 |  |
| tile-columns_slow_1 | conform | `--tile-columns 1` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 |  |
| tile-columns_slow_2 | conform | `--tile-columns 2` | M0,M1,M2,M3,M4,M5 | c240, c360_10 |  |
| enable-dlf_0 | conform | `--enable-dlf 0` | M0,M1,M2,M3,M4,M5 | c480, c478_10 |  |
| enable-dlf_1 | conform | `--enable-dlf 1` | M0,M1,M2,M3,M4,M5 | c360, c360_10 |  |
| enable-dlf_2 | conform | `--enable-dlf 2` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 |  |
| enable-cdef_0 | conform | `--enable-cdef 0` | M0,M1,M2,M3,M4,M5 | c240, c360_10 |  |
| enable-cdef_1 | conform | `--enable-cdef 1` | M0,M1,M2,M3,M4,M5 | c480, c478_10 |  |
| enable-restoration_0 | conform | `--enable-restoration 0` | M0,M1,M2,M3,M4,M5 | c360, c360_10 |  |
| enable-restoration_1 | conform | `--enable-restoration 1` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 |  |
| enable-gdf_0 | conform | `--enable-gdf 0` | M0,M1,M2,M3,M4,M5 | c240, c360_10 |  |
| enable-gdf_1 | conform | `--enable-gdf 1` | M0,M1,M2,M3,M4,M5 | c480, c478_10 |  |
| enable-mfmv_0 | conform | `--enable-mfmv 0` | M0,M1,M2,M3,M4,M5 | c360, c360_10 |  |
| enable-mfmv_1 | conform | `--enable-mfmv 1` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 |  |
| enable-tf_0 | conform | `--enable-tf 0` | M0,M1,M2,M3,M4,M5 | c240, c360_10 |  |
| enable-tf_1 | conform | `--enable-tf 1` | M0,M1,M2,M3,M4,M5 | c480, c478_10 |  |
| enable-tf_2 | conform | `--enable-tf 2` | M0,M1,M2,M3,M4,M5 | c360, c360_10 |  |
| enable-kf-tf_0 | conform | `--enable-kf-tf 0` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 |  |
| enable-kf-tf_1 | conform | `--enable-kf-tf 1` | M0,M1,M2,M3,M4,M5 | c240, c360_10 |  |
| tf-strength_0 | conform | `--tf-strength 0` | M0,M1,M2,M3,M4,M5 | c480, c478_10 |  |
| tf-strength_2 | conform | `--tf-strength 2` | M0,M1,M2,M3,M4,M5 | c360, c360_10 |  |
| tf-strength_4 | conform | `--tf-strength 4` | M0,M1,M2,M3,M4,M5 | c480r, c478_10 |  |
| fast-decode_0 | conform | `--fast-decode 0` | M0,M1,M2,M3,M4,M5 | c240, c360_10 |  |
| fast-decode_1 | conform | `--fast-decode 1` | M0,M1,M2,M3,M4,M5 | c480, c478_10 |  |
| fast-decode_2 | conform | `--fast-decode 2` | M0,M1,M2,M3,M4,M5 | c360, c360_10 |  |
| scm_0 | conform | `--scm 0` | M0,M1,M2,M3,M4,M5 | sc1080, sc720_10, c480r |  |
| scm_1 | conform | `--scm 1` | M0,M1,M2,M3,M4,M5 | sc1080, sc720_10, c240 |  |
| scm_2 | conform | `--scm 2` | M0,M1,M2,M3,M4,M5 | sc1080, sc720_10, c480 |  |
| tune_0 | conform | `--tune 0` | M0,M1,M2,M3,M4,M5 | c360, c478_10 |  |
| tune_1 | conform | `--tune 1` | M0,M1,M2,M3,M4,M5 | c480r, c360_10 |  |
| tune_2 | conform | `--tune 2` | M0,M1,M2,M3,M4,M5 | c240, c478_10 |  |
| tune_4 | conform | `--tune 4` | M0,M1,M2,M3,M4,M5 | c480, c360_10 |  |
| tune_5 | conform | `--tune 5` | M0,M1,M2,M3,M4,M5 | c360, c478_10 |  |
| tune_3@pred-struct_0 | conform | `--pred-struct 0 --tune 3` | M0,M1,M2,M3,M4,M5 | c480r, c360_10 | experimental |
| tune_3@pred-struct_1 | conform | `--pred-struct 1 --tune 3` | M0,M1,M2,M3,M4,M5 | c240, c478_10 | experimental |
| fast-decode_1@tune_0 | conform | `--tune 0 --fast-decode 1` | M0,M1,M2,M3,M4,M5 | c480, c360_10 |  |
| fast-decode_2@tune_0 | conform | `--tune 0 --fast-decode 2` | M0,M1,M2,M3,M4,M5 | c360, c478_10 |  |
| enable-variance-boost_0 | conform | `--enable-variance-boost 0` | M0,M1,M2,M3,M4,M5 | c480r, c360_10 |  |
| enable-variance-boost_1 | conform | `--enable-variance-boost 1` | M0,M1,M2,M3,M4,M5 | c240, c478_10 |  |
| variance-boost-strength_1@enable-variance-boost_1 | conform | `--enable-variance-boost 1 --variance-boost-strength 1` | M0,M1,M2,M3,M4,M5 | c480, c360_10 |  |
| variance-boost-strength_4@enable-variance-boost_1 | conform | `--enable-variance-boost 1 --variance-boost-strength 4` | M0,M1,M2,M3,M4,M5 | c360, c478_10 |  |
| variance-octile_1@enable-variance-boost_1 | conform | `--enable-variance-boost 1 --variance-octile 1` | M0,M1,M2,M3,M4,M5 | c480r, c360_10 |  |
| variance-octile_8@enable-variance-boost_1 | conform | `--enable-variance-boost 1 --variance-octile 8` | M0,M1,M2,M3,M4,M5 | c240, c478_10 |  |
| variance-boost-curve_0@enable-variance-boost_1 | conform | `--enable-variance-boost 1 --variance-boost-curve 0` | M0,M1,M2,M3,M4,M5 | c480, c360_10 |  |
| variance-boost-curve_1@enable-variance-boost_1 | conform | `--enable-variance-boost 1 --variance-boost-curve 1` | M0,M1,M2,M3,M4,M5 | c360, c478_10 |  |
| variance-boost-curve_2@enable-variance-boost_1 | conform | `--enable-variance-boost 1 --variance-boost-curve 2` | M0,M1,M2,M3,M4,M5 | c480r, c360_10 |  |
| qp-scale-compress-strength_0 | conform | `--qp-scale-compress-strength 0` | M0,M1,M2,M3,M4,M5 | c240, c478_10 |  |
| qp-scale-compress-strength_3 | conform | `--qp-scale-compress-strength 3` | M0,M1,M2,M3,M4,M5 | c480, c360_10 |  |
| luminance-qp-bias_0 | conform | `--luminance-qp-bias 0` | M0,M1,M2,M3,M4,M5 | c360, c478_10 |  |
| luminance-qp-bias_50 | conform | `--luminance-qp-bias 50` | M0,M1,M2,M3,M4,M5 | c480r, c360_10 |  |
| luminance-qp-bias_100 | conform | `--luminance-qp-bias 100` | M0,M1,M2,M3,M4,M5 | c240, c478_10 |  |
| sharpness_-7 | conform | `--sharpness -7` | M0,M1,M2,M3,M4,M5 | c480, c360_10 |  |
| sharpness_0 | conform | `--sharpness 0` | M0,M1,M2,M3,M4,M5 | c360, c478_10 |  |
| sharpness_7 | conform | `--sharpness 7` | M0,M1,M2,M3,M4,M5 | c480r, c360_10 |  |
| ac-bias_0 | conform | `--ac-bias 0` | M0,M1,M2,M3,M4,M5 | c240, c478_10 |  |
| ac-bias_1.5 | conform | `--ac-bias 1.5` | M0,M1,M2,M3,M4,M5 | c480, c360_10 |  |
| ac-bias_8 | conform | `--ac-bias 8` | M0,M1,M2,M3,M4,M5 | c360, c478_10 |  |
| enable-stat-report_1 | conform | `--enable-stat-report 1` | M0,M1,M2,M3,M4,M5 | c480r, c360_10 |  |
| film-grain-denoise_0 | conform | `--film-grain-denoise 0` | M0,M1,M2,M3,M4,M5 | c240 |  |
| film-grain-denoise_1 | conform | `--film-grain-denoise 1` | M0,M1,M2,M3,M4,M5 | c480 |  |
| adaptive-film-grain_0 | conform | `--adaptive-film-grain 0` | M0,M1,M2,M3,M4,M5 | c360 |  |
| adaptive-film-grain_1 | conform | `--adaptive-film-grain 1` | M0,M1,M2,M3,M4,M5 | c480r |  |

## Combinations (27 tests)

| Test | Check | Options | Presets | Clips | Warn |
|---|---|---|---|---|---|
| combo_tune0_vbr | conform | `--tune 0 --rc 1 --tbr 1000` | M0,M1,M2,M3,M4,M5 | c240, c478_10 |  |
| combo_tune1_vbr | conform | `--tune 1 --rc 1 --tbr 1000` | M0,M1,M2,M3,M4,M5 | c480, c360_10 |  |
| combo_tune1_cbr_ld | conform | `--tune 1 --pred-struct 1 --rc 2 --tbr 1000` | M0,M1,M2,M3,M4,M5 | c360, c478_10 | experimental |
| combo_tune0_ld | conform | `--tune 0 --pred-struct 1` | M0,M1,M2,M3,M4,M5 | c480r, c360_10 | forced to 1 |
| combo_tune2_ai | conform | `--tune 2 --pred-struct 0` | M0,M1,M2,M3,M4,M5 | c240, c478_10 | experimental |
| combo_tune4_ai | conform | `--tune 4 --pred-struct 0` | M0,M1,M2,M3,M4,M5 | c480, c360_10 | experimental |
| combo_vmaf_fd2_tiles | conform | `--tune 5 --fast-decode 2 --tile-columns 1` | M0,M1,M2,M3,M4,M5 | c1080, c1080_10 |  |
| combo_fd2_vbr_2pass | conform | `--fast-decode 2 --passes 2 --rc 1 --tbr 1000` | M0,M1,M2,M3,M4,M5 | c360, c478_10 |  |
| combo_hl5_keyint8 | conform | `--hierarchical-levels 5 --keyint 8` | M0,M1,M2,M3,M4,M5 | c480r, c360_10 |  |
| combo_open_gop_vbr | conform | `--irefresh-type 1 --keyint 16 --rc 1 --tbr 1000` | M0,M1,M2,M3,M4,M5 | c240, c478_10 |  |
| combo_all_off | conform | `--enable-dlf 0 --enable-cdef 0 --enable-restoration 0 --enable-gdf 0 --enable-tf 0 --enable-mfmv 0` | M0,M1,M2,M3,M4,M5 | c480, c360_10 |  |
| chroma_422_10_tune5 | conform | `--tune 5` | M0,M1,M2,M3,M4,M5 | c480_422_10 |  |
| chroma_422_10_fd2 | conform | `--fast-decode 2` | M0,M1,M2,M3,M4,M5 | c480_422_10 |  |
| chroma_422_10_vbr | conform | `--rc 1 --tbr 1000` | M0,M1,M2,M3,M4,M5 | c480_422_10 |  |
| chroma_422_10_ld_cbr | conform | `--pred-struct 1 --rc 2 --tbr 1000` | M0,M1,M2,M3,M4,M5 | c480_422_10 | experimental |
| chroma_422_10_ai | conform | `--pred-struct 0` | M0,M1,M2,M3,M4,M5 | c480_422_10 | experimental |
| chroma_422_10_tiles | conform | `--tile-columns 1` | M0,M1,M2,M3,M4,M5 | c480_422_10 |  |
| chroma_422_10_hl5 | conform | `--hierarchical-levels 5` | M0,M1,M2,M3,M4,M5 | c480_422_10 |  |
| chroma_422_10_scm1 | conform | `--scm 1` | M0,M1,M2,M3,M4,M5 | c480_422_10 |  |
| chroma_444_tune5 | conform | `--tune 5` | M0,M1,M2,M3,M4,M5 | c480_444 |  |
| chroma_444_fd2 | conform | `--fast-decode 2` | M0,M1,M2,M3,M4,M5 | c480_444 |  |
| chroma_444_vbr | conform | `--rc 1 --tbr 1000` | M0,M1,M2,M3,M4,M5 | c480_444 |  |
| chroma_444_ld_cbr | conform | `--pred-struct 1 --rc 2 --tbr 1000` | M0,M1,M2,M3,M4,M5 | c480_444 | experimental |
| chroma_444_ai | conform | `--pred-struct 0` | M0,M1,M2,M3,M4,M5 | c480_444 | experimental |
| chroma_444_tiles | conform | `--tile-columns 1` | M0,M1,M2,M3,M4,M5 | c480_444 |  |
| chroma_444_hl5 | conform | `--hierarchical-levels 5` | M0,M1,M2,M3,M4,M5 | c480_444 |  |
| chroma_444_scm1 | conform | `--scm 1` | M0,M1,M2,M3,M4,M5 | c480_444 |  |

## MultiView (21 tests)

| Test | Check | Options | Presets | Clips | Warn |
|---|---|---|---|---|---|
| multiview_2 | conform | `--num-views 2 --multiview-interleaved-input 1 --multiview-recon-interleaved 1` | M0,M1,M2,M3,M4,M5 | mv2_480 |  |
| multiview_3 | conform | `--num-views 3 --multiview-interleaved-input 1 --multiview-recon-interleaved 1` | M0,M1,M2,M3,M4,M5 | mv3_480 |  |
| multiview_4 | conform | `--num-views 4 --multiview-interleaved-input 1 --multiview-recon-interleaved 1` | M0,M1,M2,M3,M4,M5 | mv4_480 |  |
| multiview_2_10bit | conform | `--num-views 2 --multiview-interleaved-input 1 --multiview-recon-interleaved 1` | M0,M1,M2,M3,M4,M5 | mv2_478_10 |  |
| multiview_2_720 | conform | `--num-views 2 --multiview-interleaved-input 1 --multiview-recon-interleaved 1` | M0,M1,M2,M3,M4,M5 | mv2_720 |  |
| multiview_2_cqp | conform | `--num-views 2 --aq-mode 0 -q 120 --multiview-interleaved-input 1 --multiview-recon-interleaved 1` | M0,M1,M2,M3,M4,M5 | mv2_480 |  |
| multiview_2_files | conform | `--num-views 2 --multiview-recon-interleaved 1 @MVFILES` | M0,M1,M2,M3,M4,M5 | mv2_480 |  |
| multiview-view-types_left_right@num-views_2_multiview-interleaved-input_1_multiview-recon-interleaved_1 | conform | `--num-views 2 --multiview-interleaved-input 1 --multiview-recon-interleaved 1 --multiview-view-types left,right` | M0,M1,M2,M3,M4,M5 | mv2_480 |  |
| multiview-view-types_0_1@num-views_2_multiview-interleaved-input_1_multiview-recon-interleaved_1 | conform | `--num-views 2 --multiview-interleaved-input 1 --multiview-recon-interleaved 1 --multiview-view-types 0,1` | M0,M1,M2,M3,M4,M5 | mv2_480 |  |
| multiview-view-types_explicit@num-views_2_multiview-interleaved-input_1_multiview-recon-interleaved_1 | conform | `--num-views 2 --multiview-interleaved-input 1 --multiview-recon-interleaved 1 --multiview-view-types explicit` | M0,M1,M2,M3,M4,M5 | mv2_480 |  |
| multiview-view-ids_5_7@num-views_2_multiview-interleaved-input_1_multiview-recon-interleaved_1 | conform | `--num-views 2 --multiview-interleaved-input 1 --multiview-recon-interleaved 1 --multiview-view-ids 5,7` | M0,M1,M2,M3,M4,M5 | mv2_480 |  |
| multiview-view-ids_0_255@num-views_2_multiview-interleaved-input_1_multiview-recon-interleaved_1 | conform | `--num-views 2 --multiview-interleaved-input 1 --multiview-recon-interleaved 1 --multiview-view-ids 0,255` | M0,M1,M2,M3,M4,M5 | mv2_480 |  |
| multiview-dep-qindex-offset_-64@num-views_2_multiview-interleaved-input_1_multiview-recon-interleaved_1 | conform | `--num-views 2 --multiview-interleaved-input 1 --multiview-recon-interleaved 1 --multiview-dep-qindex-offset -64` | M0,M1,M2,M3,M4,M5 | mv2_480 |  |
| multiview-dep-qindex-offset_0@num-views_2_multiview-interleaved-input_1_multiview-recon-interleaved_1 | conform | `--num-views 2 --multiview-interleaved-input 1 --multiview-recon-interleaved 1 --multiview-dep-qindex-offset 0` | M0,M1,M2,M3,M4,M5 | mv2_480 |  |
| multiview-dep-qindex-offset_64@num-views_2_multiview-interleaved-input_1_multiview-recon-interleaved_1 | conform | `--num-views 2 --multiview-interleaved-input 1 --multiview-recon-interleaved 1 --multiview-dep-qindex-offset 64` | M0,M1,M2,M3,M4,M5 | mv2_480 |  |
| mv4_hl_0@num-views_4_multiview-interleaved-input_1_multiview-recon-interleaved_1 | conform | `--num-views 4 --multiview-interleaved-input 1 --multiview-recon-interleaved 1 --hierarchical-levels 0` | M0,M1,M2,M3,M4,M5 | mv4_480 |  |
| mv4_hl_2@num-views_4_multiview-interleaved-input_1_multiview-recon-interleaved_1 | conform | `--num-views 4 --multiview-interleaved-input 1 --multiview-recon-interleaved 1 --hierarchical-levels 2` | M0,M1,M2,M3,M4,M5 | mv4_480 |  |
| mv2_fd_1@num-views_2_multiview-interleaved-input_1_multiview-recon-interleaved_1 | conform | `--num-views 2 --multiview-interleaved-input 1 --multiview-recon-interleaved 1 --fast-decode 1` | M0,M1,M2,M3,M4,M5 | mv2_480 |  |
| mv2_fd_2@num-views_2_multiview-interleaved-input_1_multiview-recon-interleaved_1 | conform | `--num-views 2 --multiview-interleaved-input 1 --multiview-recon-interleaved 1 --fast-decode 2` | M0,M1,M2,M3,M4,M5 | mv2_480 |  |
| mv2_tune_0@num-views_2_multiview-interleaved-input_1_multiview-recon-interleaved_1 | conform | `--num-views 2 --multiview-interleaved-input 1 --multiview-recon-interleaved 1 --tune 0` | M0,M1,M2,M3,M4,M5 | mv2_480 |  |
| mv2_tune_5@num-views_2_multiview-interleaved-input_1_multiview-recon-interleaved_1 | conform | `--num-views 2 --multiview-interleaved-input 1 --multiview-recon-interleaved 1 --tune 5` | M0,M1,M2,M3,M4,M5 | mv2_480 |  |

## Robustness (15 tests)

| Test | Check | Options | Presets | Clips | Warn |
|---|---|---|---|---|---|
| small_sizes | conform | `--lp 1` | M0,M1,M2,M3,M4,M5 | t128x64, t64x128, o177x145, o66x34, t16x16 |  |
| tiny_sizes | nocrash | `--lp 1` | M0,M1,M2,M3,M4,M5 | t8x8, t2x2, t1x1 |  |
| content_black_noise | conform | `--lp 1` | M0,M1,M2,M3,M4,M5 | black480, noise480, corrupt480 |  |
| still_image_avif | conform | `--avif 1` (-n 1) | M0,M1,M2,M3,M4,M5 | still360, c1080 |  |
| single_frame | conform | `(defaults)` (-n 1) | M0,M1,M2,M3,M4,M5 | c360, c478_10 |  |
| loop_input | conform | `--lp 1` (-n 75) | M0,M1,M2,M3,M4,M5 | c480r |  |
| skip_15 | compare | `--skip 15 \| @TAIL15` (-n 15) | M0,M1,M2,M3,M4,M5 | c480 |  |
| buffered_input | compare | `(none) \| --nb 30` | M0,M1,M2,M3,M4,M5 | c480_yuv |  |
| injector | compare | `(none) \| --inj 1 --inj-frm-rt 240` | M0,M1,M2,M3,M4,M5 | c240 |  |
| lp_compare | compare | `--lp 1 \| --lp 0 \| --lp 2 \| --lp 4 \| --lp 6` | M0,M1,M2,M3,M4,M5 | c480, c360_10 |  |
| asm_compare | compare | `--asm avx2 \| --asm c \| --asm sse2 \| --asm ssse3 \| --asm sse4_1 \| --asm avx512` | M0,M1,M2,M3,M4,M5 | c360, c478_10, c480_444_10 |  |
| config_file | compare | `--keyint 16 --hierarchical-levels 3 --tune 0 --fast-decode 1 --enable-tf 0 \| @CFG` | M0,M1,M2,M3,M4,M5 | c480r |  |
| svtav2_params | compare | `--keyint 16 --hierarchical-levels 3 --tune 0 --fast-decode 1 --enable-tf 0 \| --svtav2-params keyint=16:hierarchical-levels=3:tune=0:fast-decode=1:enable-tf=0` | M0,M1,M2,M3,M4,M5 | c240 |  |
| color_description_9@transfer-characteristics_16_matrix-coefficients_9_color-range_1 | conform | `--transfer-characteristics 16 --matrix-coefficients 9 --color-range 1 --color-primaries 9` | M0,M1,M2,M3,M4,M5 | c478_10 | not signaled |
| check_config | conform | `(defaults)` | M0,M1,M2,M3,M4,M5 | c480 |  |

## Rejections (63 tests)

| Test | Check | Options | Presets | Clips | Warn |
|---|---|---|---|---|---|
| FAIL_rtc | reject | `--rtc 1` | M5 | c480 |  |
| FAIL_aq_mode1 | reject | `--aq-mode 1` | M5 | c480 |  |
| FAIL_lossless | reject | `--lossless 1` | M5 | c480 |  |
| FAIL_film_grain | reject | `--film-grain 10` | M5 | c480 |  |
| FAIL_overlays | reject | `--enable-overlays 1` | M5 | c480 |  |
| FAIL_recode_loop3 | reject | `--rc 1 --tbr 1000 --recode-loop 3` | M5 | c480 |  |
| FAIL_resize_mode1 | reject | `--resize-mode 1` | M5 | c480 |  |
| FAIL_resize_mode4 | reject | `--resize-mode 4 --frame-resz-events 5 --frame-resz-kf-denoms 8 --frame-resz-denoms 16` | M5 | c480 |  |
| FAIL_sframe | reject | `--sframe-dist 8` | M5 | c480 |  |
| FAIL_forced_max_size | reject | `--forced-max-frame-width 1024 --forced-max-frame-height 1024` | M5 | c480 |  |
| FAIL_mastering_display | reject | `--mastering-display G(0.2650,0.6900)B(0.1500,0.0600)R(0.6800,0.3200)WP(0.3127,0.3290)L(1000.0,1)` | M5 | c480 |  |
| FAIL_content_light | reject | `--content-light 1000,400` | M5 | c480 |  |
| FAIL_dc_ac_offset | reject | `--luma-y-dc-qindex-offset 4` | M5 | c480 |  |
| FAIL_enable_qm | reject | `--enable-qm 1` | M5 | c480 |  |
| FAIL_max_tx_size32 | reject | `--max-tx-size 32` | M5 | c480 |  |
| FAIL_scd | reject | `--scd 1` | M5 | c480 |  |
| FAIL_fast_decode3 | reject | `--fast-decode 3` | M5 | c480 |  |
| FAIL_preset_m3 | reject | `--preset -3` | M5 | c480 |  |
| FAIL_tune6 | reject | `--tune 6` | M5 | c480 |  |
| FAIL_tune5_ld | reject | `--tune 5 --pred-struct 1` | M5 | c480 |  |
| FAIL_tune5_ai | reject | `--tune 5 --pred-struct 0` | M5 | c480 |  |
| FAIL_tune3_ra | reject | `--tune 3` | M5 | c480 |  |
| FAIL_tune5_vbr | reject | `--tune 5 --rc 1 --tbr 1000` | M5 | c480 |  |
| FAIL_tune2_ld | reject | `--tune 2 --pred-struct 1` | M5 | c480 |  |
| FAIL_vbr_ld | reject | `--pred-struct 1 --rc 1 --tbr 1000` | M5 | c480 |  |
| FAIL_cbr_ra | reject | `--rc 2 --tbr 1000` | M5 | c480 |  |
| FAIL_passes2_crf | reject | `--passes 2 --rc 0` | M5 | c480 |  |
| FAIL_passes2_ld | reject | `--passes 2 --pred-struct 1 --rc 2 --tbr 1000` | M5 | c480 |  |
| FAIL_passes2_open_gop | reject | `--passes 2 --irefresh-type 1 --rc 1 --tbr 1000` | M5 | c480 |  |
| FAIL_aq0_vbr | reject | `--aq-mode 0 --rc 1 --tbr 1000` | M5 | c480 |  |
| FAIL_mbr_vbr | reject | `--mbr 500 --rc 1 --tbr 1000` | M5 | c480 |  |
| FAIL_tbr_crf | reject | `--rc 0 --tbr 1000` | M5 | c480 |  |
| FAIL_keyint_m1_vbr | reject | `--keyint -1 --rc 1 --tbr 1000` | M5 | c480 |  |
| FAIL_force_kf_vbr | reject | `--force-key-frames 5f --rc 1 --tbr 1000` | M5 | c480 |  |
| FAIL_min_gt_max_qp | reject | `--rc 1 --tbr 1000 --min-qp 120 --max-qp 100` | M5 | c480 |  |
| FAIL_qindex_256 | reject | `-q 256` | M5 | c480 |  |
| FAIL_qindex_m1_8bit | reject | `-q -1` | M5 | c480 |  |
| FAIL_tbr_0 | reject | `--rc 1 --tbr 0` | M5 | c480 |  |
| FAIL_lp7 | reject | `--lp 7` | M5 | c480 |  |
| FAIL_hl6 | reject | `--hierarchical-levels 6` | M5 | c480 |  |
| FAIL_tiles_cols5 | reject | `--tile-columns 5` | M5 | c480 |  |
| FAIL_startup_mg1 | reject | `--startup-mg-size 1` | M5 | c480 |  |
| FAIL_startup_qp_vbr | reject | `--startup-qp-offset 10 --rc 1 --tbr 1000` | M5 | c480 |  |
| FAIL_gop_constraint_crf | reject | `--gop-constraint-rc 1 --rc 0` | M5 | c480 |  |
| FAIL_pred_struct3 | reject | `--pred-struct 3` | M5 | c480 |  |
| FAIL_profile5 | reject | `--profile 5` | M5 | c480 |  |
| FAIL_level44 | reject | `--level 4.4` | M5 | c480 |  |
| FAIL_buf_sz_19 | reject | `--pred-struct 1 --rc 2 --tbr 1000 --buf-sz 19` | M5 | c480 |  |
| FAIL_lookahead121 | reject | `--lookahead 121` | M5 | c480 |  |
| FAIL_matrix_identity_420 | reject | `--matrix-coefficients 0` | M5 | c480 |  |
| FAIL_asm_foo | reject | `--asm foo` | M5 | c480 |  |
| FAIL_num_views5 | reject | `--num-views 5 --multiview-interleaved-input 1 --multiview-recon-interleaved 1` | M5 | c480 |  |
| FAIL_num_views2_vbr | reject | `--num-views 2 --multiview-interleaved-input 1 --multiview-recon-interleaved 1 --rc 1 --tbr 1000` | M5 | c480 |  |
| FAIL_num_views2_ld | reject | `--num-views 2 --pred-struct 1 --multiview-interleaved-input 1 --multiview-recon-interleaved 1` | M5 | c480 |  |
| FAIL_num_views2_mbr | reject | `--num-views 2 --mbr 1000 --multiview-interleaved-input 1 --multiview-recon-interleaved 1` | M5 | c480 |  |
| FAIL_num_views3_hl4 | reject | `--num-views 3 --hierarchical-levels 4 --multiview-interleaved-input 1 --multiview-recon-interleaved 1` | M5 | c480 |  |
| FAIL_unknown_option | reject | `--this-option-does-not-exist 1` | M5 | c480 |  |
| FAIL_missing_value | reject | `--preset` | M5 | c480 |  |
| FAIL_bad_number | reject | `--keyint abc` | M5 | c480 |  |
| FAIL_input_depth12 | reject | `--input-depth 12` | M5 | c480_yuv |  |
| FAIL_num_views2_422 | reject | `--num-views 2 --multiview-interleaved-input 1 --multiview-recon-interleaved 1` | M5 | c480_422 |  |
| FAIL_missing_input | reject | `@NOINPUT` | M5 | c480 |  |
| FAIL_nb_y4m | reject | `--nb 30` | M5 | c480 |  |

## Debug (13 tests)

| Test | Check | Options | Presets | Clips | Warn |
|---|---|---|---|---|---|
| debug_r2r_ra_crf | r2r | `(defaults)` | M0,M1,M2,M3,M4,M5 | c360 |  |
| debug_vbr | conform | `--rc 1 --tbr 1000` | M0,M1,M2,M3,M4,M5 | c480r |  |
| debug_ld_cbr | conform | `--pred-struct 1 --rc 2 --tbr 1000` | M0,M1,M2,M3,M4,M5 | c240 | experimental |
| debug_ai | conform | `--pred-struct 0` | M0,M1,M2,M3,M4,M5 | c480 | experimental |
| debug_fd2 | conform | `--fast-decode 2` | M0,M1,M2,M3,M4,M5 | c360 |  |
| debug_tune5 | conform | `--tune 5` | M0,M1,M2,M3,M4,M5 | c480r |  |
| debug_10bit | conform | `(defaults)` | M0,M1,M2,M3,M4,M5 | c360_10 |  |
| debug_422_10 | conform | `(defaults)` | M0,M1,M2,M3,M4,M5 | c480_422_10 |  |
| debug_444 | conform | `(defaults)` | M0,M1,M2,M3,M4,M5 | c480_444 |  |
| debug_sc | conform | `(defaults)` | M0,M1,M2,M3,M4,M5 | sc720_10 |  |
| debug_small | conform | `(defaults)` | M0,M1,M2,M3,M4,M5 | o177x145, t16x16 |  |
| debug_tiles | conform | `--tile-columns 2 --tile-rows 1` | M3,M4,M5 | c1080 |  |
| debug_multiview2 | conform | `--num-views 2 --multiview-interleaved-input 1 --multiview-recon-interleaved 1` | M0,M1,M2,M3,M4,M5 | mv2_480 |  |
