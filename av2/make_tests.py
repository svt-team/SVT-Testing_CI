#!/usr/bin/env python3
"""SVT-AV2 manual stability run: test list generator.

Writes
  cases.jsonl                  one line per case (test x preset x clip), weekend and nightly lists together
  split_<mode>_<N>m/<host>.txt case ids per machine, balanced by estimated cost, for N = 4 and 5 machines
  TESTS_<mode>.md              the test list for the team (generated from the same data)

Every encode is 30 frames (multi-view: 30 time instants; fewer when one encode would take more than 3 h). Clips: the clips of the SVT-AV1 tests (av1_clips.tsv,
.yuv wrapped as y4m, no 4K), plus AV2-only special clips (4:2:2/4:4:4, multi-view, tiny sizes, ...). Checks:
  conform   encode OK, avmdec v1.0.0 output == encoder recon (bit-exact)
  r2r       6 identical encodes (same md5), run 1 also conform
  compare   all variants give the same bitstream (or the same decoded output for container variants); variant 0 conform
  reject    encoder refuses the command line cleanly (exit code 1-127, no signal, no bitstream)
  nocrash   conform, or a clean rejection; never a crash or a hang
  multipass --pass 1 then --pass 2 with a stats file; pass 2 conform
A case can also require a warning (regex) in the encoder output.
"""
import argparse, collections, hashlib, json, os, re, sys

FRAMES = 30
R2R_RUNS = 6
# Two lists from the same definitions, both every test at M0-M5 (MRS/MR left out). They differ in how many clips a
# test takes from the clip pools: CLIP_X times the clips of its list (the weekend takes about twice the nightly).
# CLIP_X is set for ~12 h (nightly) and ~24 h (weekend) per machine with the time model below.
MODES = {"weekend": [0, 1, 2, 3, 4, 5], "nightly": [0, 1, 2, 3, 4, 5]}
CLIP_X = {"weekend": 2.2, "nightly": 1.0}
TARGET_H = {"weekend": 24, "nightly": 12}
P_CHEAP = [5]            # rejections: the preset does not matter
HOSTS5 = ["Ubuntu10", "Ubuntu11", "Ubuntu12", "Ubuntu13", "Ubuntu14"]   # runner labels
HOSTS4 = ["Ubuntu11", "Ubuntu12", "Ubuntu13", "Ubuntu14"]               # Ubuntu10: SVT-AV1 only
# A run of both encoders (0A0 / 1A0): each machine starts SVT-AV2 when its own SVT-AV1 jobs are done, after about
# these hours (0A0 run of 2026-12-18, 1A0 run of 2026-12-19). split_<mode>_4m_after_av1/ gives the machines that
# start late fewer cases, so all of them finish together; split_<mode>_4m/ (SVT-AV2 alone) is even.
AV1_HOURS = {"nightly": {"Ubuntu11": 10.1, "Ubuntu12": 6.3, "Ubuntu13": 0.0, "Ubuntu14": 7.8},
             "weekend": {"Ubuntu11": 23.4, "Ubuntu12": 33.4, "Ubuntu13": 0.0, "Ubuntu14": 25.6}}

# ---------------------------------------------------------------------------
# Clips: made by prep_clips.sh on every machine (30 frames each unless noted), w x h for the cost model
# ---------------------------------------------------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
CLIPS = collections.OrderedDict()    # name: (file, width, height, extra encoder args, description)
POOLS = collections.OrderedDict()    # pool: [clip names]
# 1. The clips of the SVT-AV1 tests (av1_clips.tsv, made by av1_clip_list.py from PyFeaturesControl.py)
with open(os.path.join(HERE, "av1_clips.tsv")) as _f:
    for _l in _f:
        if _l.startswith("#") or not _l.strip():
            continue
        _k, _pool, _src, _w, _h, _bits, _fps, _sets, _n = _l.rstrip("\n").split("\t")
        CLIPS[_k] = (_k + ".y4m", int(_w), int(_h), [], "SVT-AV1 %s: %s" % (_sets, _src))
        POOLS.setdefault(_pool, []).append(_k)
# a fixed shuffle (md5 order: the same on every Python), so one run takes different content, not 5 segments of the
# same source in a row
for _k in POOLS:
    POOLS[_k].sort(key=lambda c: hashlib.md5(c.encode()).hexdigest())
# small low-resolution clips (up to 854x480): the Debug build tests, which are 8x slower
POOLS["SMALL8"] = [c for c in POOLS["LOW8"] if CLIPS[c][1] * CLIPS[c][2] <= 854 * 480]
POOLS["SMALL10"] = [c for c in POOLS["LOW10"] if CLIPS[c][1] * CLIPS[c][2] <= 854 * 480]
# 2. AV2-only special clips, made from SVT-AV1 clips (c480 = Sarnoff, c478_10 = BalloonFestival, c720 = LiveMusic,
#    sc1080 = Slides1) or generated
CLIPS.update([
    ("sc720_10",   ("sc720_10.y4m", 1280, 720, [], "Spreadsheet (SVT-AV1 sc_test_set) scaled to 1280x720 10-bit")),
    ("o177x145",   ("o177x145.y4m", 177, 145, [], "177x145 odd size (crop of c480)")),
    ("o66x34",     ("o66x34.y4m", 66, 34, [], "66x34 odd size")),
    ("t16x16",     ("t16x16.y4m", 16, 16, [], "16x16")),
    ("t8x8",       ("t8x8.y4m", 8, 8, [], "8x8")),
    ("t2x2",       ("t2x2.y4m", 2, 2, [], "2x2")),
    ("t1x1",       ("t1x1.y4m", 1, 1, [], "1x1 (4:2:0 with odd size)")),
    ("black480",   ("black480.y4m", 852, 480, [], "flat black 852x480")),
    ("noise480",   ("noise480.y4m", 852, 480, [], "random noise 852x480")),
    ("scene480",   ("scene480.y4m", 852, 480, [], "15 frames Sarnoff + 15 frames RAND (hard scene cut)")),
    ("c480_422",   ("c480_422.y4m", 852, 480, [], "c480 as 4:2:2 8-bit")),
    ("c480_444",   ("c480_444.y4m", 852, 480, [], "c480 as 4:4:4 8-bit")),
    ("c480_422_10", ("c480_422_10.y4m", 852, 480, [], "c480 as 4:2:2 10-bit")),
    ("c480_444_10", ("c480_444_10.y4m", 852, 480, [], "c480 as 4:4:4 10-bit")),
    ("c720_422",   ("c720_422.y4m", 1280, 720, [], "c720 as 4:2:2 8-bit")),
    ("c720_444_10", ("c720_444_10.y4m", 1280, 720, [], "c720 as 4:4:4 10-bit")),
    ("sc1080_444", ("sc1080_444.y4m", 1920, 1080, [], "Slides1 as 4:4:4 8-bit (screen content)")),
    ("mv2_480",    ("mv2_480.y4m", 832, 480, [], "2 views interleaved (c480 crops, 16 px apart)")),
    ("mv3_480",    ("mv3_480.y4m", 832, 480, [], "3 views interleaved")),
    ("mv4_480",    ("mv4_480.y4m", 832, 480, [], "4 views interleaved")),
    ("mv2_478_10", ("mv2_478_10.y4m", 832, 478, [], "2 views interleaved, 10-bit (c478_10 crops)")),
    ("mv2_720",    ("mv2_720.y4m", 1248, 720, [], "2 views interleaved (c720 crops)")),
    ("c480_yuv",   ("c480.yuv", 852, 480, ["-w", "852", "-h", "480", "--fps-num", "25", "--fps-denom", "1"],
                    "c480 as raw .yuv")),
    ("c478_10_yuv", ("c478_10.yuv", 854, 478, ["-w", "854", "-h", "478", "--fps-num", "24", "--fps-denom", "1",
                                               "--input-depth", "10"], "c478_10 as raw .yuv")),
    ("c480_422_yuv", ("c480_422.yuv", 852, 480, ["-w", "852", "-h", "480", "--fps-num", "25", "--fps-denom", "1",
                                                 "--color-format", "422"], "c480 4:2:2 raw .yuv")),
    ("c480_tail15", ("c480_tail15.y4m", 852, 480, [], "frames 15-29 of c480 (reference for --skip 15)")),
])
MV_VIEW_FILES = {2: ["mv_v0.y4m", "mv_v1.y4m"]}   # the 2 views as separate files (per-view -i test)

