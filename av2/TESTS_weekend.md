# SVT-AV2 stability run (weekend list: M0, M1, M2, M3, M4, M5)

Encoder: SVT-AV2 master (built Release and Debug on each machine). Decoder: libavm `avmdec` v1.0.0 (the AV2 reference decoder; the same version SVT-AV2's own CI uses).

Every encode is 30 frames (multi-view: 30 time instants; fewer for the few encodes that would take more than 3 h), on 1 to 7 clips per test. The clips are the clips of the SVT-AV1 tests (y4m; the SVT-AV1 .yuv clips are wrapped as y4m with the same pixels; 4K left out). They rotate from test to test through the pools below, and each run starts where the previous one stopped (the run number shifts the rotation), so the runs go through all of them. AV2-only special clips (4:2:2/4:4:4, multi-view, tiny sizes, ...) are made from SVT-AV1 clips. 360 tests, 6369 cases, about 9048 encodes, split over the 4 SVT-AV2 machines (Ubuntu11-14). About 24 h per machine. The clip names below are those of the list with run number 0.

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

A crash (signal), a hang (timeout: 2 h; 4 h at M0; 6 h for the Debug build, 8 h at M0/M1), a decode error or a recon/decode mismatch fails any test. Some tests also require a warning in the encoder output (column Warn).

## Clips

| Pool | In a clip list | Clips |
|---|---|---|
| CORRUPT | (named) | 1: `corrupt480` |
| HD10 | @HD10 | 44: `aspen_1080p_60f_10bit`, `Cactus_10bit_1920x1080_50Hz_P420`, `DOTA2_60f_420_10bit`, `ducks_take_off_1080p50_60f_10bit`, `guitar_hdr_amazon_1080p`, `MINECRAFT_60f_420_10bit`, `Netflix_Boat_1920x1080_60fps_8bit_420_60f_10bit`, `Netflix_FoodMarket_1920x1080_60fps_8bit_420_60f_10bit`, `Netflix_SquareAndTimelapse_1920x1080_60fps_8bit_420_60f_10bit`, `rush_hour_1080p25_60f_10bit`, `SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_0`, `SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_1`, `SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_10`, `SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_11`, `SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_12`, `SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_13`, `SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_14`, `SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_15`, `SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_16`, `SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_17`, `SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_18`, `SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_19`, `SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_2`, `SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_20`, `SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_21`, `SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_22`, `SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_23`, `SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_24`, `SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_25`, `SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_26`, `SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_27`, `SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_28`, `SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_29`, `SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_3`, `SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_30`, `SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_31`, `SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_4`, `SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_5`, `SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_6`, `SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_7`, `SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_8`, `SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_9`, `STARCRAFT_60f_420_10bit`, `touchdown_pass_1080p_60f_10bit` |
| HD8 | @HD8 | 56: `Animation_1080P-4be3_horizontal_clip_1_k_4`, `AOV5_1920x1080_60_8bit_420`, `Chimera_DCI4k2398p_HDR_P3PQ_1920x1080_15`, `Chimera_DCI4k2398p_HDR_P3PQ_1920x1080_25`, `Chimera_DCI4k2398p_HDR_P3PQ_1920x1080_35`, `Chimera_DCI4k2398p_HDR_P3PQ_1920x1080_45`, `Chimera_DCI4k2398p_HDR_P3PQ_1920x1080_5`, `Chimera_DCI4k5994p_HDR_P3PQ_1920x1080_0`, `Chimera_DCI4k5994p_HDR_P3PQ_1920x1080_10`, `Chimera_DCI4k5994p_HDR_P3PQ_1920x1080_20`, `Chimera_DCI4k5994p_HDR_P3PQ_1920x1080_25`, `Chimera_DCI4k5994p_HDR_P3PQ_1920x1080_5`, `CosmosLaundromat_2k24p_HDR_P3PQ_0`, `CosmosLaundromat_2k24p_HDR_P3PQ_15`, `CosmosLaundromat_2k24p_HDR_P3PQ_25`, `CosmosLaundromat_2k24p_HDR_P3PQ_35`, `CosmosLaundromat_2k24p_HDR_P3PQ_5`, `crowd_run_1080p50_8bit`, `Gaming_1080P-2927_horizontal_clip_2_k_10`, `Gaming_1080P-2e97_horizontal_clip_2_k_8`, `Gaming_1080P-4865_horizontal_clip_1_k_1`, `Gaming_1080P-51fc_horizontal_clip_2_k_2`, `HowTo_1080P-13aa_horizontal_clip_1_k_8`, `life_1080p30_60f`, `Meridian_UHD4k5994_HDR_P3PQ_1920x1080_0`, `Meridian_UHD4k5994_HDR_P3PQ_1920x1080_10`, `Meridian_UHD4k5994_HDR_P3PQ_1920x1080_20`, `Meridian_UHD4k5994_HDR_P3PQ_1920x1080_30`, `Meridian_UHD4k5994_HDR_P3PQ_1920x1080_40`, `Netflix_BoxingPractice_1920x1080_8bit_60Hz_P420`, `Netflix_SquareAndTimelapse_1920x1080_8bit_60Hz_P420`, `Netflix_WindAndNature_1920x1080_8bit_60Hz_P420`, `rush_hour_1080p25_60f`, `Skater227_1920x1080_30fps_8bit`, `Sports_1080P-6571_horizontal_clip_0_k_4`, `Sports_1080P-6710_horizontal_clip_0_k_1`, `Sports_1080P-7203_horizontal_clip_0_k_8`, `Sports_1080P-76a2_horizontal_clip_1_k_3`, `Sports_1080P-78fa_horizontal_clip_2_k_2`, `STARCRAFT_60f_420`, `TelevisionClip_1080P-0604_horizontal_clip_0_k_2`, `TelevisionClip_1080P-3758_horizontal_clip_0_k_1`, `TelevisionClip_1080P-3758_horizontal_clip_1_k_4`, `TelevisionClip_1080P-401e_horizontal_clip_2_k_8`, `TelevisionClip_1080P-4c24_horizontal_clip_0_k_5`, `TelevisionClip_1080P-5278_horizontal_clip_1_k_2`, `TelevisionClip_1080P-6282_horizontal_clip_1_k_4`, `TelevisionClip_1080P-63e6_horizontal_clip_2_k_2`, `Vlog_1080P-010b_horizontal_clip_1_k_5`, `Vlog_1080P-1f0a_horizontal_clip_0_k_10`, `Vlog_1080P-2cda_horizontal_clip_0_k_1`, `Vlog_1080P-5904_horizontal_clip_0_k_7`, `Vlog_1080P-5a19_horizontal_clip_0_k_8`, `Vlog_1080P-75b0_horizontal_clip_0_k_7`, `Wheat_1920x1080`, `WorldCupFarSky_1920x1080_30p` |
| LOW10 | @10 | 11: `c478_10`, `dark720p_60f_10bit`, `gipsrestat720p_60f_10bit`, `kirland360p_60f_10bit`, `KristenAndSara_1280x720_60f_10bit`, `Netflix_BarScene_1280x720_60fps_true_10bit_420_60f`, `Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit`, `red_kayak_360p_60f_10bit`, `shields_640x360_60f_10bit`, `speed_bag_640x360_60f_10bit`, `vidyo4_720p_60fps_60f_10bit` |
| LOW8 | @8 | 44: `Animation_1080P-4be3_horizontal_clip_1_k_4_1280x720`, `Animation_720p`, `blue_sky_360p_60f`, `c480`, `c480r`, `c720`, `CoverSong_1080P-1b0c_horizontal_clip_2_k_6_1280x720`, `Gaming_1080P-2927_horizontal_clip_2_k_10_1280x720`, `Gaming_1080P-2e97_horizontal_clip_2_k_8_1280x720`, `Gaming_1080P-4865_horizontal_clip_1_k_1_1280x720`, `Gaming_1080P-51fc_horizontal_clip_2_k_2_1280x720`, `gipsrestat720p_60f`, `kirland360p_60f`, `KristenAndSara_1280x720_60f`, `Lecture_1080P-3ce0_horizontal_clip_2_k_4_1280x720`, `LiveMusic_1080P-14af_horizontal_clip_2_k_6_1280x720`, `LiveMusic_1080P-157b_horizontal_clip_1_k_1_1280x720`, `LiveMusic_1080P-48d5_horizontal_clip_0_k_5_1280x720`, `LiveMusic_1080P-51f6_horizontal_clip_0_k_5_1280x720`, `LiveMusic_1080P-51f6_horizontal_clip_2_k_1_1280x720`, `LiveMusic_1080P-6d1a_horizontal_clip_1_k_4_1280x720`, `LiveMusic_1080P-7948_horizontal_clip_2_k_6_1280x720`, `LyricVideo_1080P-41ee_horizontal_clip_0_k_7_1280x720`, `LyricVideo_1080P-5a1f_horizontal_clip_0_k_7_1280x720`, `LyricVideo_1080P-725e_horizontal_clip_0_k_6_1280x720`, `mozzoom_240p`, `MusicVideo_1080P-0706_horizontal_clip_2_k_9_1280x720`, `MusicVideo_1080P-1a53_horizontal_clip_2_k_7_1280x720`, `MusicVideo_1080P-59c4_horizontal_clip_0_k_6_1280x720`, `Netflix_BarScene_640x360_lanc_8bit_60Hz_P420`, `Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f`, `NewsClip_1080P-27fb_horizontal_clip_1_k_2_1280x720`, `NewsClip_1080P-2eb0_horizontal_clip_1_k_1_1280x720`, `NewsClip_1080P-4241_horizontal_clip_2_k_4_1280x720`, `NewsClip_1080P-48ae_horizontal_clip_0_k_3_1280x720`, `PartyScene_832x480_50`, `Sports_1080P-19d8_horizontal_clip_1_k_1_1280x720`, `Sports_1080P-1bf7_horizontal_clip_0_k_8_1280x720`, `Sports_1080P-28a6_horizontal_clip_2_k_4_1280x720`, `Sports_1080P-3eb0_horizontal_clip_0_k_3_1280x720`, `station2_360p25_60f`, `testsrc_852x480_100frame_420p`, `thaloundeskmtg360p_60f`, `VerticalVideo_360P-579c` |
| PORT | @PORT | 5: `VerticalVideo_360P-52c1`, `VerticalVideo_480P-419c`, `VerticalVideo_480P-51b7`, `VerticalVideo_720P-44de`, `VerticalVideo_720P-6580` |
| PORTHD | @PORTHD | 3: `Vertical_DJ_1080x1920_24p`, `Vertical_Frog_24p_1080x1920`, `Vertical_Moon_5994_1080x1920` |
| SC | @SC | 14: `BigBuckBunnyStudio_1920x1080_60p_8byuv420`, `KristenAndSaraScreen_1920x1080_60p_8byuv420p`, `MobileDeviceScreenSharing`, `MobileDeviceScreenSharing_1078x2220_15fps`, `MobileDeviceScreenSharing_1080p`, `MobileDeviceScreenSharing_1080p_2`, `sc1080`, `SceneComposition_1`, `SceneComposition_1920x1080_15fps`, `SceneComposition_2`, `SceneComposition_3`, `Slides2_1920x1080_30fps_8bit_420`, `Spreadsheet_1920x1080_30fps_8bit_420`, `wikipedia_420` |
| SC10 | @SC10 | 1: `wikipedia_420_10bit` |
| STILL | @STILL | 11: `Agapanthus_Postbloom2`, `Berlin-Fernsehturm`, `Big_Easy_chair`, `BlueSky_360p25`, `Butterfly`, `ControlledBurn_1280x720p30_420`, `DrivingPOV_1280x720p_5994_10bit_420`, `FourPeople_480x270_60`, `Johnny_1280x720_60`, `KristenAndSara_1280x720_60`, `ParkJoy_480x270_50` |
| TINY | (named) | 2: `Meridian_UHD4k5994_HDR_P3PQ_1920x1080_8_128x64`, `Meridian_UHD4k5994_HDR_P3PQ_1920x1080_8_64x128` |
| SMALL8 | @s8 | 11: `blue_sky_360p_60f`, `c480`, `c480r`, `kirland360p_60f`, `mozzoom_240p`, `Netflix_BarScene_640x360_lanc_8bit_60Hz_P420`, `PartyScene_832x480_50`, `station2_360p25_60f`, `testsrc_852x480_100frame_420p`, `thaloundeskmtg360p_60f`, `VerticalVideo_360P-579c` |
| SMALL10 | @s10 | 5: `c478_10`, `kirland360p_60f_10bit`, `red_kayak_360p_60f_10bit`, `shields_640x360_60f_10bit`, `speed_bag_640x360_60f_10bit` |

| AV2-only special clip | Content |
|---|---|
| `sc720_10` | Spreadsheet (SVT-AV1 sc_test_set) scaled to 1280x720 10-bit, 1280x720 |
| `o177x145` | 177x145 odd size (crop of c480), 177x145 |
| `o66x34` | 66x34 odd size, 66x34 |
| `t16x16` | 16x16, 16x16 |
| `t8x8` | 8x8, 8x8 |
| `t2x2` | 2x2, 2x2 |
| `t1x1` | 1x1 (4:2:0 with odd size), 1x1 |
| `black480` | flat black 852x480, 852x480 |
| `noise480` | random noise 852x480, 852x480 |
| `scene480` | 15 frames Sarnoff + 15 frames RAND (hard scene cut), 852x480 |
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
| r2r_ra_crf_default_lp | r2r | `(defaults)` | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-7948_horizontal_clip_2_k_6_1280x720, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f, LOW8: testsrc_852x480_100frame_420p, LOW10: KristenAndSara_1280x720_60f_10bit |  |
| r2r_ra_crf_lp1 | r2r | `--lp 1` | M0,M1,M2,M3,M4,M5 | LOW8: kirland360p_60f, LOW10: vidyo4_720p_60fps_60f_10bit, LOW8: CoverSong_1080P-1b0c_horizontal_clip_2_k_6_1280x720, LOW10: kirland360p_60f_10bit |  |
| r2r_ra_crf_lp6 | r2r | `--lp 6` | M0,M1,M2,M3,M4,M5 | LOW8: Gaming_1080P-51fc_horizontal_clip_2_k_2_1280x720, LOW10: shields_640x360_60f_10bit, LOW8: LiveMusic_1080P-14af_horizontal_clip_2_k_6_1280x720, LOW10: dark720p_60f_10bit, LOW8: NewsClip_1080P-2eb0_horizontal_clip_1_k_1_1280x720 |  |
| r2r_ra_cqp | r2r | `--aq-mode 0 -q 120` | M0,M1,M2,M3,M4,M5 | LOW8: NewsClip_1080P-48ae_horizontal_clip_0_k_3_1280x720, LOW10: gipsrestat720p_60f_10bit, LOW8: KristenAndSara_1280x720_60f, LOW10: c478_10 |  |
| r2r_vbr_1pass | r2r | `--rc 1 --tbr 1000` | M0,M1,M2,M3,M4,M5 | LOW8: blue_sky_360p_60f, LOW10: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit, LOW8: c480, LOW10: speed_bag_640x360_60f_10bit, LOW8: Netflix_BarScene_640x360_lanc_8bit_60Hz_P420 |  |
| r2r_vbr_2pass | r2r | `--passes 2 --rc 1 --tbr 1000` | M0,M1,M2,M3,M4,M5 | LOW8: Gaming_1080P-4865_horizontal_clip_1_k_1_1280x720, LOW10: red_kayak_360p_60f_10bit, LOW8: VerticalVideo_360P-579c, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f |  |
| r2r_capped_crf | r2r | `--mbr 1500` | M0,M1,M2,M3,M4,M5 | LOW8: thaloundeskmtg360p_60f, LOW10: KristenAndSara_1280x720_60f_10bit, LOW8: NewsClip_1080P-27fb_horizontal_clip_1_k_2_1280x720, LOW10: vidyo4_720p_60fps_60f_10bit |  |
| r2r_ld_cbr | r2r | `--pred-struct 1 --rc 2 --tbr 1000` | M0,M1,M2,M3,M4,M5 | LOW8: Animation_1080P-4be3_horizontal_clip_1_k_4_1280x720, LOW10: kirland360p_60f_10bit, LOW8: mozzoom_240p, LOW10: shields_640x360_60f_10bit, LOW8: Sports_1080P-28a6_horizontal_clip_2_k_4_1280x720 | experimental |
| r2r_ld_crf | r2r | `--pred-struct 1` | M0,M1,M2,M3,M4,M5 | LOW8: Lecture_1080P-3ce0_horizontal_clip_2_k_4_1280x720, LOW10: dark720p_60f_10bit, LOW8: c720, LOW10: gipsrestat720p_60f_10bit | experimental |
| r2r_ai | r2r | `--pred-struct 0` | M0,M1,M2,M3,M4,M5 | LOW8: PartyScene_832x480_50, LOW10: c478_10, LOW8: Gaming_1080P-2e97_horizontal_clip_2_k_8_1280x720, LOW10: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit, LOW8: LyricVideo_1080P-5a1f_horizontal_clip_0_k_7_1280x720 | experimental |
| r2r_fd1 | r2r | `--fast-decode 1` | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-6d1a_horizontal_clip_1_k_4_1280x720, LOW10: speed_bag_640x360_60f_10bit, LOW8: station2_360p25_60f, LOW10: red_kayak_360p_60f_10bit |  |
| r2r_fd2 | r2r | `--fast-decode 2` | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-51f6_horizontal_clip_0_k_5_1280x720, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f, LOW8: Sports_1080P-19d8_horizontal_clip_1_k_1_1280x720, LOW10: KristenAndSara_1280x720_60f_10bit |  |
| r2r_tune_vmaf | r2r | `--tune 5` | M0,M1,M2,M3,M4,M5 | LOW8: MusicVideo_1080P-1a53_horizontal_clip_2_k_7_1280x720, LOW10: vidyo4_720p_60fps_60f_10bit, LOW8: LyricVideo_1080P-41ee_horizontal_clip_0_k_7_1280x720, LOW10: kirland360p_60f_10bit, LOW8: MusicVideo_1080P-0706_horizontal_clip_2_k_9_1280x720 |  |
| r2r_422 | r2r | `(defaults)` | M0,M1,M2,M3,M4,M5 | c480_422, c480_422_10 |  |
| r2r_444 | r2r | `(defaults)` | M0,M1,M2,M3,M4,M5 | c480_444, c480_444_10 |  |
| r2r_multiview2 | r2r | `--num-views 2 --multiview-interleaved-input 1 --multiview-recon-interleaved 1` | M0,M1,M2,M3,M4,M5 | mv2_480, mv2_478_10 |  |
| r2r_multiview4 | r2r | `--num-views 4 --multiview-interleaved-input 1 --multiview-recon-interleaved 1` | M0,M1,M2,M3,M4,M5 | mv4_480 |  |
| r2r_screen_content | r2r | `(defaults)` | M0,M1,M2,M3,M4,M5 | SC: wikipedia_420, SC10: wikipedia_420_10bit, SC: MobileDeviceScreenSharing |  |
| r2r_hd | r2r | `(defaults)` | M0,M1,M2,M3,M4,M5 | HD8: Meridian_UHD4k5994_HDR_P3PQ_1920x1080_30, HD10: guitar_hdr_amazon_1080p, HD8: Sports_1080P-78fa_horizontal_clip_2_k_2, HD10: SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_4, HD8: Vlog_1080P-5a19_horizontal_clip_0_k_8 |  |
| r2r_tiles | r2r | `--tile-columns 2 --tile-rows 1` | M0,M1,M2,M3,M4,M5 | HD8: Meridian_UHD4k5994_HDR_P3PQ_1920x1080_40, HD10: SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_22, HD8: AOV5_1920x1080_60_8bit_420, HD10: Netflix_Boat_1920x1080_60fps_8bit_420_60f_10bit |  |

## Presets and Formats (24 tests)

| Test | Check | Options | Presets | Clips | Warn |
|---|---|---|---|---|---|
| preset_sweep | conform | `--lp 1` | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-157b_horizontal_clip_1_k_1_1280x720, LOW10: shields_640x360_60f_10bit, PORT: VerticalVideo_360P-52c1, LOW8: LiveMusic_1080P-48d5_horizontal_clip_0_k_5_1280x720, LOW10: dark720p_60f_10bit, PORT: VerticalVideo_480P-419c, LOW8: NewsClip_1080P-4241_horizontal_clip_2_k_4_1280x720 |  |
| preset_sweep_sc | conform | `(defaults)` | M0,M1,M2,M3,M4,M5 | SC: KristenAndSaraScreen_1920x1080_60p_8byuv420p, SC: BigBuckBunnyStudio_1920x1080_60p_8byuv420 |  |
| preset_sweep_hd | conform | `(defaults)` | M0,M1,M2,M3,M4,M5 | HD8: WorldCupFarSky_1920x1080_30p, HD10: SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_3, HD8: Chimera_DCI4k2398p_HDR_P3PQ_1920x1080_5, HD10: STARCRAFT_60f_420_10bit |  |
| preset_6_clamped | compare | `--preset 5 \| --preset 6` | - | LOW8: Sports_1080P-1bf7_horizontal_clip_0_k_8_1280x720, LOW8: LiveMusic_1080P-51f6_horizontal_clip_2_k_1_1280x720 |  |
| preset_8_clamped | compare | `--preset 5 \| --preset 8` | - | LOW8: c480r, LOW8: LyricVideo_1080P-725e_horizontal_clip_0_k_6_1280x720, LOW8: Gaming_1080P-2927_horizontal_clip_2_k_10_1280x720 |  |
| preset_11_clamped | compare | `--preset 5 \| --preset 11` | - | LOW8: MusicVideo_1080P-59c4_horizontal_clip_0_k_6_1280x720, LOW8: Animation_720p |  |
| preset_13_clamped | compare | `--preset 5 \| --preset 13` | - | LOW8: gipsrestat720p_60f, LOW8: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f |  |
| chroma_422_444_all_presets | conform | `--lp 1` | M0,M1,M2,M3,M4,M5 | c480_422, c480_444, c480_422_10, c480_444_10 |  |
| chroma_hd | conform | `--lp 1` | M0,M1,M2,M3,M4,M5 | c720_422, c720_444_10, sc1080_444 |  |
| profile422_3 | conform | `--profile 3` | M0,M1,M2,M3,M4,M5 | c480_422, c480_422_10 |  |
| profile422_31 | conform | `--profile 31` | M0,M1,M2,M3,M4,M5 | c480_422, c480_422_10 |  |
| profile444_4 | conform | `--profile 4` | M0,M1,M2,M3,M4,M5 | c480_444, c480_444_10 |  |
| profile444_31 | conform | `--profile 31` | M0,M1,M2,M3,M4,M5 | c480_444, c480_444_10 |  |
| profile420_0 | conform | `--profile 0` | M0,M1,M2,M3,M4,M5 | LOW8: Sports_1080P-3eb0_horizontal_clip_0_k_3_1280x720, LOW10: gipsrestat720p_60f_10bit, LOW8: LiveMusic_1080P-7948_horizontal_clip_2_k_6_1280x720, LOW10: c478_10 |  |
| profile420_1 | conform | `--profile 1` | M0,M1,M2,M3,M4,M5 | LOW8: testsrc_852x480_100frame_420p, LOW10: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit, LOW8: kirland360p_60f, LOW10: speed_bag_640x360_60f_10bit, LOW8: CoverSong_1080P-1b0c_horizontal_clip_2_k_6_1280x720 |  |
| profile420_2 | conform | `--profile 2` | M0,M1,M2,M3,M4,M5 | LOW8: Gaming_1080P-51fc_horizontal_clip_2_k_2_1280x720, LOW10: red_kayak_360p_60f_10bit, LOW8: LiveMusic_1080P-14af_horizontal_clip_2_k_6_1280x720, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f |  |
| profile420_31 | conform | `--profile 31` | M0,M1,M2,M3,M4,M5 | LOW8: NewsClip_1080P-2eb0_horizontal_clip_1_k_1_1280x720, LOW10: KristenAndSara_1280x720_60f_10bit, LOW8: NewsClip_1080P-48ae_horizontal_clip_0_k_3_1280x720, LOW10: vidyo4_720p_60fps_60f_10bit, LOW8: KristenAndSara_1280x720_60f |  |
| profile_auto_422 | conform | `--profile 0` | M0,M1,M2,M3,M4,M5 | c480_422 | Automatically updating to profile 3 |
| profile_auto_444 | conform | `--profile 3` | M0,M1,M2,M3,M4,M5 | c480_444 | Automatically updating to profile 4 |
| raw_yuv_input | conform | `(defaults)` | M0,M1,M2,M3,M4,M5 | c480_yuv, c478_10_yuv, c480_422_yuv |  |
| y4m_vs_yuv | compare | `(none) \| @YUV` | M0,M1,M2,M3,M4,M5 | c480 |  |
| stdin_vs_file | compare | `(none) \| @STDIN` | M0,M1,M2,M3,M4,M5 | LOW8: blue_sky_360p_60f, LOW8: c480 |  |
| obu_vs_ivf | compare | `--ivf \| --obu` | M0,M1,M2,M3,M4,M5 | LOW8: Netflix_BarScene_640x360_lanc_8bit_60Hz_P420, LOW8: Gaming_1080P-4865_horizontal_clip_1_k_1_1280x720 |  |
| portrait | conform | `--lp 1` | M0,M1,M2,M3,M4,M5 | PORT: VerticalVideo_720P-44de, PORTHD: Vertical_DJ_1080x1920_24p, PORT: VerticalVideo_480P-51b7, PORTHD: Vertical_Frog_24p_1080x1920 |  |

## RateControl (76 tests)

| Test | Check | Options | Presets | Clips | Warn |
|---|---|---|---|---|---|
| qindex_0 | conform | `-q 0` | M0,M1,M2,M3,M4,M5 | LOW8: VerticalVideo_360P-579c, LOW10: kirland360p_60f_10bit, LOW8: thaloundeskmtg360p_60f, LOW10: shields_640x360_60f_10bit, LOW8: NewsClip_1080P-27fb_horizontal_clip_1_k_2_1280x720 |  |
| qindex_1 | conform | `-q 1` | M0,M1,M2,M3,M4,M5 | LOW8: Animation_1080P-4be3_horizontal_clip_1_k_4_1280x720, LOW10: dark720p_60f_10bit, LOW8: mozzoom_240p, LOW10: gipsrestat720p_60f_10bit |  |
| qindex_40 | conform | `-q 40` | M0,M1,M2,M3,M4,M5 | LOW8: Sports_1080P-28a6_horizontal_clip_2_k_4_1280x720, LOW10: c478_10, LOW8: Lecture_1080P-3ce0_horizontal_clip_2_k_4_1280x720, LOW10: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit, LOW8: c720 |  |
| qindex_120 | conform | `-q 120` | M0,M1,M2,M3,M4,M5 | LOW8: PartyScene_832x480_50, LOW10: speed_bag_640x360_60f_10bit, LOW8: Gaming_1080P-2e97_horizontal_clip_2_k_8_1280x720, LOW10: red_kayak_360p_60f_10bit |  |
| qindex_200 | conform | `-q 200` | M0,M1,M2,M3,M4,M5 | LOW8: LyricVideo_1080P-5a1f_horizontal_clip_0_k_7_1280x720, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f, LOW8: LiveMusic_1080P-6d1a_horizontal_clip_1_k_4_1280x720, LOW10: KristenAndSara_1280x720_60f_10bit |  |
| qindex_255 | conform | `-q 255` | M0,M1,M2,M3,M4,M5 | LOW8: station2_360p25_60f, LOW10: vidyo4_720p_60fps_60f_10bit, LOW8: LiveMusic_1080P-51f6_horizontal_clip_0_k_5_1280x720, LOW10: kirland360p_60f_10bit, LOW8: Sports_1080P-19d8_horizontal_clip_1_k_1_1280x720 |  |
| qindex10_-48 | conform | `-q -48` | M0,M1,M2,M3,M4,M5 | LOW10: shields_640x360_60f_10bit, LOW10: dark720p_60f_10bit, LOW10: gipsrestat720p_60f_10bit, LOW10: c478_10 |  |
| qindex10_-20 | conform | `-q -20` | M0,M1,M2,M3,M4,M5 | LOW10: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit, LOW10: speed_bag_640x360_60f_10bit, LOW10: red_kayak_360p_60f_10bit, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f, LOW10: KristenAndSara_1280x720_60f_10bit |  |
| crf_60 | conform | `--crf 60` | M0,M1,M2,M3,M4,M5 | LOW8: MusicVideo_1080P-1a53_horizontal_clip_2_k_7_1280x720, LOW10: vidyo4_720p_60fps_60f_10bit, LOW8: LyricVideo_1080P-41ee_horizontal_clip_0_k_7_1280x720, LOW10: kirland360p_60f_10bit |  |
| crf_180 | conform | `--crf 180` | M0,M1,M2,M3,M4,M5 | LOW8: MusicVideo_1080P-0706_horizontal_clip_2_k_9_1280x720, LOW10: shields_640x360_60f_10bit, LOW8: LiveMusic_1080P-157b_horizontal_clip_1_k_1_1280x720, LOW10: dark720p_60f_10bit |  |
| cqp_60@aq-mode_0 | conform | `--aq-mode 0 --cqp 60` | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-48d5_horizontal_clip_0_k_5_1280x720, LOW10: gipsrestat720p_60f_10bit, LOW8: NewsClip_1080P-4241_horizontal_clip_2_k_4_1280x720, LOW10: c478_10, LOW8: Sports_1080P-1bf7_horizontal_clip_0_k_8_1280x720 |  |
| cqp_180@aq-mode_0 | conform | `--aq-mode 0 --cqp 180` | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-51f6_horizontal_clip_2_k_1_1280x720, LOW10: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit, LOW8: c480r, LOW10: speed_bag_640x360_60f_10bit |  |
| tbr_100@rc_1 | conform | `--rc 1 --tbr 100` | M0,M1,M2,M3,M4,M5 | LOW8: LyricVideo_1080P-725e_horizontal_clip_0_k_6_1280x720, LOW10: red_kayak_360p_60f_10bit, LOW8: Gaming_1080P-2927_horizontal_clip_2_k_10_1280x720, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f, LOW8: MusicVideo_1080P-59c4_horizontal_clip_0_k_6_1280x720 |  |
| tbr_1000@rc_1 | conform | `--rc 1 --tbr 1000` | M0,M1,M2,M3,M4,M5 | LOW8: Animation_720p, LOW10: KristenAndSara_1280x720_60f_10bit, LOW8: gipsrestat720p_60f, LOW10: vidyo4_720p_60fps_60f_10bit |  |
| tbr_10000@rc_1 | conform | `--rc 1 --tbr 10000` | M0,M1,M2,M3,M4,M5 | LOW8: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f, LOW10: kirland360p_60f_10bit, LOW8: Sports_1080P-3eb0_horizontal_clip_0_k_3_1280x720, LOW10: shields_640x360_60f_10bit |  |
| tbr_100@pred-struct_1_rc_2 | conform | `--pred-struct 1 --rc 2 --tbr 100` | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-7948_horizontal_clip_2_k_6_1280x720, LOW10: dark720p_60f_10bit, LOW8: testsrc_852x480_100frame_420p, LOW10: gipsrestat720p_60f_10bit, LOW8: kirland360p_60f | experimental |
| tbr_1000@pred-struct_1_rc_2 | conform | `--pred-struct 1 --rc 2 --tbr 1000` | M0,M1,M2,M3,M4,M5 | LOW8: CoverSong_1080P-1b0c_horizontal_clip_2_k_6_1280x720, LOW10: c478_10, LOW8: Gaming_1080P-51fc_horizontal_clip_2_k_2_1280x720, LOW10: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit | experimental |
| tbr_5000@pred-struct_1_rc_2 | conform | `--pred-struct 1 --rc 2 --tbr 5000` | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-14af_horizontal_clip_2_k_6_1280x720, LOW10: speed_bag_640x360_60f_10bit, LOW8: NewsClip_1080P-2eb0_horizontal_clip_1_k_1_1280x720, LOW10: red_kayak_360p_60f_10bit, LOW8: NewsClip_1080P-48ae_horizontal_clip_0_k_3_1280x720 | experimental |
| vbr_multipass | multipass | `--rc 1 --tbr 1000` | M0,M1,M2,M3,M4,M5 | LOW8: KristenAndSara_1280x720_60f, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f, LOW8: blue_sky_360p_60f, LOW10: KristenAndSara_1280x720_60f_10bit |  |
| vbr_passes2 | conform | `--passes 2 --rc 1 --tbr 1000` | M0,M1,M2,M3,M4,M5 | LOW8: c480, LOW10: vidyo4_720p_60fps_60f_10bit, LOW8: Netflix_BarScene_640x360_lanc_8bit_60Hz_P420, LOW10: kirland360p_60f_10bit |  |
| mbr_300@rc_0 | conform | `--rc 0 --mbr 300` | M0,M1,M2,M3,M4,M5 | LOW8: Gaming_1080P-4865_horizontal_clip_1_k_1_1280x720, LOW10: shields_640x360_60f_10bit, LOW8: VerticalVideo_360P-579c, LOW10: dark720p_60f_10bit, LOW8: thaloundeskmtg360p_60f |  |
| mbr_1500@rc_0 | conform | `--rc 0 --mbr 1500` | M0,M1,M2,M3,M4,M5 | LOW8: NewsClip_1080P-27fb_horizontal_clip_1_k_2_1280x720, LOW10: gipsrestat720p_60f_10bit, LOW8: Animation_1080P-4be3_horizontal_clip_1_k_4_1280x720, LOW10: c478_10 |  |
| mbr_100000@rc_0 | conform | `--rc 0 --mbr 100000` | M0,M1,M2,M3,M4,M5 | LOW8: mozzoom_240p, LOW10: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit, LOW8: Sports_1080P-28a6_horizontal_clip_2_k_4_1280x720, LOW10: speed_bag_640x360_60f_10bit, LOW8: Lecture_1080P-3ce0_horizontal_clip_2_k_4_1280x720 |  |
| mbr-overshoot-pct_0@rc_0_mbr_800 | conform | `--rc 0 --mbr 800 --mbr-overshoot-pct 0` | M0,M1,M2,M3,M4,M5 | LOW8: c720, LOW10: red_kayak_360p_60f_10bit, LOW8: PartyScene_832x480_50, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f |  |
| mbr-overshoot-pct_50@rc_0_mbr_800 | conform | `--rc 0 --mbr 800 --mbr-overshoot-pct 50` | M0,M1,M2,M3,M4,M5 | LOW8: Gaming_1080P-2e97_horizontal_clip_2_k_8_1280x720, LOW10: KristenAndSara_1280x720_60f_10bit, LOW8: LyricVideo_1080P-5a1f_horizontal_clip_0_k_7_1280x720, LOW10: vidyo4_720p_60fps_60f_10bit |  |
| mbr-overshoot-pct_100@rc_0_mbr_800 | conform | `--rc 0 --mbr 800 --mbr-overshoot-pct 100` | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-6d1a_horizontal_clip_1_k_4_1280x720, LOW10: kirland360p_60f_10bit, LOW8: station2_360p25_60f, LOW10: shields_640x360_60f_10bit, LOW8: LiveMusic_1080P-51f6_horizontal_clip_0_k_5_1280x720 |  |
| min-qp_1@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --min-qp 1` | M0,M1,M2,M3,M4,M5 | LOW8: Sports_1080P-19d8_horizontal_clip_1_k_1_1280x720, LOW10: dark720p_60f_10bit, LOW8: MusicVideo_1080P-1a53_horizontal_clip_2_k_7_1280x720, LOW10: gipsrestat720p_60f_10bit |  |
| min-qp_100@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --min-qp 100` | M0,M1,M2,M3,M4,M5 | LOW8: LyricVideo_1080P-41ee_horizontal_clip_0_k_7_1280x720, LOW10: c478_10, LOW8: MusicVideo_1080P-0706_horizontal_clip_2_k_9_1280x720, LOW10: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit, LOW8: LiveMusic_1080P-157b_horizontal_clip_1_k_1_1280x720 |  |
| max-qp_100@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --max-qp 100` | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-48d5_horizontal_clip_0_k_5_1280x720, LOW10: speed_bag_640x360_60f_10bit, LOW8: NewsClip_1080P-4241_horizontal_clip_2_k_4_1280x720, LOW10: red_kayak_360p_60f_10bit |  |
| max-qp_255@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --max-qp 255` | M0,M1,M2,M3,M4,M5 | LOW8: Sports_1080P-1bf7_horizontal_clip_0_k_8_1280x720, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f, LOW8: LiveMusic_1080P-51f6_horizontal_clip_2_k_1_1280x720, LOW10: KristenAndSara_1280x720_60f_10bit |  |
| undershoot-pct_0@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --undershoot-pct 0` | M0,M1,M2,M3,M4,M5 | LOW8: c480r, LOW10: vidyo4_720p_60fps_60f_10bit, LOW8: LyricVideo_1080P-725e_horizontal_clip_0_k_6_1280x720, LOW10: kirland360p_60f_10bit, LOW8: Gaming_1080P-2927_horizontal_clip_2_k_10_1280x720 |  |
| undershoot-pct_50@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --undershoot-pct 50` | M0,M1,M2,M3,M4,M5 | LOW8: MusicVideo_1080P-59c4_horizontal_clip_0_k_6_1280x720, LOW10: shields_640x360_60f_10bit, LOW8: Animation_720p, LOW10: dark720p_60f_10bit |  |
| undershoot-pct_100@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --undershoot-pct 100` | M0,M1,M2,M3,M4,M5 | LOW8: gipsrestat720p_60f, LOW10: gipsrestat720p_60f_10bit, LOW8: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f, LOW10: c478_10, LOW8: Sports_1080P-3eb0_horizontal_clip_0_k_3_1280x720 |  |
| overshoot-pct_0@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --overshoot-pct 0` | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-7948_horizontal_clip_2_k_6_1280x720, LOW10: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit, LOW8: testsrc_852x480_100frame_420p, LOW10: speed_bag_640x360_60f_10bit |  |
| overshoot-pct_50@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --overshoot-pct 50` | M0,M1,M2,M3,M4,M5 | LOW8: kirland360p_60f, LOW10: red_kayak_360p_60f_10bit, LOW8: CoverSong_1080P-1b0c_horizontal_clip_2_k_6_1280x720, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f |  |
| overshoot-pct_100@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --overshoot-pct 100` | M0,M1,M2,M3,M4,M5 | LOW8: Gaming_1080P-51fc_horizontal_clip_2_k_2_1280x720, LOW10: KristenAndSara_1280x720_60f_10bit, LOW8: LiveMusic_1080P-14af_horizontal_clip_2_k_6_1280x720, LOW10: vidyo4_720p_60fps_60f_10bit, LOW8: NewsClip_1080P-2eb0_horizontal_clip_1_k_1_1280x720 |  |
| minsection-pct_0@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --minsection-pct 0` | M0,M1,M2,M3,M4,M5 | LOW8: NewsClip_1080P-48ae_horizontal_clip_0_k_3_1280x720, LOW10: kirland360p_60f_10bit, LOW8: KristenAndSara_1280x720_60f, LOW10: shields_640x360_60f_10bit |  |
| minsection-pct_100@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --minsection-pct 100` | M0,M1,M2,M3,M4,M5 | LOW8: blue_sky_360p_60f, LOW10: dark720p_60f_10bit, LOW8: c480, LOW10: gipsrestat720p_60f_10bit, LOW8: Netflix_BarScene_640x360_lanc_8bit_60Hz_P420 |  |
| maxsection-pct_0@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --maxsection-pct 0` | M0,M1,M2,M3,M4,M5 | LOW8: Gaming_1080P-4865_horizontal_clip_1_k_1_1280x720, LOW10: c478_10, LOW8: VerticalVideo_360P-579c, LOW10: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit |  |
| maxsection-pct_500@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --maxsection-pct 500` | M0,M1,M2,M3,M4,M5 | LOW8: thaloundeskmtg360p_60f, LOW10: speed_bag_640x360_60f_10bit, LOW8: NewsClip_1080P-27fb_horizontal_clip_1_k_2_1280x720, LOW10: red_kayak_360p_60f_10bit |  |
| maxsection-pct_10000@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --maxsection-pct 10000` | M0,M1,M2,M3,M4,M5 | LOW8: Animation_1080P-4be3_horizontal_clip_1_k_4_1280x720, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f, LOW8: mozzoom_240p, LOW10: KristenAndSara_1280x720_60f_10bit, LOW8: Sports_1080P-28a6_horizontal_clip_2_k_4_1280x720 |  |
| max-intra-bitrate-pct_0@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --max-intra-bitrate-pct 0` | M0,M1,M2,M3,M4,M5 | LOW8: Lecture_1080P-3ce0_horizontal_clip_2_k_4_1280x720, LOW10: vidyo4_720p_60fps_60f_10bit, LOW8: c720, LOW10: kirland360p_60f_10bit |  |
| max-intra-bitrate-pct_100@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --max-intra-bitrate-pct 100` | M0,M1,M2,M3,M4,M5 | LOW8: PartyScene_832x480_50, LOW10: shields_640x360_60f_10bit, LOW8: Gaming_1080P-2e97_horizontal_clip_2_k_8_1280x720, LOW10: dark720p_60f_10bit, LOW8: LyricVideo_1080P-5a1f_horizontal_clip_0_k_7_1280x720 |  |
| max-intra-bitrate-pct_300@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --max-intra-bitrate-pct 300` | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-6d1a_horizontal_clip_1_k_4_1280x720, LOW10: gipsrestat720p_60f_10bit, LOW8: station2_360p25_60f, LOW10: c478_10 |  |
| max-inter-bitrate-pct_0@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --max-inter-bitrate-pct 0` | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-51f6_horizontal_clip_0_k_5_1280x720, LOW10: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit, LOW8: Sports_1080P-19d8_horizontal_clip_1_k_1_1280x720, LOW10: speed_bag_640x360_60f_10bit |  |
| max-inter-bitrate-pct_300@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --max-inter-bitrate-pct 300` | M0,M1,M2,M3,M4,M5 | LOW8: MusicVideo_1080P-1a53_horizontal_clip_2_k_7_1280x720, LOW10: red_kayak_360p_60f_10bit, LOW8: LyricVideo_1080P-41ee_horizontal_clip_0_k_7_1280x720, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f, LOW8: MusicVideo_1080P-0706_horizontal_clip_2_k_9_1280x720 |  |
| recode-loop_0@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --recode-loop 0` | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-157b_horizontal_clip_1_k_1_1280x720, LOW10: KristenAndSara_1280x720_60f_10bit, LOW8: LiveMusic_1080P-48d5_horizontal_clip_0_k_5_1280x720, LOW10: vidyo4_720p_60fps_60f_10bit |  |
| recode-loop_1@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --recode-loop 1` | M0,M1,M2,M3,M4,M5 | LOW8: NewsClip_1080P-4241_horizontal_clip_2_k_4_1280x720, LOW10: kirland360p_60f_10bit, LOW8: Sports_1080P-1bf7_horizontal_clip_0_k_8_1280x720, LOW10: shields_640x360_60f_10bit, LOW8: LiveMusic_1080P-51f6_horizontal_clip_2_k_1_1280x720 |  |
| recode-loop_2@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --recode-loop 2` | M0,M1,M2,M3,M4,M5 | LOW8: c480r, LOW10: dark720p_60f_10bit, LOW8: LyricVideo_1080P-725e_horizontal_clip_0_k_6_1280x720, LOW10: gipsrestat720p_60f_10bit |  |
| recode-loop_4@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --recode-loop 4` | M0,M1,M2,M3,M4,M5 | LOW8: Gaming_1080P-2927_horizontal_clip_2_k_10_1280x720, LOW10: c478_10, LOW8: MusicVideo_1080P-59c4_horizontal_clip_0_k_6_1280x720, LOW10: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit |  |
| gop-constraint-rc_1@rc_1_tbr_1000 | conform | `--rc 1 --tbr 1000 --gop-constraint-rc 1` | M0,M1,M2,M3,M4,M5 | LOW8: Animation_720p, LOW10: speed_bag_640x360_60f_10bit, LOW8: gipsrestat720p_60f, LOW10: red_kayak_360p_60f_10bit, LOW8: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f |  |
| buf-sz_20@pred-struct_1_rc_2_tbr_1000 | conform | `--pred-struct 1 --rc 2 --tbr 1000 --buf-sz 20` | M0,M1,M2,M3,M4,M5 | LOW8: Sports_1080P-3eb0_horizontal_clip_0_k_3_1280x720, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f, LOW8: LiveMusic_1080P-7948_horizontal_clip_2_k_6_1280x720, LOW10: KristenAndSara_1280x720_60f_10bit | experimental |
| buf-sz_1000@pred-struct_1_rc_2_tbr_1000 | conform | `--pred-struct 1 --rc 2 --tbr 1000 --buf-sz 1000` | M0,M1,M2,M3,M4,M5 | LOW8: testsrc_852x480_100frame_420p, LOW10: vidyo4_720p_60fps_60f_10bit, LOW8: kirland360p_60f, LOW10: kirland360p_60f_10bit, LOW8: CoverSong_1080P-1b0c_horizontal_clip_2_k_6_1280x720 | experimental |
| buf-sz_10000@pred-struct_1_rc_2_tbr_1000 | conform | `--pred-struct 1 --rc 2 --tbr 1000 --buf-sz 10000` | M0,M1,M2,M3,M4,M5 | LOW8: Gaming_1080P-51fc_horizontal_clip_2_k_2_1280x720, LOW10: shields_640x360_60f_10bit, LOW8: LiveMusic_1080P-14af_horizontal_clip_2_k_6_1280x720, LOW10: dark720p_60f_10bit | experimental |
| buf-initial-sz_20@pred-struct_1_rc_2_tbr_1000 | conform | `--pred-struct 1 --rc 2 --tbr 1000 --buf-initial-sz 20` | M0,M1,M2,M3,M4,M5 | LOW8: NewsClip_1080P-2eb0_horizontal_clip_1_k_1_1280x720, LOW10: gipsrestat720p_60f_10bit, LOW8: NewsClip_1080P-48ae_horizontal_clip_0_k_3_1280x720, LOW10: c478_10 | experimental |
| buf-initial-sz_1000@pred-struct_1_rc_2_tbr_1000 | conform | `--pred-struct 1 --rc 2 --tbr 1000 --buf-initial-sz 1000` | M0,M1,M2,M3,M4,M5 | LOW8: KristenAndSara_1280x720_60f, LOW10: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit, LOW8: blue_sky_360p_60f, LOW10: speed_bag_640x360_60f_10bit, LOW8: c480 | experimental |
| buf-initial-sz_10000@pred-struct_1_rc_2_tbr_1000 | conform | `--pred-struct 1 --rc 2 --tbr 1000 --buf-initial-sz 10000` | M0,M1,M2,M3,M4,M5 | LOW8: Netflix_BarScene_640x360_lanc_8bit_60Hz_P420, LOW10: red_kayak_360p_60f_10bit, LOW8: Gaming_1080P-4865_horizontal_clip_1_k_1_1280x720, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f | experimental |
| buf-optimal-sz_20@pred-struct_1_rc_2_tbr_1000 | conform | `--pred-struct 1 --rc 2 --tbr 1000 --buf-optimal-sz 20` | M0,M1,M2,M3,M4,M5 | LOW8: VerticalVideo_360P-579c, LOW10: KristenAndSara_1280x720_60f_10bit, LOW8: thaloundeskmtg360p_60f, LOW10: vidyo4_720p_60fps_60f_10bit, LOW8: NewsClip_1080P-27fb_horizontal_clip_1_k_2_1280x720 | experimental |
| buf-optimal-sz_1000@pred-struct_1_rc_2_tbr_1000 | conform | `--pred-struct 1 --rc 2 --tbr 1000 --buf-optimal-sz 1000` | M0,M1,M2,M3,M4,M5 | LOW8: Animation_1080P-4be3_horizontal_clip_1_k_4_1280x720, LOW10: kirland360p_60f_10bit, LOW8: mozzoom_240p, LOW10: shields_640x360_60f_10bit | experimental |
| buf-optimal-sz_10000@pred-struct_1_rc_2_tbr_1000 | conform | `--pred-struct 1 --rc 2 --tbr 1000 --buf-optimal-sz 10000` | M0,M1,M2,M3,M4,M5 | LOW8: Sports_1080P-28a6_horizontal_clip_2_k_4_1280x720, LOW10: dark720p_60f_10bit, LOW8: Lecture_1080P-3ce0_horizontal_clip_2_k_4_1280x720, LOW10: gipsrestat720p_60f_10bit | experimental |
| max-inter-bitrate-pct_100@pred-struct_1_rc_2_tbr_1000 | conform | `--pred-struct 1 --rc 2 --tbr 1000 --max-inter-bitrate-pct 100` | M0,M1,M2,M3,M4,M5 | LOW8: c720, LOW10: c478_10, LOW8: PartyScene_832x480_50, LOW10: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit, LOW8: Gaming_1080P-2e97_horizontal_clip_2_k_8_1280x720 | experimental |
| use-fixed-qindex-offsets_1 | conform | `--use-fixed-qindex-offsets 1` | M0,M1,M2,M3,M4,M5 | LOW8: LyricVideo_1080P-5a1f_horizontal_clip_0_k_7_1280x720, LOW10: speed_bag_640x360_60f_10bit, LOW8: LiveMusic_1080P-6d1a_horizontal_clip_1_k_4_1280x720, LOW10: red_kayak_360p_60f_10bit |  |
| use-fixed-qindex-offsets_2 | conform | `--use-fixed-qindex-offsets 2` | M0,M1,M2,M3,M4,M5 | LOW8: station2_360p25_60f, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f, LOW8: LiveMusic_1080P-51f6_horizontal_clip_0_k_5_1280x720, LOW10: KristenAndSara_1280x720_60f_10bit, LOW8: Sports_1080P-19d8_horizontal_clip_1_k_1_1280x720 |  |
| key-frame-qindex-offset_-64@use-fixed-qindex-offsets_1 | conform | `--use-fixed-qindex-offsets 1 --key-frame-qindex-offset -64` | M0,M1,M2,M3,M4,M5 | LOW8: MusicVideo_1080P-1a53_horizontal_clip_2_k_7_1280x720, LOW10: vidyo4_720p_60fps_60f_10bit, LOW8: LyricVideo_1080P-41ee_horizontal_clip_0_k_7_1280x720, LOW10: kirland360p_60f_10bit |  |
| key-frame-qindex-offset_0@use-fixed-qindex-offsets_1 | conform | `--use-fixed-qindex-offsets 1 --key-frame-qindex-offset 0` | M0,M1,M2,M3,M4,M5 | LOW8: MusicVideo_1080P-0706_horizontal_clip_2_k_9_1280x720, LOW10: shields_640x360_60f_10bit, LOW8: LiveMusic_1080P-157b_horizontal_clip_1_k_1_1280x720, LOW10: dark720p_60f_10bit |  |
| key-frame-qindex-offset_63@use-fixed-qindex-offsets_1 | conform | `--use-fixed-qindex-offsets 1 --key-frame-qindex-offset 63` | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-48d5_horizontal_clip_0_k_5_1280x720, LOW10: gipsrestat720p_60f_10bit, LOW8: NewsClip_1080P-4241_horizontal_clip_2_k_4_1280x720, LOW10: c478_10, LOW8: Sports_1080P-1bf7_horizontal_clip_0_k_8_1280x720 |  |
| qindex-offsets_0_4_8_12_16@hierarchical-levels_4_use-fixed-qindex-offsets_1 | conform | `--hierarchical-levels 4 --use-fixed-qindex-offsets 1 --qindex-offsets 0,4,8,12,16` | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-51f6_horizontal_clip_2_k_1_1280x720, LOW10: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit, LOW8: c480r, LOW10: speed_bag_640x360_60f_10bit |  |
| qindex-offsets_-64_-32_0_32_63@hierarchical-levels_4_use-fixed-qindex-offsets_1 | conform | `--hierarchical-levels 4 --use-fixed-qindex-offsets 1 --qindex-offsets -64,-32,0,32,63` | M0,M1,M2,M3,M4,M5 | LOW8: LyricVideo_1080P-725e_horizontal_clip_0_k_6_1280x720, LOW10: red_kayak_360p_60f_10bit, LOW8: Gaming_1080P-2927_horizontal_clip_2_k_10_1280x720, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f, LOW8: MusicVideo_1080P-59c4_horizontal_clip_0_k_6_1280x720 |  |
| lambda-scale-factors_128_128_128_128_128_128_128 | conform | `--lambda-scale-factors 128,128,128,128,128,128,128` | M0,M1,M2,M3,M4,M5 | LOW8: Animation_720p, LOW10: KristenAndSara_1280x720_60f_10bit, LOW8: gipsrestat720p_60f, LOW10: vidyo4_720p_60fps_60f_10bit |  |
| lambda-scale-factors_64_128_256_128_128_128_512 | conform | `--lambda-scale-factors 64,128,256,128,128,128,512` | M0,M1,M2,M3,M4,M5 | LOW8: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f, LOW10: kirland360p_60f_10bit, LOW8: Sports_1080P-3eb0_horizontal_clip_0_k_3_1280x720, LOW10: shields_640x360_60f_10bit |  |
| qpfile | conform | `--use-q-file 1 --qpfile @QPFILE` | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-7948_horizontal_clip_2_k_6_1280x720, LOW10: dark720p_60f_10bit, LOW8: testsrc_852x480_100frame_420p, LOW10: gipsrestat720p_60f_10bit, LOW8: kirland360p_60f |  |
| aq-mode_0@rc_0 | conform | `--rc 0 --aq-mode 0` | M0,M1,M2,M3,M4,M5 | LOW8: CoverSong_1080P-1b0c_horizontal_clip_2_k_6_1280x720, LOW10: c478_10, LOW8: Gaming_1080P-51fc_horizontal_clip_2_k_2_1280x720, LOW10: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit |  |
| aq-mode_2@rc_0 | conform | `--rc 0 --aq-mode 2` | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-14af_horizontal_clip_2_k_6_1280x720, LOW10: speed_bag_640x360_60f_10bit, LOW8: NewsClip_1080P-2eb0_horizontal_clip_1_k_1_1280x720, LOW10: red_kayak_360p_60f_10bit, LOW8: NewsClip_1080P-48ae_horizontal_clip_0_k_3_1280x720 |  |
| startup-qp-offset_-63 | conform | `--startup-qp-offset -63` | M0,M1,M2,M3,M4,M5 | LOW8: KristenAndSara_1280x720_60f, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f, LOW8: blue_sky_360p_60f, LOW10: KristenAndSara_1280x720_60f_10bit |  |
| startup-qp-offset_0 | conform | `--startup-qp-offset 0` | M0,M1,M2,M3,M4,M5 | LOW8: c480, LOW10: vidyo4_720p_60fps_60f_10bit, LOW8: Netflix_BarScene_640x360_lanc_8bit_60Hz_P420, LOW10: kirland360p_60f_10bit |  |
| startup-qp-offset_63 | conform | `--startup-qp-offset 63` | M0,M1,M2,M3,M4,M5 | LOW8: Gaming_1080P-4865_horizontal_clip_1_k_1_1280x720, LOW10: shields_640x360_60f_10bit, LOW8: VerticalVideo_360P-579c, LOW10: dark720p_60f_10bit, LOW8: thaloundeskmtg360p_60f |  |

## GOP (33 tests)

| Test | Check | Options | Presets | Clips | Warn |
|---|---|---|---|---|---|
| pred-struct_0 | conform | `--pred-struct 0` | M0,M1,M2,M3,M4,M5 | LOW8: NewsClip_1080P-27fb_horizontal_clip_1_k_2_1280x720, LOW10: gipsrestat720p_60f_10bit, LOW8: Animation_1080P-4be3_horizontal_clip_1_k_4_1280x720, LOW10: c478_10 | experimental |
| pred-struct_1 | conform | `--pred-struct 1` | M0,M1,M2,M3,M4,M5 | LOW8: mozzoom_240p, LOW10: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit, LOW8: Sports_1080P-28a6_horizontal_clip_2_k_4_1280x720, LOW10: speed_bag_640x360_60f_10bit, LOW8: Lecture_1080P-3ce0_horizontal_clip_2_k_4_1280x720 | experimental |
| pred-struct_2 | conform | `--pred-struct 2` | M0,M1,M2,M3,M4,M5 | LOW8: c720, LOW10: red_kayak_360p_60f_10bit, LOW8: PartyScene_832x480_50, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f |  |
| keyint_-2 | conform | `--keyint -2` | M0,M1,M2,M3,M4,M5 | LOW8: Gaming_1080P-2e97_horizontal_clip_2_k_8_1280x720, LOW10: KristenAndSara_1280x720_60f_10bit, LOW8: LyricVideo_1080P-5a1f_horizontal_clip_0_k_7_1280x720, LOW10: vidyo4_720p_60fps_60f_10bit |  |
| keyint_-1 | conform | `--keyint -1` | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-6d1a_horizontal_clip_1_k_4_1280x720, LOW10: kirland360p_60f_10bit, LOW8: station2_360p25_60f, LOW10: shields_640x360_60f_10bit, LOW8: LiveMusic_1080P-51f6_horizontal_clip_0_k_5_1280x720 |  |
| keyint_0 | conform | `--keyint 0` | M0,M1,M2,M3,M4,M5 | LOW8: Sports_1080P-19d8_horizontal_clip_1_k_1_1280x720, LOW10: dark720p_60f_10bit, LOW8: MusicVideo_1080P-1a53_horizontal_clip_2_k_7_1280x720, LOW10: gipsrestat720p_60f_10bit |  |
| keyint_8 | conform | `--keyint 8` | M0,M1,M2,M3,M4,M5 | LOW8: LyricVideo_1080P-41ee_horizontal_clip_0_k_7_1280x720, LOW10: c478_10, LOW8: MusicVideo_1080P-0706_horizontal_clip_2_k_9_1280x720, LOW10: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit, LOW8: LiveMusic_1080P-157b_horizontal_clip_1_k_1_1280x720 |  |
| keyint_16 | conform | `--keyint 16` | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-48d5_horizontal_clip_0_k_5_1280x720, LOW10: speed_bag_640x360_60f_10bit, LOW8: NewsClip_1080P-4241_horizontal_clip_2_k_4_1280x720, LOW10: red_kayak_360p_60f_10bit |  |
| keyint_1s | conform | `--keyint 1s` | M0,M1,M2,M3,M4,M5 | LOW8: Sports_1080P-1bf7_horizontal_clip_0_k_8_1280x720, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f, LOW8: LiveMusic_1080P-51f6_horizontal_clip_2_k_1_1280x720, LOW10: KristenAndSara_1280x720_60f_10bit |  |
| keyint_1 | conform | `--keyint 1` | M0,M1,M2,M3,M4,M5 | LOW8: c480r, LOW10: vidyo4_720p_60fps_60f_10bit, LOW8: LyricVideo_1080P-725e_horizontal_clip_0_k_6_1280x720, LOW10: kirland360p_60f_10bit, LOW8: Gaming_1080P-2927_horizontal_clip_2_k_10_1280x720 | experimental |
| irefresh-type_1@keyint_16 | conform | `--keyint 16 --irefresh-type 1` | M0,M1,M2,M3,M4,M5 | LOW8: MusicVideo_1080P-59c4_horizontal_clip_0_k_6_1280x720, LOW10: shields_640x360_60f_10bit, LOW8: Animation_720p, LOW10: dark720p_60f_10bit |  |
| irefresh-type_2@keyint_16 | conform | `--keyint 16 --irefresh-type 2` | M0,M1,M2,M3,M4,M5 | LOW8: gipsrestat720p_60f, LOW10: gipsrestat720p_60f_10bit, LOW8: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f, LOW10: c478_10, LOW8: Sports_1080P-3eb0_horizontal_clip_0_k_3_1280x720 |  |
| hierarchical-levels_0 | conform | `--hierarchical-levels 0` | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-7948_horizontal_clip_2_k_6_1280x720, LOW10: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit, LOW8: testsrc_852x480_100frame_420p, LOW10: speed_bag_640x360_60f_10bit |  |
| hierarchical-levels_1 | conform | `--hierarchical-levels 1` | M0,M1,M2,M3,M4,M5 | LOW8: kirland360p_60f, LOW10: red_kayak_360p_60f_10bit, LOW8: CoverSong_1080P-1b0c_horizontal_clip_2_k_6_1280x720, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f |  |
| hierarchical-levels_2 | conform | `--hierarchical-levels 2` | M0,M1,M2,M3,M4,M5 | LOW8: Gaming_1080P-51fc_horizontal_clip_2_k_2_1280x720, LOW10: KristenAndSara_1280x720_60f_10bit, LOW8: LiveMusic_1080P-14af_horizontal_clip_2_k_6_1280x720, LOW10: vidyo4_720p_60fps_60f_10bit, LOW8: NewsClip_1080P-2eb0_horizontal_clip_1_k_1_1280x720 |  |
| hierarchical-levels_3 | conform | `--hierarchical-levels 3` | M0,M1,M2,M3,M4,M5 | LOW8: NewsClip_1080P-48ae_horizontal_clip_0_k_3_1280x720, LOW10: kirland360p_60f_10bit, LOW8: KristenAndSara_1280x720_60f, LOW10: shields_640x360_60f_10bit |  |
| hierarchical-levels_4 | conform | `--hierarchical-levels 4` | M0,M1,M2,M3,M4,M5 | LOW8: blue_sky_360p_60f, LOW10: dark720p_60f_10bit, LOW8: c480, LOW10: gipsrestat720p_60f_10bit, LOW8: Netflix_BarScene_640x360_lanc_8bit_60Hz_P420 |  |
| hierarchical-levels_5 | conform | `--hierarchical-levels 5` | M0,M1,M2,M3,M4,M5 | LOW8: Gaming_1080P-4865_horizontal_clip_1_k_1_1280x720, LOW10: c478_10, LOW8: VerticalVideo_360P-579c, LOW10: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit |  |
| enable-dg_0 | conform | `--enable-dg 0` | M0,M1,M2,M3,M4,M5 | LOW8: thaloundeskmtg360p_60f, LOW10: speed_bag_640x360_60f_10bit, LOW8: NewsClip_1080P-27fb_horizontal_clip_1_k_2_1280x720, LOW10: red_kayak_360p_60f_10bit |  |
| enable-dg_1 | conform | `--enable-dg 1` | M0,M1,M2,M3,M4,M5 | LOW8: Animation_1080P-4be3_horizontal_clip_1_k_4_1280x720, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f, LOW8: mozzoom_240p, LOW10: KristenAndSara_1280x720_60f_10bit, LOW8: Sports_1080P-28a6_horizontal_clip_2_k_4_1280x720 |  |
| startup-mg-size_0 | conform | `--startup-mg-size 0` | M0,M1,M2,M3,M4,M5 | LOW8: Lecture_1080P-3ce0_horizontal_clip_2_k_4_1280x720, LOW10: vidyo4_720p_60fps_60f_10bit, LOW8: c720, LOW10: kirland360p_60f_10bit |  |
| startup-mg-size_2 | conform | `--startup-mg-size 2` | M0,M1,M2,M3,M4,M5 | LOW8: PartyScene_832x480_50, LOW10: shields_640x360_60f_10bit, LOW8: Gaming_1080P-2e97_horizontal_clip_2_k_8_1280x720, LOW10: dark720p_60f_10bit, LOW8: LyricVideo_1080P-5a1f_horizontal_clip_0_k_7_1280x720 |  |
| startup-mg-size_3 | conform | `--startup-mg-size 3` | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-6d1a_horizontal_clip_1_k_4_1280x720, LOW10: gipsrestat720p_60f_10bit, LOW8: station2_360p25_60f, LOW10: c478_10 |  |
| startup-mg-size_4 | conform | `--startup-mg-size 4` | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-51f6_horizontal_clip_0_k_5_1280x720, LOW10: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit, LOW8: Sports_1080P-19d8_horizontal_clip_1_k_1_1280x720, LOW10: speed_bag_640x360_60f_10bit |  |
| lookahead_-1 | conform | `--lookahead -1` | M0,M1,M2,M3,M4,M5 | LOW8: MusicVideo_1080P-1a53_horizontal_clip_2_k_7_1280x720, LOW10: red_kayak_360p_60f_10bit, LOW8: LyricVideo_1080P-41ee_horizontal_clip_0_k_7_1280x720, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f, LOW8: MusicVideo_1080P-0706_horizontal_clip_2_k_9_1280x720 |  |
| lookahead_0 | conform | `--lookahead 0` | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-157b_horizontal_clip_1_k_1_1280x720, LOW10: KristenAndSara_1280x720_60f_10bit, LOW8: LiveMusic_1080P-48d5_horizontal_clip_0_k_5_1280x720, LOW10: vidyo4_720p_60fps_60f_10bit |  |
| lookahead_16 | conform | `--lookahead 16` | M0,M1,M2,M3,M4,M5 | LOW8: NewsClip_1080P-4241_horizontal_clip_2_k_4_1280x720, LOW10: kirland360p_60f_10bit, LOW8: Sports_1080P-1bf7_horizontal_clip_0_k_8_1280x720, LOW10: shields_640x360_60f_10bit, LOW8: LiveMusic_1080P-51f6_horizontal_clip_2_k_1_1280x720 |  |
| lookahead_120 | conform | `--lookahead 120` | M0,M1,M2,M3,M4,M5 | LOW8: c480r, LOW10: dark720p_60f_10bit, LOW8: LyricVideo_1080P-725e_horizontal_clip_0_k_6_1280x720, LOW10: gipsrestat720p_60f_10bit |  |
| force-key-frames_5f | conform | `--force-key-frames 5f` | M0,M1,M2,M3,M4,M5 | LOW8: Gaming_1080P-2927_horizontal_clip_2_k_10_1280x720, LOW10: c478_10, LOW8: MusicVideo_1080P-59c4_horizontal_clip_0_k_6_1280x720, LOW10: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit |  |
| force-key-frames_5f_12f | conform | `--force-key-frames 5f,12f` | M0,M1,M2,M3,M4,M5 | LOW8: Animation_720p, LOW10: speed_bag_640x360_60f_10bit, LOW8: gipsrestat720p_60f, LOW10: red_kayak_360p_60f_10bit, LOW8: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f |  |
| force-key-frames_0.5s | conform | `--force-key-frames 0.5s` | M0,M1,M2,M3,M4,M5 | LOW8: Sports_1080P-3eb0_horizontal_clip_0_k_3_1280x720, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f, LOW8: LiveMusic_1080P-7948_horizontal_clip_2_k_6_1280x720, LOW10: KristenAndSara_1280x720_60f_10bit |  |
| ld_hl0 | conform | `--pred-struct 1 --hierarchical-levels 0` | M0,M1,M2,M3,M4,M5 | LOW8: testsrc_852x480_100frame_420p, LOW10: vidyo4_720p_60fps_60f_10bit, LOW8: kirland360p_60f, LOW10: kirland360p_60f_10bit, LOW8: CoverSong_1080P-1b0c_horizontal_clip_2_k_6_1280x720 | experimental |
| scene_cut | conform | `--lp 1` | M0,M1,M2,M3,M4,M5 | scene480 |  |

## Tools (68 tests)

| Test | Check | Options | Presets | Clips | Warn |
|---|---|---|---|---|---|
| tile-columns_0 | conform | `--tile-columns 0` | M0,M1,M2,M3,M4,M5 | HD8: crowd_run_1080p50_8bit, HD10: SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_30, HD8: Wheat_1920x1080, HD10: SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_14 |  |
| tile-columns_1 | conform | `--tile-columns 1` | M0,M1,M2,M3,M4,M5 | HD8: Netflix_BoxingPractice_1920x1080_8bit_60Hz_P420, HD10: SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_6, HD8: TelevisionClip_1080P-3758_horizontal_clip_0_k_1, HD10: SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_8 |  |
| tile-columns_2 | conform | `--tile-columns 2` | M0,M1,M2,M3,M4,M5 | HD8: TelevisionClip_1080P-401e_horizontal_clip_2_k_8, HD10: rush_hour_1080p25_60f_10bit, HD8: rush_hour_1080p25_60f, HD10: SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_31, HD8: Animation_1080P-4be3_horizontal_clip_1_k_4 |  |
| tile-columns_3 | conform | `--tile-columns 3` | M0,M1,M2,M3,M4,M5 | HD8: Chimera_DCI4k5994p_HDR_P3PQ_1920x1080_25, HD10: SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_16, HD8: CosmosLaundromat_2k24p_HDR_P3PQ_35, HD10: SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_9 |  |
| tile-rows_0 | conform | `--tile-rows 0` | M0,M1,M2,M3,M4,M5 | HD8: TelevisionClip_1080P-5278_horizontal_clip_1_k_2, HD10: SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_25, HD8: Meridian_UHD4k5994_HDR_P3PQ_1920x1080_0, HD10: SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_23, HD8: Vlog_1080P-010b_horizontal_clip_1_k_5 |  |
| tile-rows_1 | conform | `--tile-rows 1` | M0,M1,M2,M3,M4,M5 | HD8: life_1080p30_60f, HD10: SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_2, HD8: Sports_1080P-6710_horizontal_clip_0_k_1, HD10: SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_11 |  |
| tile-rows_2 | conform | `--tile-rows 2` | M0,M1,M2,M3,M4,M5 | HD8: Vlog_1080P-2cda_horizontal_clip_0_k_1, HD10: SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_24, HD8: HowTo_1080P-13aa_horizontal_clip_1_k_8, HD10: SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_21 |  |
| tile-columns_slow_1 | conform | `--tile-columns 1` | M0,M1,M2,M3,M4,M5 | LOW8: Gaming_1080P-51fc_horizontal_clip_2_k_2_1280x720, LOW10: shields_640x360_60f_10bit, LOW8: LiveMusic_1080P-14af_horizontal_clip_2_k_6_1280x720, LOW10: dark720p_60f_10bit, LOW8: NewsClip_1080P-2eb0_horizontal_clip_1_k_1_1280x720 |  |
| tile-columns_slow_2 | conform | `--tile-columns 2` | M0,M1,M2,M3,M4,M5 | LOW8: NewsClip_1080P-48ae_horizontal_clip_0_k_3_1280x720, LOW10: gipsrestat720p_60f_10bit, LOW8: KristenAndSara_1280x720_60f, LOW10: c478_10 |  |
| enable-dlf_0 | conform | `--enable-dlf 0` | M0,M1,M2,M3,M4,M5 | LOW8: blue_sky_360p_60f, LOW10: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit, LOW8: c480, LOW10: speed_bag_640x360_60f_10bit, LOW8: Netflix_BarScene_640x360_lanc_8bit_60Hz_P420 |  |
| enable-dlf_1 | conform | `--enable-dlf 1` | M0,M1,M2,M3,M4,M5 | LOW8: Gaming_1080P-4865_horizontal_clip_1_k_1_1280x720, LOW10: red_kayak_360p_60f_10bit, LOW8: VerticalVideo_360P-579c, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f |  |
| enable-dlf_2 | conform | `--enable-dlf 2` | M0,M1,M2,M3,M4,M5 | LOW8: thaloundeskmtg360p_60f, LOW10: KristenAndSara_1280x720_60f_10bit, LOW8: NewsClip_1080P-27fb_horizontal_clip_1_k_2_1280x720, LOW10: vidyo4_720p_60fps_60f_10bit |  |
| enable-cdef_0 | conform | `--enable-cdef 0` | M0,M1,M2,M3,M4,M5 | LOW8: Animation_1080P-4be3_horizontal_clip_1_k_4_1280x720, LOW10: kirland360p_60f_10bit, LOW8: mozzoom_240p, LOW10: shields_640x360_60f_10bit, LOW8: Sports_1080P-28a6_horizontal_clip_2_k_4_1280x720 |  |
| enable-cdef_1 | conform | `--enable-cdef 1` | M0,M1,M2,M3,M4,M5 | LOW8: Lecture_1080P-3ce0_horizontal_clip_2_k_4_1280x720, LOW10: dark720p_60f_10bit, LOW8: c720, LOW10: gipsrestat720p_60f_10bit |  |
| enable-restoration_0 | conform | `--enable-restoration 0` | M0,M1,M2,M3,M4,M5 | LOW8: PartyScene_832x480_50, LOW10: c478_10, LOW8: Gaming_1080P-2e97_horizontal_clip_2_k_8_1280x720, LOW10: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit, LOW8: LyricVideo_1080P-5a1f_horizontal_clip_0_k_7_1280x720 |  |
| enable-restoration_1 | conform | `--enable-restoration 1` | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-6d1a_horizontal_clip_1_k_4_1280x720, LOW10: speed_bag_640x360_60f_10bit, LOW8: station2_360p25_60f, LOW10: red_kayak_360p_60f_10bit |  |
| enable-gdf_0 | conform | `--enable-gdf 0` | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-51f6_horizontal_clip_0_k_5_1280x720, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f, LOW8: Sports_1080P-19d8_horizontal_clip_1_k_1_1280x720, LOW10: KristenAndSara_1280x720_60f_10bit |  |
| enable-gdf_1 | conform | `--enable-gdf 1` | M0,M1,M2,M3,M4,M5 | LOW8: MusicVideo_1080P-1a53_horizontal_clip_2_k_7_1280x720, LOW10: vidyo4_720p_60fps_60f_10bit, LOW8: LyricVideo_1080P-41ee_horizontal_clip_0_k_7_1280x720, LOW10: kirland360p_60f_10bit, LOW8: MusicVideo_1080P-0706_horizontal_clip_2_k_9_1280x720 |  |
| enable-mfmv_0 | conform | `--enable-mfmv 0` | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-157b_horizontal_clip_1_k_1_1280x720, LOW10: shields_640x360_60f_10bit, LOW8: LiveMusic_1080P-48d5_horizontal_clip_0_k_5_1280x720, LOW10: dark720p_60f_10bit |  |
| enable-mfmv_1 | conform | `--enable-mfmv 1` | M0,M1,M2,M3,M4,M5 | LOW8: NewsClip_1080P-4241_horizontal_clip_2_k_4_1280x720, LOW10: gipsrestat720p_60f_10bit, LOW8: Sports_1080P-1bf7_horizontal_clip_0_k_8_1280x720, LOW10: c478_10, LOW8: LiveMusic_1080P-51f6_horizontal_clip_2_k_1_1280x720 |  |
| enable-tf_0 | conform | `--enable-tf 0` | M0,M1,M2,M3,M4,M5 | LOW8: c480r, LOW10: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit, LOW8: LyricVideo_1080P-725e_horizontal_clip_0_k_6_1280x720, LOW10: speed_bag_640x360_60f_10bit |  |
| enable-tf_1 | conform | `--enable-tf 1` | M0,M1,M2,M3,M4,M5 | LOW8: Gaming_1080P-2927_horizontal_clip_2_k_10_1280x720, LOW10: red_kayak_360p_60f_10bit, LOW8: MusicVideo_1080P-59c4_horizontal_clip_0_k_6_1280x720, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f |  |
| enable-tf_2 | conform | `--enable-tf 2` | M0,M1,M2,M3,M4,M5 | LOW8: Animation_720p, LOW10: KristenAndSara_1280x720_60f_10bit, LOW8: gipsrestat720p_60f, LOW10: vidyo4_720p_60fps_60f_10bit, LOW8: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f |  |
| enable-kf-tf_0 | conform | `--enable-kf-tf 0` | M0,M1,M2,M3,M4,M5 | LOW8: Sports_1080P-3eb0_horizontal_clip_0_k_3_1280x720, LOW10: kirland360p_60f_10bit, LOW8: LiveMusic_1080P-7948_horizontal_clip_2_k_6_1280x720, LOW10: shields_640x360_60f_10bit |  |
| enable-kf-tf_1 | conform | `--enable-kf-tf 1` | M0,M1,M2,M3,M4,M5 | LOW8: testsrc_852x480_100frame_420p, LOW10: dark720p_60f_10bit, LOW8: kirland360p_60f, LOW10: gipsrestat720p_60f_10bit, LOW8: CoverSong_1080P-1b0c_horizontal_clip_2_k_6_1280x720 |  |
| tf-strength_0 | conform | `--tf-strength 0` | M0,M1,M2,M3,M4,M5 | LOW8: Gaming_1080P-51fc_horizontal_clip_2_k_2_1280x720, LOW10: c478_10, LOW8: LiveMusic_1080P-14af_horizontal_clip_2_k_6_1280x720, LOW10: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit |  |
| tf-strength_2 | conform | `--tf-strength 2` | M0,M1,M2,M3,M4,M5 | LOW8: NewsClip_1080P-2eb0_horizontal_clip_1_k_1_1280x720, LOW10: speed_bag_640x360_60f_10bit, LOW8: NewsClip_1080P-48ae_horizontal_clip_0_k_3_1280x720, LOW10: red_kayak_360p_60f_10bit |  |
| tf-strength_4 | conform | `--tf-strength 4` | M0,M1,M2,M3,M4,M5 | LOW8: KristenAndSara_1280x720_60f, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f, LOW8: blue_sky_360p_60f, LOW10: KristenAndSara_1280x720_60f_10bit, LOW8: c480 |  |
| fast-decode_0 | conform | `--fast-decode 0` | M0,M1,M2,M3,M4,M5 | LOW8: Netflix_BarScene_640x360_lanc_8bit_60Hz_P420, LOW10: vidyo4_720p_60fps_60f_10bit, LOW8: Gaming_1080P-4865_horizontal_clip_1_k_1_1280x720, LOW10: kirland360p_60f_10bit |  |
| fast-decode_1 | conform | `--fast-decode 1` | M0,M1,M2,M3,M4,M5 | LOW8: VerticalVideo_360P-579c, LOW10: shields_640x360_60f_10bit, LOW8: thaloundeskmtg360p_60f, LOW10: dark720p_60f_10bit, LOW8: NewsClip_1080P-27fb_horizontal_clip_1_k_2_1280x720 |  |
| fast-decode_2 | conform | `--fast-decode 2` | M0,M1,M2,M3,M4,M5 | LOW8: Animation_1080P-4be3_horizontal_clip_1_k_4_1280x720, LOW10: gipsrestat720p_60f_10bit, LOW8: mozzoom_240p, LOW10: c478_10 |  |
| scm_0 | conform | `--scm 0` | M0,M1,M2,M3,M4,M5 | SC: Spreadsheet_1920x1080_30fps_8bit_420, SC10: wikipedia_420_10bit, LOW8: Sports_1080P-28a6_horizontal_clip_2_k_4_1280x720, SC: MobileDeviceScreenSharing_1080p_2, SC10: Lecture_1080P-3ce0_horizontal_clip_2_k_4_1280x720, LOW8: SceneComposition_1920x1080_15fps |  |
| scm_1 | conform | `--scm 1` | M0,M1,M2,M3,M4,M5 | SC: SceneComposition_3, SC10: wikipedia_420_10bit, LOW8: c720, SC: Slides2_1920x1080_30fps_8bit_420, SC10: PartyScene_832x480_50 |  |
| scm_2 | conform | `--scm 2` | M0,M1,M2,M3,M4,M5 | SC: SceneComposition_1, SC10: wikipedia_420_10bit, LOW8: Gaming_1080P-2e97_horizontal_clip_2_k_8_1280x720, SC: SceneComposition_2, SC10: LyricVideo_1080P-5a1f_horizontal_clip_0_k_7_1280x720, LOW8: MobileDeviceScreenSharing_1080p |  |
| tune_0 | conform | `--tune 0` | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-6d1a_horizontal_clip_1_k_4_1280x720, LOW10: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit, LOW8: station2_360p25_60f, LOW10: speed_bag_640x360_60f_10bit |  |
| tune_1 | conform | `--tune 1` | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-51f6_horizontal_clip_0_k_5_1280x720, LOW10: red_kayak_360p_60f_10bit, LOW8: Sports_1080P-19d8_horizontal_clip_1_k_1_1280x720, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f, LOW8: MusicVideo_1080P-1a53_horizontal_clip_2_k_7_1280x720 |  |
| tune_2 | conform | `--tune 2` | M0,M1,M2,M3,M4,M5 | LOW8: LyricVideo_1080P-41ee_horizontal_clip_0_k_7_1280x720, LOW10: KristenAndSara_1280x720_60f_10bit, LOW8: MusicVideo_1080P-0706_horizontal_clip_2_k_9_1280x720, LOW10: vidyo4_720p_60fps_60f_10bit |  |
| tune_4 | conform | `--tune 4` | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-157b_horizontal_clip_1_k_1_1280x720, LOW10: kirland360p_60f_10bit, LOW8: LiveMusic_1080P-48d5_horizontal_clip_0_k_5_1280x720, LOW10: shields_640x360_60f_10bit |  |
| tune_5 | conform | `--tune 5` | M0,M1,M2,M3,M4,M5 | LOW8: NewsClip_1080P-4241_horizontal_clip_2_k_4_1280x720, LOW10: dark720p_60f_10bit, LOW8: Sports_1080P-1bf7_horizontal_clip_0_k_8_1280x720, LOW10: gipsrestat720p_60f_10bit, LOW8: LiveMusic_1080P-51f6_horizontal_clip_2_k_1_1280x720 |  |
| tune_3@pred-struct_0 | conform | `--pred-struct 0 --tune 3` | M0,M1,M2,M3,M4,M5 | LOW8: c480r, LOW10: c478_10, LOW8: LyricVideo_1080P-725e_horizontal_clip_0_k_6_1280x720, LOW10: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit | experimental |
| tune_3@pred-struct_1 | conform | `--pred-struct 1 --tune 3` | M0,M1,M2,M3,M4,M5 | LOW8: Gaming_1080P-2927_horizontal_clip_2_k_10_1280x720, LOW10: speed_bag_640x360_60f_10bit, LOW8: MusicVideo_1080P-59c4_horizontal_clip_0_k_6_1280x720, LOW10: red_kayak_360p_60f_10bit, LOW8: Animation_720p | experimental |
| fast-decode_1@tune_0 | conform | `--tune 0 --fast-decode 1` | M0,M1,M2,M3,M4,M5 | LOW8: gipsrestat720p_60f, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f, LOW8: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f, LOW10: KristenAndSara_1280x720_60f_10bit |  |
| fast-decode_2@tune_0 | conform | `--tune 0 --fast-decode 2` | M0,M1,M2,M3,M4,M5 | LOW8: Sports_1080P-3eb0_horizontal_clip_0_k_3_1280x720, LOW10: vidyo4_720p_60fps_60f_10bit, LOW8: LiveMusic_1080P-7948_horizontal_clip_2_k_6_1280x720, LOW10: kirland360p_60f_10bit |  |
| enable-variance-boost_0 | conform | `--enable-variance-boost 0` | M0,M1,M2,M3,M4,M5 | LOW8: testsrc_852x480_100frame_420p, LOW10: shields_640x360_60f_10bit, LOW8: kirland360p_60f, LOW10: dark720p_60f_10bit, LOW8: CoverSong_1080P-1b0c_horizontal_clip_2_k_6_1280x720 |  |
| enable-variance-boost_1 | conform | `--enable-variance-boost 1` | M0,M1,M2,M3,M4,M5 | LOW8: Gaming_1080P-51fc_horizontal_clip_2_k_2_1280x720, LOW10: gipsrestat720p_60f_10bit, LOW8: LiveMusic_1080P-14af_horizontal_clip_2_k_6_1280x720, LOW10: c478_10 |  |
| variance-boost-strength_1@enable-variance-boost_1 | conform | `--enable-variance-boost 1 --variance-boost-strength 1` | M0,M1,M2,M3,M4,M5 | LOW8: NewsClip_1080P-2eb0_horizontal_clip_1_k_1_1280x720, LOW10: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit, LOW8: NewsClip_1080P-48ae_horizontal_clip_0_k_3_1280x720, LOW10: speed_bag_640x360_60f_10bit, LOW8: KristenAndSara_1280x720_60f |  |
| variance-boost-strength_4@enable-variance-boost_1 | conform | `--enable-variance-boost 1 --variance-boost-strength 4` | M0,M1,M2,M3,M4,M5 | LOW8: blue_sky_360p_60f, LOW10: red_kayak_360p_60f_10bit, LOW8: c480, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f |  |
| variance-octile_1@enable-variance-boost_1 | conform | `--enable-variance-boost 1 --variance-octile 1` | M0,M1,M2,M3,M4,M5 | LOW8: Netflix_BarScene_640x360_lanc_8bit_60Hz_P420, LOW10: KristenAndSara_1280x720_60f_10bit, LOW8: Gaming_1080P-4865_horizontal_clip_1_k_1_1280x720, LOW10: vidyo4_720p_60fps_60f_10bit |  |
| variance-octile_8@enable-variance-boost_1 | conform | `--enable-variance-boost 1 --variance-octile 8` | M0,M1,M2,M3,M4,M5 | LOW8: VerticalVideo_360P-579c, LOW10: kirland360p_60f_10bit, LOW8: thaloundeskmtg360p_60f, LOW10: shields_640x360_60f_10bit, LOW8: NewsClip_1080P-27fb_horizontal_clip_1_k_2_1280x720 |  |
| variance-boost-curve_0@enable-variance-boost_1 | conform | `--enable-variance-boost 1 --variance-boost-curve 0` | M0,M1,M2,M3,M4,M5 | LOW8: Animation_1080P-4be3_horizontal_clip_1_k_4_1280x720, LOW10: dark720p_60f_10bit, LOW8: mozzoom_240p, LOW10: gipsrestat720p_60f_10bit |  |
| variance-boost-curve_1@enable-variance-boost_1 | conform | `--enable-variance-boost 1 --variance-boost-curve 1` | M0,M1,M2,M3,M4,M5 | LOW8: Sports_1080P-28a6_horizontal_clip_2_k_4_1280x720, LOW10: c478_10, LOW8: Lecture_1080P-3ce0_horizontal_clip_2_k_4_1280x720, LOW10: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit, LOW8: c720 |  |
| variance-boost-curve_2@enable-variance-boost_1 | conform | `--enable-variance-boost 1 --variance-boost-curve 2` | M0,M1,M2,M3,M4,M5 | LOW8: PartyScene_832x480_50, LOW10: speed_bag_640x360_60f_10bit, LOW8: Gaming_1080P-2e97_horizontal_clip_2_k_8_1280x720, LOW10: red_kayak_360p_60f_10bit |  |
| qp-scale-compress-strength_0 | conform | `--qp-scale-compress-strength 0` | M0,M1,M2,M3,M4,M5 | LOW8: LyricVideo_1080P-5a1f_horizontal_clip_0_k_7_1280x720, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f, LOW8: LiveMusic_1080P-6d1a_horizontal_clip_1_k_4_1280x720, LOW10: KristenAndSara_1280x720_60f_10bit |  |
| qp-scale-compress-strength_3 | conform | `--qp-scale-compress-strength 3` | M0,M1,M2,M3,M4,M5 | LOW8: station2_360p25_60f, LOW10: vidyo4_720p_60fps_60f_10bit, LOW8: LiveMusic_1080P-51f6_horizontal_clip_0_k_5_1280x720, LOW10: kirland360p_60f_10bit, LOW8: Sports_1080P-19d8_horizontal_clip_1_k_1_1280x720 |  |
| luminance-qp-bias_0 | conform | `--luminance-qp-bias 0` | M0,M1,M2,M3,M4,M5 | LOW8: MusicVideo_1080P-1a53_horizontal_clip_2_k_7_1280x720, LOW10: shields_640x360_60f_10bit, LOW8: LyricVideo_1080P-41ee_horizontal_clip_0_k_7_1280x720, LOW10: dark720p_60f_10bit |  |
| luminance-qp-bias_50 | conform | `--luminance-qp-bias 50` | M0,M1,M2,M3,M4,M5 | LOW8: MusicVideo_1080P-0706_horizontal_clip_2_k_9_1280x720, LOW10: gipsrestat720p_60f_10bit, LOW8: LiveMusic_1080P-157b_horizontal_clip_1_k_1_1280x720, LOW10: c478_10, LOW8: LiveMusic_1080P-48d5_horizontal_clip_0_k_5_1280x720 |  |
| luminance-qp-bias_100 | conform | `--luminance-qp-bias 100` | M0,M1,M2,M3,M4,M5 | LOW8: NewsClip_1080P-4241_horizontal_clip_2_k_4_1280x720, LOW10: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit, LOW8: Sports_1080P-1bf7_horizontal_clip_0_k_8_1280x720, LOW10: speed_bag_640x360_60f_10bit |  |
| sharpness_-7 | conform | `--sharpness -7` | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-51f6_horizontal_clip_2_k_1_1280x720, LOW10: red_kayak_360p_60f_10bit, LOW8: c480r, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f |  |
| sharpness_0 | conform | `--sharpness 0` | M0,M1,M2,M3,M4,M5 | LOW8: LyricVideo_1080P-725e_horizontal_clip_0_k_6_1280x720, LOW10: KristenAndSara_1280x720_60f_10bit, LOW8: Gaming_1080P-2927_horizontal_clip_2_k_10_1280x720, LOW10: vidyo4_720p_60fps_60f_10bit, LOW8: MusicVideo_1080P-59c4_horizontal_clip_0_k_6_1280x720 |  |
| sharpness_7 | conform | `--sharpness 7` | M0,M1,M2,M3,M4,M5 | LOW8: Animation_720p, LOW10: kirland360p_60f_10bit, LOW8: gipsrestat720p_60f, LOW10: shields_640x360_60f_10bit |  |
| ac-bias_0 | conform | `--ac-bias 0` | M0,M1,M2,M3,M4,M5 | LOW8: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f, LOW10: dark720p_60f_10bit, LOW8: Sports_1080P-3eb0_horizontal_clip_0_k_3_1280x720, LOW10: gipsrestat720p_60f_10bit, LOW8: LiveMusic_1080P-7948_horizontal_clip_2_k_6_1280x720 |  |
| ac-bias_1.5 | conform | `--ac-bias 1.5` | M0,M1,M2,M3,M4,M5 | LOW8: testsrc_852x480_100frame_420p, LOW10: c478_10, LOW8: kirland360p_60f, LOW10: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit |  |
| ac-bias_8 | conform | `--ac-bias 8` | M0,M1,M2,M3,M4,M5 | LOW8: CoverSong_1080P-1b0c_horizontal_clip_2_k_6_1280x720, LOW10: speed_bag_640x360_60f_10bit, LOW8: Gaming_1080P-51fc_horizontal_clip_2_k_2_1280x720, LOW10: red_kayak_360p_60f_10bit |  |
| enable-stat-report_1 | conform | `--enable-stat-report 1` | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-14af_horizontal_clip_2_k_6_1280x720, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f, LOW8: NewsClip_1080P-2eb0_horizontal_clip_1_k_1_1280x720, LOW10: KristenAndSara_1280x720_60f_10bit, LOW8: NewsClip_1080P-48ae_horizontal_clip_0_k_3_1280x720 |  |
| film-grain-denoise_0 | conform | `--film-grain-denoise 0` | M0,M1,M2,M3,M4,M5 | LOW8: KristenAndSara_1280x720_60f, LOW8: blue_sky_360p_60f |  |
| film-grain-denoise_1 | conform | `--film-grain-denoise 1` | M0,M1,M2,M3,M4,M5 | LOW8: c480, LOW8: Netflix_BarScene_640x360_lanc_8bit_60Hz_P420 |  |
| adaptive-film-grain_0 | conform | `--adaptive-film-grain 0` | M0,M1,M2,M3,M4,M5 | LOW8: Gaming_1080P-4865_horizontal_clip_1_k_1_1280x720, LOW8: VerticalVideo_360P-579c |  |
| adaptive-film-grain_1 | conform | `--adaptive-film-grain 1` | M0,M1,M2,M3,M4,M5 | LOW8: thaloundeskmtg360p_60f, LOW8: NewsClip_1080P-27fb_horizontal_clip_1_k_2_1280x720, LOW8: Animation_1080P-4be3_horizontal_clip_1_k_4_1280x720 |  |

## Combinations (27 tests)

| Test | Check | Options | Presets | Clips | Warn |
|---|---|---|---|---|---|
| combo_tune0_vbr | conform | `--tune 0 --rc 1 --tbr 1000` | M0,M1,M2,M3,M4,M5 | LOW8: mozzoom_240p, LOW10: vidyo4_720p_60fps_60f_10bit, LOW8: Sports_1080P-28a6_horizontal_clip_2_k_4_1280x720, LOW10: kirland360p_60f_10bit |  |
| combo_tune1_vbr | conform | `--tune 1 --rc 1 --tbr 1000` | M0,M1,M2,M3,M4,M5 | LOW8: Lecture_1080P-3ce0_horizontal_clip_2_k_4_1280x720, LOW10: shields_640x360_60f_10bit, LOW8: c720, LOW10: dark720p_60f_10bit |  |
| combo_tune1_cbr_ld | conform | `--tune 1 --pred-struct 1 --rc 2 --tbr 1000` | M0,M1,M2,M3,M4,M5 | LOW8: PartyScene_832x480_50, LOW10: gipsrestat720p_60f_10bit, LOW8: Gaming_1080P-2e97_horizontal_clip_2_k_8_1280x720, LOW10: c478_10, LOW8: LyricVideo_1080P-5a1f_horizontal_clip_0_k_7_1280x720 | experimental |
| combo_tune0_ld | conform | `--tune 0 --pred-struct 1` | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-6d1a_horizontal_clip_1_k_4_1280x720, LOW10: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit, LOW8: station2_360p25_60f, LOW10: speed_bag_640x360_60f_10bit | forced to 1 |
| combo_tune2_ai | conform | `--tune 2 --pred-struct 0` | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-51f6_horizontal_clip_0_k_5_1280x720, LOW10: red_kayak_360p_60f_10bit, LOW8: Sports_1080P-19d8_horizontal_clip_1_k_1_1280x720, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f, LOW8: MusicVideo_1080P-1a53_horizontal_clip_2_k_7_1280x720 | experimental |
| combo_tune4_ai | conform | `--tune 4 --pred-struct 0` | M0,M1,M2,M3,M4,M5 | LOW8: LyricVideo_1080P-41ee_horizontal_clip_0_k_7_1280x720, LOW10: KristenAndSara_1280x720_60f_10bit, LOW8: MusicVideo_1080P-0706_horizontal_clip_2_k_9_1280x720, LOW10: vidyo4_720p_60fps_60f_10bit | experimental |
| combo_vmaf_fd2_tiles | conform | `--tune 5 --fast-decode 2 --tile-columns 1` | M0,M1,M2,M3,M4,M5 | HD8: CosmosLaundromat_2k24p_HDR_P3PQ_15, HD10: SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_19, HD8: Gaming_1080P-4865_horizontal_clip_1_k_1, HD10: SolLevante_HDR10_r2020_ST2084_UHD_24fps_1000nit_1920x1080_26 |  |
| combo_fd2_vbr_2pass | conform | `--fast-decode 2 --passes 2 --rc 1 --tbr 1000` | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-157b_horizontal_clip_1_k_1_1280x720, LOW10: kirland360p_60f_10bit, LOW8: LiveMusic_1080P-48d5_horizontal_clip_0_k_5_1280x720, LOW10: shields_640x360_60f_10bit, LOW8: NewsClip_1080P-4241_horizontal_clip_2_k_4_1280x720 |  |
| combo_hl5_keyint8 | conform | `--hierarchical-levels 5 --keyint 8` | M0,M1,M2,M3,M4,M5 | LOW8: Sports_1080P-1bf7_horizontal_clip_0_k_8_1280x720, LOW10: dark720p_60f_10bit, LOW8: LiveMusic_1080P-51f6_horizontal_clip_2_k_1_1280x720, LOW10: gipsrestat720p_60f_10bit |  |
| combo_open_gop_vbr | conform | `--irefresh-type 1 --keyint 16 --rc 1 --tbr 1000` | M0,M1,M2,M3,M4,M5 | LOW8: c480r, LOW10: c478_10, LOW8: LyricVideo_1080P-725e_horizontal_clip_0_k_6_1280x720, LOW10: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f_10bit, LOW8: Gaming_1080P-2927_horizontal_clip_2_k_10_1280x720 |  |
| combo_all_off | conform | `--enable-dlf 0 --enable-cdef 0 --enable-restoration 0 --enable-gdf 0 --enable-tf 0 --enable-mfmv 0` | M0,M1,M2,M3,M4,M5 | LOW8: MusicVideo_1080P-59c4_horizontal_clip_0_k_6_1280x720, LOW10: speed_bag_640x360_60f_10bit, LOW8: Animation_720p, LOW10: red_kayak_360p_60f_10bit |  |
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
| small_sizes | conform | `--lp 1` | M0,M1,M2,M3,M4,M5 | Meridian_UHD4k5994_HDR_P3PQ_1920x1080_8_128x64, Meridian_UHD4k5994_HDR_P3PQ_1920x1080_8_64x128, o177x145, o66x34, t16x16 |  |
| tiny_sizes | nocrash | `--lp 1` | M0,M1,M2,M3,M4,M5 | t8x8, t2x2, t1x1 |  |
| content_black_noise | conform | `--lp 1` | M0,M1,M2,M3,M4,M5 | black480, noise480, corrupt480 |  |
| still_image_avif | conform | `--avif 1` (-n 1) | M0,M1,M2,M3,M4,M5 | STILL: KristenAndSara_1280x720_60, STILL: DrivingPOV_1280x720p_5994_10bit_420, STILL: Butterfly, STILL: ParkJoy_480x270_50 |  |
| single_frame | conform | `(defaults)` (-n 1) | M0,M1,M2,M3,M4,M5 | LOW8: gipsrestat720p_60f, LOW10: Netflix_BarScene_1280x720_60fps_true_10bit_420_60f, LOW8: Netflix_RollerCoaster_1280x720_60fps_8bit_420_60f, LOW10: KristenAndSara_1280x720_60f_10bit, LOW8: Sports_1080P-3eb0_horizontal_clip_0_k_3_1280x720 |  |
| loop_input | conform | `--lp 1` (-n 75) | M0,M1,M2,M3,M4,M5 | LOW8: LiveMusic_1080P-7948_horizontal_clip_2_k_6_1280x720, LOW8: testsrc_852x480_100frame_420p |  |
| skip_15 | compare | `--skip 15 \| @TAIL15` (-n 15) | M0,M1,M2,M3,M4,M5 | c480 |  |
| buffered_input | compare | `(none) \| --nb 30` | M0,M1,M2,M3,M4,M5 | c480_yuv |  |
| injector | compare | `(none) \| --inj 1 --inj-frm-rt 240` | M0,M1,M2,M3,M4,M5 | LOW8: kirland360p_60f, LOW8: CoverSong_1080P-1b0c_horizontal_clip_2_k_6_1280x720 |  |
| lp_compare | compare | `--lp 1 \| --lp 0 \| --lp 2 \| --lp 4 \| --lp 6` | M0,M1,M2,M3,M4,M5 | LOW8: Gaming_1080P-51fc_horizontal_clip_2_k_2_1280x720, LOW10: vidyo4_720p_60fps_60f_10bit, LOW8: LiveMusic_1080P-14af_horizontal_clip_2_k_6_1280x720, LOW10: kirland360p_60f_10bit, LOW8: NewsClip_1080P-2eb0_horizontal_clip_1_k_1_1280x720 |  |
| asm_compare | compare | `--asm avx2 \| --asm c \| --asm sse2 \| --asm ssse3 \| --asm sse4_1 \| --asm avx512` | M0,M1,M2,M3,M4,M5 | LOW8: NewsClip_1080P-48ae_horizontal_clip_0_k_3_1280x720, LOW10: shields_640x360_60f_10bit, c480_444_10, LOW8: KristenAndSara_1280x720_60f, LOW10: dark720p_60f_10bit |  |
| config_file | compare | `--keyint 16 --hierarchical-levels 3 --tune 0 --fast-decode 1 --enable-tf 0 \| @CFG` | M0,M1,M2,M3,M4,M5 | LOW8: blue_sky_360p_60f, LOW8: c480 |  |
| svtav2_params | compare | `--keyint 16 --hierarchical-levels 3 --tune 0 --fast-decode 1 --enable-tf 0 \| --svtav2-params keyint=16:hierarchical-levels=3:tune=0:fast-decode=1:enable-tf=0` | M0,M1,M2,M3,M4,M5 | LOW8: Netflix_BarScene_640x360_lanc_8bit_60Hz_P420, LOW8: Gaming_1080P-4865_horizontal_clip_1_k_1_1280x720, LOW8: VerticalVideo_360P-579c |  |
| color_description_9@transfer-characteristics_16_matrix-coefficients_9_color-range_1 | conform | `--transfer-characteristics 16 --matrix-coefficients 9 --color-range 1 --color-primaries 9` | M0,M1,M2,M3,M4,M5 | c478_10 | not signaled |
| check_config | conform | `(defaults)` | M0,M1,M2,M3,M4,M5 | LOW8: thaloundeskmtg360p_60f, LOW8: NewsClip_1080P-27fb_horizontal_clip_1_k_2_1280x720 |  |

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
| debug_r2r_ra_crf | r2r | `(defaults)` | M0,M1,M2,M3,M4,M5 | SMALL8: testsrc_852x480_100frame_420p |  |
| debug_vbr | conform | `--rc 1 --tbr 1000` | M0,M1,M2,M3,M4,M5 | SMALL8: kirland360p_60f |  |
| debug_ld_cbr | conform | `--pred-struct 1 --rc 2 --tbr 1000` | M0,M1,M2,M3,M4,M5 | SMALL8: blue_sky_360p_60f | experimental |
| debug_ai | conform | `--pred-struct 0` | M0,M1,M2,M3,M4,M5 | SMALL8: c480 | experimental |
| debug_fd2 | conform | `--fast-decode 2` | M0,M1,M2,M3,M4,M5 | SMALL8: Netflix_BarScene_640x360_lanc_8bit_60Hz_P420 |  |
| debug_tune5 | conform | `--tune 5` | M0,M1,M2,M3,M4,M5 | SMALL8: VerticalVideo_360P-579c |  |
| debug_10bit | conform | `(defaults)` | M0,M1,M2,M3,M4,M5 | SMALL10: kirland360p_60f_10bit |  |
| debug_422_10 | conform | `(defaults)` | M0,M1,M2,M3,M4,M5 | c480_422_10 |  |
| debug_444 | conform | `(defaults)` | M0,M1,M2,M3,M4,M5 | c480_444 |  |
| debug_sc | conform | `(defaults)` | M0,M1,M2,M3,M4,M5 | sc720_10 |  |
| debug_small | conform | `(defaults)` | M0,M1,M2,M3,M4,M5 | o177x145, t16x16 |  |
| debug_tiles | conform | `--tile-columns 2 --tile-rows 1` | M3,M4,M5 | HD8: Chimera_DCI4k5994p_HDR_P3PQ_1920x1080_10 |  |
| debug_multiview2 | conform | `--num-views 2 --multiview-interleaved-input 1 --multiview-recon-interleaved 1` | M0,M1,M2,M3,M4,M5 | mv2_480 |  |