# The SVT-AV1 clips rotate from test to test: "@<pool>" in a clip list = the next clip of that pool.
# The run number shifts the rotation (make_tests.py --seed), so the next run takes the next clips.
POOL_OF = {"@8": "LOW8", "@10": "LOW10", "@s8": "SMALL8", "@s10": "SMALL10", "@HD8": "HD8", "@HD10": "HD10",
           "@SC": "SC", "@SC10": "SC10", "@PORT": "PORT", "@PORTHD": "PORTHD", "@STILL": "STILL"}
PAIR = ["@8", "@10"]                 # default: one 8-bit + one 10-bit clip up to 1280x720
ONE8 = ["@8"]
PAIR_HD = ["@HD8", "@HD10"]          # one 8-bit + one 10-bit clip above 1280x720
# wall time of a 30-frame 852x480 encode relative to M5, measured on Ubuntu12 with 30 jobs (M5 ~60 s, M0 ~30 min)
# Time model, calibrated on the 1A0 weekend run of 2026-12-19 (632 h of SVT-AV2 encodes, 4 machines):
# cost = preset cost x clip size x frames x check x DEBUG_X (Debug build) x the test's factor in time_calib.json
PRESET_COST = {-2: 100.0, -1: 50.0, 0: 25.5, 1: 10.9, 2: 5.1, 3: 2.7, 4: 1.8, 5: 1.0}
SEC_PER_COST = 42.9                  # one cost unit = one M5 852x480 30-frame encode = ~43 s of one job slot
DEBUG_X = 6.0
SLOTS, USE = 30, 0.8                 # 30 encodes at a time per machine, busy ~80% of the time
MAX_TASK_S = 3 * 3600                # a longer single encode gets fewer frames (at least MIN_FRAMES)
MIN_FRAMES = 8
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "time_calib.json")) as _f:
    CALIB = {k: v for k, v in json.load(_f).items() if not k.startswith("_")}
ROT = collections.Counter()          # pool -> clips taken so far in this list
GROW = [0.0, 1.0]                    # [carry, CLIP_X of the list being made]
OFFSET = collections.Counter()       # pool -> where the rotation starts (seed x clips taken per list)

CASES = []
TESTS = collections.OrderedDict()   # test id -> dict(group, check, desc, cmd, clips, presets, n_cases)


def clip_cost(c):
    _, w, h, _, _ = CLIPS[c]
    views = int(re.match(r"mv(\d)", c).group(1)) if c.startswith("mv") else 1
    return max(w * h, 64 * 64) / (852 * 480) * views


def resolve(c):
    if not c.startswith("@"):
        return c
    k = POOL_OF[c]
    v = POOLS[k][(ROT[k] + OFFSET[k]) % len(POOLS[k])]
    ROT[k] += 1
    return v


def case_timeout(p, debug):
    """2 h; 4 h at M0 and below; Debug build: 8 h at M1 and below, 6 h otherwise."""
    if debug:
        return 28800 if (p is not None and p <= 1) else 21600
    return 14400 if (p is not None and p <= 0) else 7200


def add(test, group, check, args, clips, presets, desc, variants=None, warn=None, frames=FRAMES, debug=False,
        runs=None, timeout=None):
    """args: list of encoder args (no -i/-b/-n/--preset). variants: list of arg lists for compare tests."""
    if test in TESTS:
        raise SystemExit("duplicate test " + test)
    spec = list(clips)
    if not debug and check != "reject" and any(c.startswith("@") for c in spec):
        # a bigger clip set: CLIP_X times the clips (the extra ones are the next clips of the same pools)
        want = GROW[0] + len(spec) * GROW[1]
        n_clips = max(len(spec), int(want))
        GROW[0] = want - n_clips
        spec = [spec[i % len(spec)] for i in range(n_clips)]
    clips = []
    for c in spec:
        r = resolve(c)
        if r not in clips:            # a small pool can come round to the same clip
            clips.append(r)
    n = 0
    fx = CALIB.get(test, 1.0)
    for p in presets:
        for c in clips:
            cid = "%s__p%s__%s" % (test, ("m%d" % -p) if p is not None and p < 0 else p, c)
            if debug:
                cid = "DBG_" + cid
            mult = {"r2r": runs or R2R_RUNS, "compare": len(variants or [1]) + 0.5, "multipass": 2.2}.get(check, 1.3)
            pc = PRESET_COST.get(p, 1.0) if p is not None else 1.0
            one = pc * clip_cost(c) * (frames / 30.0) * (DEBUG_X if debug else 1.0) * fx   # one encode
            fr = frames
            if one * SEC_PER_COST > MAX_TASK_S:
                fr = max(MIN_FRAMES, int(frames * MAX_TASK_S / (one * SEC_PER_COST)))
                one *= fr / float(frames)
            cost = one * mult
            if check == "reject":
                cost = 0.02
            CASES.append(dict(id=cid, test=test, group=group, check=check, preset=p, clip=c, args=args,
                              variants=variants, warn=warn, frames=fr, debug=debug,
                              runs=runs or (R2R_RUNS if check == "r2r" else 1), cost=round(cost, 3),
                              timeout=timeout or case_timeout(p, debug)))
            n += 1
    cmd = " ".join(args) if not variants else " | ".join((" ".join(v) or "(none)") for v in variants)
    TESTS[test] = dict(group=group, check=check, desc=desc, cmd=cmd, clips=clips, spec=spec, presets=presets, n=n,
                       warn=warn, debug=debug, frames=frames)


def sweep(flag, values, base=(), clips=PAIR, presets=None, group="Features", desc=None, check="conform", warn=None,
          frames=FRAMES, name=None):
    for v in values:
        t = name or flag.lstrip("-")
        t = "%s_%s" % (t, re.sub(r"[^A-Za-z0-9.+-]", "_", str(v)))
        if base:
            t += "@" + re.sub(r"[^A-Za-z0-9.+-]", "_", "_".join(a.lstrip("-") for a in base))
        add(t, group, check, list(base) + [flag, str(v)], clips, presets or P_FEAT, desc or flag, warn=warn, frames=frames)


def bad(test, args, desc, clip="c480"):
    add("FAIL_" + test, "Rejections", "reject", args, [clip], P_CHEAP, desc)


def define(mode, seed=0):
    """Fills CASES/TESTS for one mode. seed shifts the clip rotation: list `seed` starts where list `seed - 1` ended."""
    global P_ALL, P_FEAT, P_ONE, EXPERIMENTAL, NOT_SIGNALED, VBR, CRF, CBR_LD, MV, LP1
    OFFSET.clear()
    if seed:
        define(mode, 0)                       # how many clips of each pool one list takes
        for k, n in ROT.items():
            OFFSET[k] = seed * n
    del CASES[:]
    TESTS.clear()
    ROT.clear()
    GROW[:] = [0.0, CLIP_X[mode]]
    P_ALL = P_FEAT = P_ONE = MODES[mode]
    EXPERIMENTAL = "experimental"
    NOT_SIGNALED = "not signaled"
    VBR = ["--rc", "1", "--tbr", "1000"]
    CRF = ["--rc", "0"]
    CBR_LD = ["--pred-struct", "1", "--rc", "2", "--tbr", "1000"]
    MV = ["--multiview-interleaved-input", "1", "--multiview-recon-interleaved", "1"]
    LP1 = ["--lp", "1"]

    # ---------------------------------------------------------------------------
    # 1. Run-to-run determinism (6 identical encodes)
    # ---------------------------------------------------------------------------
    G = "R2R"
    add("r2r_ra_crf_default_lp", G, "r2r", [], PAIR, P_ALL, "random access CRF, default --lp, every preset")
    add("r2r_ra_crf_lp1", G, "r2r", LP1, PAIR, P_ALL, "random access CRF, --lp 1")
    add("r2r_ra_crf_lp6", G, "r2r", ["--lp", "6"], PAIR, P_FEAT, "random access CRF, --lp 6")
    add("r2r_ra_cqp", G, "r2r", ["--aq-mode", "0", "-q", "120"], PAIR, P_FEAT, "random access CQP (aq-mode 0)")
    add("r2r_vbr_1pass", G, "r2r", VBR, PAIR, P_FEAT, "VBR 1-pass")
    add("r2r_vbr_2pass", G, "r2r", ["--passes", "2"] + VBR, PAIR, P_FEAT, "VBR 2-pass (--passes 2)")
    add("r2r_capped_crf", G, "r2r", ["--mbr", "1500"], PAIR, P_ONE, "capped CRF (--mbr)")
    add("r2r_ld_cbr", G, "r2r", CBR_LD, PAIR, P_FEAT, "low delay CBR (experimental)", warn=EXPERIMENTAL)
    add("r2r_ld_crf", G, "r2r", ["--pred-struct", "1"], PAIR, P_FEAT, "low delay CRF (experimental)", warn=EXPERIMENTAL)
    add("r2r_ai", G, "r2r", ["--pred-struct", "0"], PAIR, P_FEAT, "all intra (experimental)", warn=EXPERIMENTAL)
    add("r2r_fd1", G, "r2r", ["--fast-decode", "1"], PAIR, P_FEAT, "fast decode 1")
    add("r2r_fd2", G, "r2r", ["--fast-decode", "2"], PAIR, P_FEAT, "fast decode 2")
    add("r2r_tune_vmaf", G, "r2r", ["--tune", "5"], PAIR, P_FEAT, "tune VMAF")
    add("r2r_422", G, "r2r", [], ["c480_422", "c480_422_10"], P_FEAT, "4:2:2 8/10-bit")
    add("r2r_444", G, "r2r", [], ["c480_444", "c480_444_10"], P_FEAT, "4:4:4 8/10-bit")
    add("r2r_multiview2", G, "r2r", ["--num-views", "2"] + MV, ["mv2_480", "mv2_478_10"], P_FEAT, "multi-view, 2 views")
    add("r2r_multiview4", G, "r2r", ["--num-views", "4"] + MV, ["mv4_480"], P_ONE, "multi-view, 4 views")
    add("r2r_screen_content", G, "r2r", [], ["@SC", "@SC10"], P_FEAT, "screen content (default --scm 2)")
    add("r2r_hd", G, "r2r", [], PAIR_HD, P_ALL, "1080p 8/10-bit, default --lp")
    add("r2r_tiles", G, "r2r", ["--tile-columns", "2", "--tile-rows", "1"], PAIR_HD, P_ONE, "1080p with 4x2 tiles")

    # ---------------------------------------------------------------------------
    # 2. Presets and formats (conform: avmdec output == encoder recon)
    # ---------------------------------------------------------------------------
    G = "Presets_Formats"
    add("preset_sweep", G, "conform", LP1, PAIR + ["@PORT"], P_ALL, "every preset, 8/10-bit, portrait, --lp 1")
    add("preset_sweep_sc", G, "conform", [], ["@SC"], P_ALL, "every preset, screen content")
    add("preset_sweep_hd", G, "conform", [], PAIR_HD, P_ALL, "every preset at 1080p")
    for p in (6, 8, 11, 13):
        add("preset_%d_clamped" % p, G, "compare", [], ONE8, [None], "--preset %d must give the same bitstream as --preset 5" % p,
            variants=[["--preset", "5"], ["--preset", str(p)]])
    add("chroma_422_444_all_presets", G, "conform", LP1, ["c480_422", "c480_444", "c480_422_10", "c480_444_10"], P_ALL,
        "4:2:0/4:2:2/4:4:4 8/10-bit at every preset")
    add("chroma_hd", G, "conform", LP1, ["c720_422", "c720_444_10", "sc1080_444"], P_FEAT, "4:2:2/4:4:4 at 720p/1080p, SC 4:4:4")
    sweep("--profile", [3, 31], clips=["c480_422", "c480_422_10"], presets=P_ONE, group=G, desc="4:2:2 profiles", name="profile422")
    sweep("--profile", [4, 31], clips=["c480_444", "c480_444_10"], presets=P_ONE, group=G, desc="4:4:4 profiles", name="profile444")
    sweep("--profile", [0, 1, 2, 31], clips=PAIR, presets=P_ONE, group=G, desc="4:2:0 profiles", name="profile420")
    add("profile_auto_422", G, "conform", ["--profile", "0"], ["c480_422"], P_ONE, "4:2:2 with --profile 0 is raised to profile 3",
        warn="Automatically updating to profile 3")
    add("profile_auto_444", G, "conform", ["--profile", "3"], ["c480_444"], P_ONE, "4:4:4 with --profile 3 is raised to profile 4",
        warn="Automatically updating to profile 4")
    add("raw_yuv_input", G, "conform", [], ["c480_yuv", "c478_10_yuv", "c480_422_yuv"], P_ONE, "raw .yuv input with -w/-h/--fps/--input-depth/--color-format")
    add("y4m_vs_yuv", G, "compare", [], ["c480"], P_ONE, "y4m and raw yuv input give the same bitstream",
        variants=[[], ["@YUV"]])
    add("stdin_vs_file", G, "compare", [], ONE8, P_ONE, "input from a pipe (-i stdin) gives the same bitstream",
        variants=[[], ["@STDIN"]])
    add("obu_vs_ivf", G, "compare", [], ONE8, P_ONE, "--obu and --ivf output decode to the same pictures",
        variants=[["--ivf"], ["--obu"]])
    add("portrait", G, "conform", LP1, ["@PORT", "@PORTHD"], P_FEAT, "portrait, up to 720x1280 and 1080x1920")

    # ---------------------------------------------------------------------------
    # 3. Rate control
    # ---------------------------------------------------------------------------
    G = "RateControl"
    sweep("-q", [0, 1, 40, 120, 200, 255], clips=PAIR, group=G, desc="q-index sweep", name="qindex")
    sweep("-q", [-48, -20], clips=["@10", "@10"], group=G, desc="10-bit negative q-index", name="qindex10")
    sweep("--crf", [60, 180], clips=PAIR, presets=P_ONE, group=G)
    sweep("--cqp", [60, 180], ["--aq-mode", "0"], clips=PAIR, presets=P_ONE, group=G)
    sweep("--tbr", [100, 1000, 10000], ["--rc", "1"], clips=PAIR, group=G, desc="VBR target bitrate")
    sweep("--tbr", [100, 1000, 5000], ["--pred-struct", "1", "--rc", "2"], clips=PAIR, group=G, desc="CBR (low delay) target bitrate",
          warn=EXPERIMENTAL)
    add("vbr_multipass", G, "multipass", VBR, PAIR, P_FEAT, "VBR --pass 1 then --pass 2 with --stats")
    add("vbr_passes2", G, "conform", ["--passes", "2"] + VBR, PAIR, P_FEAT, "VBR --passes 2")
    sweep("--mbr", [300, 1500, 100000], CRF, clips=PAIR, group=G, desc="capped CRF")
    sweep("--mbr-overshoot-pct", [0, 50, 100], CRF + ["--mbr", "800"], clips=PAIR, presets=P_ONE, group=G)
    for flag, vals in (("--min-qp", [1, 100]), ("--max-qp", [100, 255]), ("--undershoot-pct", [0, 50, 100]),
                       ("--overshoot-pct", [0, 50, 100]), ("--minsection-pct", [0, 100]), ("--maxsection-pct", [0, 500, 10000]),
                       ("--max-intra-bitrate-pct", [0, 100, 300]), ("--max-inter-bitrate-pct", [0, 300]),
                       ("--recode-loop", [0, 1, 2, 4]), ("--gop-constraint-rc", [1])):
        sweep(flag, vals, VBR, clips=PAIR, presets=P_ONE, group=G)
    for flag in ("--buf-sz", "--buf-initial-sz", "--buf-optimal-sz"):
        sweep(flag, [20, 1000, 10000], CBR_LD, clips=PAIR, presets=P_ONE, group=G, warn=EXPERIMENTAL)
    sweep("--max-inter-bitrate-pct", [100], CBR_LD, clips=PAIR, presets=P_ONE, group=G, warn=EXPERIMENTAL)
    sweep("--use-fixed-qindex-offsets", [1, 2], clips=PAIR, group=G)
    sweep("--key-frame-qindex-offset", [-64, 0, 63], ["--use-fixed-qindex-offsets", "1"], clips=PAIR, presets=P_ONE, group=G)
    sweep("--qindex-offsets", ["0,4,8,12,16", "-64,-32,0,32,63"], ["--hierarchical-levels", "4", "--use-fixed-qindex-offsets", "1"],
          clips=PAIR, presets=P_ONE, group=G)
    sweep("--lambda-scale-factors", ["128,128,128,128,128,128,128", "64,128,256,128,128,128,512"], clips=PAIR, presets=P_ONE, group=G)
    add("qpfile", G, "conform", ["--use-q-file", "1", "--qpfile", "@QPFILE"], PAIR, P_ONE, "per-picture q-index file")
    sweep("--aq-mode", [0, 2], CRF, clips=PAIR, group=G)
    sweep("--startup-qp-offset", [-63, 0, 63], clips=PAIR, presets=P_ONE, group=G)

    # ---------------------------------------------------------------------------
    # 4. GOP and prediction structure
    # ---------------------------------------------------------------------------
    G = "GOP"
    sweep("--pred-struct", [0, 1], clips=PAIR, group=G, warn=EXPERIMENTAL)
    sweep("--pred-struct", [2], clips=PAIR, presets=P_ONE, group=G)
    sweep("--keyint", [-2, -1, 0, 8, 16, "1s"], clips=PAIR, group=G)
    sweep("--keyint", [1], clips=PAIR, presets=P_ONE, group=G, warn=EXPERIMENTAL)
    sweep("--irefresh-type", [1, 2], ["--keyint", "16"], clips=PAIR, group=G)
    sweep("--hierarchical-levels", [0, 1, 2, 3, 4, 5], clips=PAIR, group=G)
    sweep("--enable-dg", [0, 1], clips=PAIR, presets=P_ONE, group=G)
    sweep("--startup-mg-size", [0, 2, 3, 4], clips=PAIR, presets=P_ONE, group=G)
    sweep("--lookahead", [-1, 0, 16, 120], clips=PAIR, presets=P_ONE, group=G)
    sweep("--force-key-frames", ["5f", "5f,12f", "0.5s"], clips=PAIR, presets=P_ONE, group=G)
    add("ld_hl0", G, "conform", ["--pred-struct", "1", "--hierarchical-levels", "0"], PAIR, P_FEAT, "low delay flat", warn=EXPERIMENTAL)
    add("scene_cut", G, "conform", LP1, ["scene480"], P_FEAT, "hard scene cut in the middle of a mini-GOP")

    # ---------------------------------------------------------------------------
    # 5. Coding tools and filters
    # ---------------------------------------------------------------------------
    G = "Tools"
    sweep("--tile-columns", [0, 1, 2, 3], clips=PAIR_HD, presets=P_ONE, group=G)
    sweep("--tile-rows", [0, 1, 2], clips=PAIR_HD, presets=P_ONE, group=G)
    sweep("--tile-columns", [1, 2], clips=PAIR, presets=P_ALL, group=G, name="tile-columns_slow")
    for flag, vals in (("--enable-dlf", [0, 1, 2]), ("--enable-cdef", [0, 1]), ("--enable-restoration", [0, 1]),
                       ("--enable-gdf", [0, 1]), ("--enable-mfmv", [0, 1]), ("--enable-tf", [0, 1, 2]),
                       ("--enable-kf-tf", [0, 1]), ("--tf-strength", [0, 2, 4]), ("--fast-decode", [0, 1, 2])):
        sweep(flag, vals, clips=PAIR, group=G)
    sweep("--scm", [0, 1, 2], clips=["@SC", "@SC10", "@8"], group=G)
    sweep("--tune", [0, 1, 2, 4, 5], clips=PAIR, group=G)
    sweep("--tune", [3], ["--pred-struct", "0"], clips=PAIR, group=G, warn=EXPERIMENTAL)
    sweep("--tune", [3], ["--pred-struct", "1"], clips=PAIR, presets=P_ONE, group=G, warn=EXPERIMENTAL)
    sweep("--fast-decode", [1, 2], ["--tune", "0"], clips=PAIR, presets=P_ONE, group=G, desc="fast decode with tune VQ (warning path)")
    sweep("--enable-variance-boost", [0, 1], clips=PAIR, presets=P_ONE, group=G)
    sweep("--variance-boost-strength", [1, 4], ["--enable-variance-boost", "1"], clips=PAIR, presets=P_ONE, group=G)
    sweep("--variance-octile", [1, 8], ["--enable-variance-boost", "1"], clips=PAIR, presets=P_ONE, group=G)
    sweep("--variance-boost-curve", [0, 1, 2], ["--enable-variance-boost", "1"], clips=PAIR, presets=P_ONE, group=G)
    sweep("--qp-scale-compress-strength", [0, 3], clips=PAIR, presets=P_ONE, group=G)
    sweep("--luminance-qp-bias", [0, 50, 100], clips=PAIR, presets=P_ONE, group=G)
    sweep("--sharpness", [-7, 0, 7], clips=PAIR, presets=P_ONE, group=G)
    sweep("--ac-bias", [0, 1.5, 8], clips=PAIR, presets=P_ONE, group=G)
    sweep("--enable-stat-report", [1], clips=PAIR, presets=P_ONE, group=G)
    sweep("--film-grain-denoise", [0, 1], clips=ONE8, presets=P_ONE, group=G)
    sweep("--adaptive-film-grain", [0, 1], clips=ONE8, presets=P_ONE, group=G)

    # ---------------------------------------------------------------------------
    # 6. Combinations (tune x prediction structure x rate control, 4:2:2/4:4:4 x tools)
    # ---------------------------------------------------------------------------
    G = "Combinations"
    for t in (0, 1):
        add("combo_tune%d_vbr" % t, G, "conform", ["--tune", str(t)] + VBR, PAIR, P_ONE, "tune %d + VBR" % t)
    add("combo_tune1_cbr_ld", G, "conform", ["--tune", "1"] + CBR_LD, PAIR, P_ONE, "tune 1 + CBR low delay", warn=EXPERIMENTAL)
    add("combo_tune0_ld", G, "conform", ["--tune", "0", "--pred-struct", "1"], PAIR, P_ONE, "tune 0 in low delay (forced to 1)",
        warn="forced to 1")
    for t in (2, 4):
        add("combo_tune%d_ai" % t, G, "conform", ["--tune", str(t), "--pred-struct", "0"], PAIR, P_ONE, "tune %d + all intra" % t,
            warn=EXPERIMENTAL)
    add("combo_vmaf_fd2_tiles", G, "conform", ["--tune", "5", "--fast-decode", "2", "--tile-columns", "1"], PAIR_HD, P_ONE,
        "tune VMAF + fast decode 2 + tiles")
    add("combo_fd2_vbr_2pass", G, "conform", ["--fast-decode", "2", "--passes", "2"] + VBR, PAIR, P_ONE, "fast decode 2 + VBR 2-pass")
    add("combo_hl5_keyint8", G, "conform", ["--hierarchical-levels", "5", "--keyint", "8"], PAIR, P_ONE, "6 temporal layers + short keyint")
    add("combo_open_gop_vbr", G, "conform", ["--irefresh-type", "1", "--keyint", "16"] + VBR, PAIR, P_ONE, "open GOP + VBR")
    add("combo_all_off", G, "conform", ["--enable-dlf", "0", "--enable-cdef", "0", "--enable-restoration", "0", "--enable-gdf", "0",
                                        "--enable-tf", "0", "--enable-mfmv", "0"], PAIR, P_FEAT, "all loop filters and TF off")
    for c in ("c480_422_10", "c480_444"):
        for name, args in (("tune5", ["--tune", "5"]), ("fd2", ["--fast-decode", "2"]), ("vbr", VBR),
                           ("ld_cbr", CBR_LD), ("ai", ["--pred-struct", "0"]), ("tiles", ["--tile-columns", "1"]),
                           ("hl5", ["--hierarchical-levels", "5"]), ("scm1", ["--scm", "1"])):
            add("chroma_%s_%s" % (c.split("_", 1)[1], name), G, "conform", args, [c], P_ONE, "%s on %s" % (name, c),
                warn=EXPERIMENTAL if name in ("ld_cbr", "ai") else None)

    # ---------------------------------------------------------------------------
    # 7. Multi-view
    # ---------------------------------------------------------------------------
    G = "MultiView"
    for n, clip in ((2, "mv2_480"), (3, "mv3_480"), (4, "mv4_480")):
        add("multiview_%d" % n, G, "conform", ["--num-views", str(n)] + MV, [clip], P_FEAT, "%d views, interleaved input" % n)
    add("multiview_2_10bit", G, "conform", ["--num-views", "2"] + MV, ["mv2_478_10"], P_FEAT, "2 views 10-bit")
    add("multiview_2_720", G, "conform", ["--num-views", "2"] + MV, ["mv2_720"], P_ONE, "2 views 720p")
    add("multiview_2_cqp", G, "conform", ["--num-views", "2", "--aq-mode", "0", "-q", "120"] + MV, ["mv2_480"], P_ONE, "2 views CQP")
    add("multiview_2_files", G, "conform", ["--num-views", "2", "--multiview-recon-interleaved", "1", "@MVFILES"], ["mv2_480"], P_ONE,
        "2 views from two input files (-i per view)")
    sweep("--multiview-view-types", ["left,right", "0,1", "explicit"], ["--num-views", "2"] + MV, clips=["mv2_480"], presets=P_ONE, group=G)
    sweep("--multiview-view-ids", ["5,7", "0,255"], ["--num-views", "2"] + MV, clips=["mv2_480"], presets=P_ONE, group=G)
    sweep("--multiview-dep-qindex-offset", [-64, 0, 64], ["--num-views", "2"] + MV, clips=["mv2_480"], presets=P_ONE, group=G)
    sweep("--hierarchical-levels", [0, 2], ["--num-views", "4"] + MV, clips=["mv4_480"], presets=P_ONE, group=G, name="mv4_hl")
    sweep("--fast-decode", [1, 2], ["--num-views", "2"] + MV, clips=["mv2_480"], presets=P_ONE, group=G, name="mv2_fd")
    sweep("--tune", [0, 5], ["--num-views", "2"] + MV, clips=["mv2_480"], presets=P_ONE, group=G, name="mv2_tune")

    # ---------------------------------------------------------------------------
    # 8. Robustness: sizes, content, input handling
    # ---------------------------------------------------------------------------
    G = "Robustness"
    add("small_sizes", G, "conform", LP1, POOLS["TINY"] + ["o177x145", "o66x34", "t16x16"], P_FEAT, "small and odd sizes")
    add("tiny_sizes", G, "nocrash", LP1, ["t8x8", "t2x2", "t1x1"], P_FEAT, "8x8, 2x2, 1x1: encode or reject cleanly, never crash")
    add("content_black_noise", G, "conform", LP1, ["black480", "noise480", "corrupt480"], P_FEAT, "flat, noise and corrupted content")
    add("still_image_avif", G, "conform", ["--avif", "1"], ["@STILL", "@STILL"], P_FEAT, "--avif 1 still picture", frames=1)
    add("single_frame", G, "conform", [], PAIR, P_FEAT, "-n 1", frames=1)
    add("loop_input", G, "conform", LP1, ONE8, P_ONE, "-n 75 on a 30-frame clip (encoder loops the input)", frames=75)
    add("skip_15", G, "compare", [], ["c480"], P_ONE, "--skip 15 -n 15 == encode of frames 15-29",
        variants=[["--skip", "15"], ["@TAIL15"]], frames=15)
    add("buffered_input", G, "compare", [], ["c480_yuv"], P_ONE, "--nb 30 gives the same bitstream (raw yuv: y4m is refused)",
        variants=[[], ["--nb", "30"]])
    add("injector", G, "compare", [], ONE8, P_ONE, "--inj 1 --inj-frm-rt 240 gives the same bitstream",
        variants=[[], ["--inj", "1", "--inj-frm-rt", "240"]])
    add("lp_compare", G, "compare", [], PAIR, P_FEAT, "--lp 0/1/2/4/6 give the same bitstream (to confirm by design)",
        variants=[["--lp", "1"], ["--lp", "0"], ["--lp", "2"], ["--lp", "4"], ["--lp", "6"]])
    add("asm_compare", G, "compare", LP1, PAIR + ["c480_444_10"], P_FEAT,
        "--asm c/sse2/ssse3/sse4_1/avx2/avx512 give the same bitstream",
        variants=[["--asm", "avx2"], ["--asm", "c"], ["--asm", "sse2"], ["--asm", "ssse3"], ["--asm", "sse4_1"], ["--asm", "avx512"]])
    add("config_file", G, "compare", [], ONE8, P_ONE, "-c config file == the same options on the command line",
        variants=[["--keyint", "16", "--hierarchical-levels", "3", "--tune", "0", "--fast-decode", "1", "--enable-tf", "0"], ["@CFG"]])
    add("svtav2_params", G, "compare", [], ONE8, P_ONE, "--svtav2-params == the same options on the command line",
        variants=[["--keyint", "16", "--hierarchical-levels", "3", "--tune", "0", "--fast-decode", "1", "--enable-tf", "0"],
                  ["--svtav2-params", "keyint=16:hierarchical-levels=3:tune=0:fast-decode=1:enable-tf=0"]])
    sweep("--color-primaries", [9], ["--transfer-characteristics", "16", "--matrix-coefficients", "9", "--color-range", "1"],
          clips=["c478_10"], presets=P_ONE, group=G, warn=NOT_SIGNALED, name="color_description")
    add("check_config", G, "conform", [], ONE8, P_ONE, "--check-config accepts a valid command line", frames=FRAMES)

    # ---------------------------------------------------------------------------
    # 9. Rejections: must exit with an error, no crash, no bitstream
    # ---------------------------------------------------------------------------
    for t, a, d in (
            ("rtc", ["--rtc", "1"], "real-time mode not supported"),
            ("aq_mode1", ["--aq-mode", "1"], "segmentation AQ not supported"),
            ("lossless", ["--lossless", "1"], "lossless not supported"),
            ("film_grain", ["--film-grain", "10"], "film grain not supported"),
            ("overlays", ["--enable-overlays", "1"], "overlays not supported"),
            ("recode_loop3", VBR + ["--recode-loop", "3"], "recode all frames not supported"),
            ("resize_mode1", ["--resize-mode", "1"], "resize not supported"),
            ("resize_mode4", ["--resize-mode", "4", "--frame-resz-events", "5", "--frame-resz-kf-denoms", "8", "--frame-resz-denoms", "16"],
             "resize events not supported"),
            ("sframe", ["--sframe-dist", "8"], "switch frames not supported"),
            ("forced_max_size", ["--forced-max-frame-width", "1024", "--forced-max-frame-height", "1024"], "forced max size != source"),
            ("mastering_display", ["--mastering-display", "G(0.2650,0.6900)B(0.1500,0.0600)R(0.6800,0.3200)WP(0.3127,0.3290)L(1000.0,1)"],
             "HDR metadata not supported"),
            ("content_light", ["--content-light", "1000,400"], "HDR metadata not supported"),
            ("dc_ac_offset", ["--luma-y-dc-qindex-offset", "4"], "DC/AC offsets not supported"),
            ("enable_qm", ["--enable-qm", "1"], "quantization matrices not supported"),
            ("max_tx_size32", ["--max-tx-size", "32"], "max-tx-size not supported"),
            ("scd", ["--scd", "1"], "scene change detection not supported"),
            ("fast_decode3", ["--fast-decode", "3"], "fast decode 3 does not exist"),
            ("preset_m3", ["--preset", "-3"], "preset below MRS"),
            ("tune6", ["--tune", "6"], "invalid tune"),
            ("tune5_ld", ["--tune", "5", "--pred-struct", "1"], "tune VMAF is RA only"),
            ("tune5_ai", ["--tune", "5", "--pred-struct", "0"], "tune VMAF is RA only"),
            ("tune3_ra", ["--tune", "3"], "tune IQ is AI/LD only"),
            ("tune5_vbr", ["--tune", "5"] + VBR, "tune VMAF is CRF only"),
            ("tune2_ld", ["--tune", "2", "--pred-struct", "1"], "tune SSIM not in low delay"),
            ("vbr_ld", ["--pred-struct", "1", "--rc", "1", "--tbr", "1000"], "VBR not in low delay"),
            ("cbr_ra", ["--rc", "2", "--tbr", "1000"], "CBR not in random access"),
            ("passes2_crf", ["--passes", "2", "--rc", "0"], "2-pass CRF"),
            ("passes2_ld", ["--passes", "2", "--pred-struct", "1", "--rc", "2", "--tbr", "1000"], "2-pass low delay"),
            ("passes2_open_gop", ["--passes", "2", "--irefresh-type", "1"] + VBR, "2-pass needs closed GOP"),
            ("aq0_vbr", ["--aq-mode", "0"] + VBR, "aq-mode 0 with RC"),
            ("mbr_vbr", ["--mbr", "500"] + VBR, "--mbr only with CRF"),
            ("tbr_crf", ["--rc", "0", "--tbr", "1000"], "--tbr only with VBR/CBR"),
            ("keyint_m1_vbr", ["--keyint", "-1"] + VBR, "infinite GOP with VBR"),
            ("force_kf_vbr", ["--force-key-frames", "5f"] + VBR, "force key frames with VBR"),
            ("min_gt_max_qp", VBR + ["--min-qp", "120", "--max-qp", "100"], "min-qp > max-qp"),
            ("qindex_256", ["-q", "256"], "q-index above 255"),
            ("qindex_m1_8bit", ["-q", "-1"], "negative q-index in 8-bit"),
            ("tbr_0", ["--rc", "1", "--tbr", "0"], "tbr 0"),
            ("lp7", ["--lp", "7"], "lp above 6"),
            ("hl6", ["--hierarchical-levels", "6"], "hierarchical levels above 5"),
            ("tiles_cols5", ["--tile-columns", "5"], "too many tile columns"),
            ("startup_mg1", ["--startup-mg-size", "1"], "startup mini-GOP size 1"),
            ("startup_qp_vbr", ["--startup-qp-offset", "10"] + VBR, "startup q-index offset with VBR"),
            ("gop_constraint_crf", ["--gop-constraint-rc", "1", "--rc", "0"], "GOP constraint RC with CRF"),
            ("pred_struct3", ["--pred-struct", "3"], "invalid prediction structure"),
            ("profile5", ["--profile", "5"], "invalid profile"),
            ("level44", ["--level", "4.4"], "undefined level"),
            ("buf_sz_19", CBR_LD + ["--buf-sz", "19"], "buffer size below 20"),
            ("lookahead121", ["--lookahead", "121"], "look-ahead above 120"),
            ("matrix_identity_420", ["--matrix-coefficients", "0"], "identity matrix with 4:2:0"),
            ("asm_foo", ["--asm", "foo"], "invalid asm"),
            ("num_views5", ["--num-views", "5"] + MV, "5 views in random access"),
            ("num_views2_vbr", ["--num-views", "2"] + MV + VBR, "multi-view with VBR"),
            ("num_views2_ld", ["--num-views", "2", "--pred-struct", "1"] + MV, "multi-view with low delay"),
            ("num_views2_mbr", ["--num-views", "2", "--mbr", "1000"] + MV, "multi-view with capped CRF"),
            ("num_views3_hl4", ["--num-views", "3", "--hierarchical-levels", "4"] + MV, "hierarchical levels above the cap for 3 views"),
            ("unknown_option", ["--this-option-does-not-exist", "1"], "unknown option"),
            ("missing_value", ["--preset"], "option without a value"),
            ("bad_number", ["--keyint", "abc"], "non-numeric value"),
            ):
        bad(t, a, d)
    bad("input_depth12", ["--input-depth", "12"], "12-bit raw input", clip="c480_yuv")
    bad("num_views2_422", ["--num-views", "2"] + MV, "multi-view is 4:2:0 only", clip="c480_422")
    bad("missing_input", ["@NOINPUT"], "input file does not exist")
    bad("nb_y4m", ["--nb", "30"], "buffered input is not available with y4m")

    # ---------------------------------------------------------------------------
    # 10. Debug build (asserts): the main checks again with Bin/Debug/svtav2, preset 5, one clip
    # ---------------------------------------------------------------------------
    G = "Debug"
    S8 = ["@s8"]
    for t, a, clips in (("r2r_ra_crf", [], S8), ("vbr", VBR, S8), ("ld_cbr", CBR_LD, S8),
                        ("ai", ["--pred-struct", "0"], S8), ("fd2", ["--fast-decode", "2"], S8),
                        ("tune5", ["--tune", "5"], S8), ("10bit", [], ["@s10"]), ("422_10", [], ["c480_422_10"]),
                        ("444", [], ["c480_444"]), ("sc", [], ["sc720_10"]), ("small", [], ["o177x145", "t16x16"]),
                        ("tiles", ["--tile-columns", "2", "--tile-rows", "1"], ["@HD8"])):
        add("debug_" + t, G, "r2r" if t == "r2r_ra_crf" else "conform", a, clips,
            [p for p in P_ALL if p >= 3] if t == "tiles" else P_ALL,
            "debug build: " + t, debug=True, runs=3 if t == "r2r_ra_crf" else None,
            warn=EXPERIMENTAL if t in ("ld_cbr", "ai") else None)
    add("debug_multiview2", G, "conform", ["--num-views", "2"] + MV, ["mv2_480"], P_ONE, "debug build: multi-view", debug=True)


# ---------------------------------------------------------------------------
def split(hosts, start=None):
    """Longest-processing-time-first: sort by cost, give each case to the least-loaded host.
    start: hours each host is busy before its first case (SVT-AV1 in a run of both encoders)."""
    load = {h: (start or {}).get(h, 0.0) * 3600 * SLOTS * USE / SEC_PER_COST for h in hosts}
    out = {h: [] for h in hosts}
    for c in sorted(CASES, key=lambda c: -c["cost"]):
        h = min(hosts, key=lambda x: load[x])
        out[h].append(c["id"])
        load[h] += c["cost"]
    return out, load


def task_sec(c):
    """Estimated wall seconds of one task (one encode) of a case, in one job slot."""
    pc = PRESET_COST.get(c["preset"], 1.0) if c["preset"] is not None else 1.0
    return (pc * clip_cost(c["clip"]) * (c["frames"] / 30.0) * (DEBUG_X if c["debug"] else 1.0)
            * CALIB.get(c["test"], 1.0) * SEC_PER_COST)


def machine_hours(load):
    return max(load.values()) * SEC_PER_COST / SLOTS / USE / 3600


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=0, help="shifts the clip rotation (the CI gives the run number)")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()
    here = HERE
    if args.quiet:
        sys.stdout = open(os.devnull, "w")
    union = collections.OrderedDict()
    for mode in MODES:
        define(mode, args.seed)
        for c in CASES:
            union.setdefault(c["id"], c)
        for hosts in (HOSTS4, HOSTS5):
            d = os.path.join(here, "split_%s_%dm" % (mode, len(hosts)))
            os.makedirs(d, exist_ok=True)
            out, load = split(hosts)
            for h, ids in out.items():
                with open(os.path.join(d, h + ".txt"), "w", newline="\n") as f:
                    f.write("\n".join(ids) + "\n")
            print("%s, %d machines: ~%.1f h per machine (target %d h; cost per machine %s)" % (
                mode, len(hosts), machine_hours(load), TARGET_H[mode], ", ".join("%.0f" % l for l in load.values())))
        d = os.path.join(here, "split_%s_4m_after_av1" % mode)
        os.makedirs(d, exist_ok=True)
        out, load = split(HOSTS4, AV1_HOURS[mode])
        for h, ids in out.items():
            with open(os.path.join(d, h + ".txt"), "w", newline="\n") as f:
                f.write("\n".join(ids) + "\n")
        print("%s after SVT-AV1: every machine done ~%.1f h after the start (SVT-AV2 per machine: %s)" % (
            mode, machine_hours(load), ", ".join("%s %.1f h" % (h, machine_hours({h: load[h]}) - AV1_HOURS[mode][h])
                                                 for h in HOSTS4)))
        longest = max(CASES, key=task_sec)
        encodes = sum(c["runs"] if c["check"] == "r2r" else (len(c["variants"]) if c["variants"] else (2 if c["check"] == "multipass" else 1))
                      for c in CASES)
        print("%s: tests %d, cases %d, encodes %d, total cost %.0f; longest encode ~%.1f h (%s)" % (
            mode, len(TESTS), len(CASES), encodes, sum(c["cost"] for c in CASES), task_sec(longest) / 3600, longest["id"]))
        print("  cases per group:", dict(collections.Counter(c["group"] for c in CASES)))
        print("  clip use:", dict(collections.Counter(c["clip"] for c in CASES).most_common()))
        write_md(here, encodes, mode)
    with open(os.path.join(here, "cases.jsonl"), "w", newline="\n") as f:
        for c in union.values():
            f.write(json.dumps(c) + "\n")
    with open(os.path.join(here, "clips.json"), "w", newline="\n") as f:
        json.dump({k: dict(file=v[0], w=v[1], h=v[2], args=v[3], desc=v[4]) for k, v in CLIPS.items()}, f, indent=1)
    print("cases.jsonl: %d cases (weekend + nightly)" % len(union))


def pname(p):
    return {None: "-", -2: "MRS", -1: "MR"}.get(p, "M%s" % p)


def write_md(here, encodes, mode):
    L = []
    L.append("# SVT-AV2 stability run (%s list: %s)\n" % (mode, ", ".join(pname(p) for p in MODES[mode])))
    L.append("Encoder: SVT-AV2 master (built Release and Debug on each machine). Decoder: libavm `avmdec` v1.0.0 "
             "(the AV2 reference decoder; the same version SVT-AV2's own CI uses).\n")
    per = [len(t["clips"]) for t in TESTS.values()]
    L.append("Every encode is %d frames (multi-view: %d time instants; fewer for the few encodes that would take more than 3 h), "
             "on %d to %d clips per test. The clips are the clips of the "
             "SVT-AV1 tests (y4m; the SVT-AV1 .yuv clips are wrapped as y4m with the same pixels; 4K left out). They rotate from "
             "test to test through the pools below, and each run starts where the previous one stopped (the run number shifts the "
             "rotation), so the runs go through all of them. AV2-only special clips (4:2:2/4:4:4, multi-view, tiny sizes, ...) are "
             "made from SVT-AV1 clips. %d tests, %d cases, about %d encodes, split over the 4 SVT-AV2 machines (Ubuntu11-14). "
             "About %d h per machine. The clip names below are those of the list with run number 0.\n"
             % (FRAMES, FRAMES, min(per), max(per), len(TESTS), len(CASES), encodes, TARGET_H[mode]))
    L.append("Base command: `svtav2 -i <clip> -b out.ivf -n 30 --progress 0 --preset <P> <options> -o recon.yuv`\n")
    L.append("## Checks\n")
    L.append("| Check | Pass when |\n|---|---|")
    L.append("| conform | the encode succeeds and avmdec decodes the stream to exactly the encoder's reconstruction (bit-exact) |")
    L.append("| r2r | %d identical encodes give the same bitstream md5; run 1 is also checked for conformance |" % R2R_RUNS)
    L.append("| compare | every variant gives the same bitstream (for --obu/--ivf: the same decoded pictures); variant 1 conform |")
    L.append("| reject | the encoder refuses the command line with an error: exit code 1-127, no crash signal, no bitstream |")
    L.append("| nocrash | conform, or a clean rejection: never a crash or a hang |")
    L.append("| multipass | `--pass 1` then `--pass 2` with the same `--stats` file; pass 2 conform |")
    L.append("\nA crash (signal), a hang (timeout: 2 h; 4 h at M0; 6 h for the Debug build, 8 h at M0/M1), a decode error or a recon/decode mismatch fails any test. "
             "Some tests also require a warning in the encoder output (column Warn).\n")
    L.append("## Clips\n")
    L.append("| Pool | In a clip list | Clips |\n|---|---|---|")
    used = {v: k for k, v in POOL_OF.items()}
    for pool, names in POOLS.items():
        L.append("| %s | %s | %d: %s |" % (pool, used.get(pool, "(named)"), len(names), ", ".join("`%s`" % n for n in sorted(names, key=str.lower))))
    L.append("\n| AV2-only special clip | Content |\n|---|---|")
    pooled = {n for names in POOLS.values() for n in names}
    for k, v in CLIPS.items():
        if k not in pooled:
            L.append("| `%s` | %s, %dx%d |" % (k, v[4], v[1], v[2]))
    groups = collections.OrderedDict()
    for t, d in TESTS.items():
        groups.setdefault(d["group"], []).append((t, d))
    for g, items in groups.items():
        L.append("\n## %s (%d tests)\n" % (g.replace("_", " and "), len(items)))
        L.append("| Test | Check | Options | Presets | Clips | Warn |\n|---|---|---|---|---|---|")
        for t, d in items:
            pres = ",".join(pname(p) for p in d["presets"])
            cmd = d["cmd"].replace("|", "\\|") or "(defaults)"
            extra = "" if d["frames"] == FRAMES else " (-n %d)" % d["frames"]
            clips = ", ".join(("%s: %s" % (POOL_OF[s], c)) if s.startswith("@") else c for s, c in zip(d["spec"], d["clips"]))
            L.append("| %s | %s | `%s`%s | %s | %s | %s |" % (t, d["check"], cmd, extra, pres, clips,
                                                          d["warn"] or ""))
    with open(os.path.join(here, "TESTS_%s.md" % mode), "w", newline="\n", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
