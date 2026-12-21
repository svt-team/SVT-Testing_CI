#!/usr/bin/env python3
"""Writes av1_clips.tsv: the clips of the SVT-AV1 tests, as SVT-AV2 uses them.

Run it on one of the CI machines after the SVT-AV1 clip sets change (reads headers only):
  python3 av2/av1_clip_list.py .github/workflows/av1-nightly.yml [clip library] > av2/av1_clips.tsv
  (av1-nightly.yml lists the SVT-AV1 tests the CI runs; the library defaults to /home/svt_test/stream/weekend_run_set)

Which clips: for every SVT-AV1 test in the CI, the clip set PyFeaturesControl.py gives it (TEST_SETS by name, or
every file of weekend_run_set/<set> for the r2r tests), the same lookup SVT-AV1 does.
.yuv clips are kept: prep_clips.sh wraps them as y4m (same pixels), with the size, fps and bit depth of
yuv_library.py. 4K clips are left out (SVT-AV2 at M0-M5 is too slow for them).

Pools (column 2), what make_tests.py rotates through:
  LOW8 / LOW10   landscape, up to 1280x720         HD8 / HD10   landscape, above 1280x720
  PORT / PORTHD  portrait, up to / above 1280x720  SC / SC10    sc_test_set (screen content)
  STILL          still_image + all_intra sets      TINY         a side below 100 pixels
  CORRUPT        the corrupted source
"""
import ast, os, re, sys

ROOT = "/home/svt_test/stream/weekend_run_set"
SCRIPTS = "/home/CI_Script"
# short names kept for the clips the AV2-only special clips are made from (crops, 4:2:2/4:4:4, multi-view, ...)
ALIAS = {
    "Sarnoff_852x480_8bit_60Hz_P420_100frame": "c480",
    "RAND_852x480_8bit_30Hz_P420_100frame": "c480r",
    "BalloonFestival_854x478_24fps_10bit": "c478_10",
    "LiveMusic_1080P-14af_horizontal_clip_0_k_6_1280x720": "c720",
    "Slides1_1920x1080_30fps_8bit_420": "sc1080",
    "corrupted_source_852x480_100frame": "corrupt480",
}


def literal(src, start):
    j = src.index("{", start)
    depth = 0
    for k in range(j, len(src)):
        depth += {"{": 1, "}": -1}.get(src[k], 0)
        if depth == 0:
            return ast.literal_eval(re.sub(r"#[^\n]*", "", src[j:k + 1]))


def ci_tests(workflow):
    tests = set()
    for m in re.finditer(r"\btest:\s*([A-Za-z0-9_%.+-]+)\s*\}", open(workflow).read()):   # matrix rows {..., test: X}
        tests.add(m.group(1))
    return tests


def y4m_header(path):
    with open(path, "rb") as f:
        toks = f.readline().decode(errors="replace").split()
    h = {"c": "420"}
    for t in toks[1:]:
        if t[0] in "WH":
            h[t[0]] = int(t[1:])
        elif t[0] == "F":
            h["F"] = t[1:]
        elif t[0] == "C":
            h["c"] = t[1:]
    return h


def main():
    global ROOT
    if len(sys.argv) > 2:
        ROOT = sys.argv[2]
    src = open(os.path.join(SCRIPTS, "PyFeaturesControl.py"), encoding="latin-1").read()
    sets = literal(src, src.index("TEST_SETS = {"))
    main_set = re.search(r'^MAIN_CLIP_SET = "(.*)"', src, re.M).group(1)
    test_set = {}
    pat = (r"^\s*'([^']+)'\s*:\s*\[\[.*?\],\s*\[.*?\],\s*-?\d+\s*,\s*(?:\[[^\]]*\]|lambda.*?else \[[^\]]*\])\s*,\s*"
           r"('[^']*'|\"[^\"]*\"|MAIN_CLIP_SET)")
    for m in re.finditer(pat, src, re.M):
        s = m.group(2).strip("'\"")
        test_set.setdefault(m.group(1), main_set if s == "MAIN_CLIP_SET" else s)
    sys.path.insert(0, os.path.join(SCRIPTS, "scripts"))
    from yuv_library import getyuvlist
    yuvlib = {x["name"]: x for x in getyuvlist()}
    yuvlib.setdefault("station2_360p25_60f", dict(width=640, height=360, bitdepth=8, fps_num=25, fps_denom=1))

    files = []
    for root, _, fs in os.walk(ROOT):
        files += [os.path.join(root, f) for f in sorted(fs)]
    files.sort()
    used = {}                                      # path -> set names
    tests = ci_tests(sys.argv[1])
    missing = sorted(t for t in tests if t not in test_set)
    if missing:
        sys.exit("tests not found in PyFeaturesControl.py: %s" % missing)
    for t in sorted(tests):
        s = test_set[t]
        if "r2r_test" in t:
            hits = [p for p in files if os.path.relpath(p, ROOT).split(os.sep)[0] == s]
        else:
            names = [x["name"] for x in sets.get(s, sets[main_set])]
            hits = []
            for n in names:
                h = [p for p in files if os.path.basename(p)[:-4] == n]
                if h:
                    hits.append(h[0])
        for p in hits:
            used.setdefault(p, set()).add(s)

    rows, seen = [], {}
    for p in sorted(used, key=lambda p: (not p.endswith(".y4m"), p)):   # a y4m wins over a yuv of the same name
        name = os.path.basename(p)[:-4]
        if name in seen:
            seen[name][7] = ",".join(sorted(set(seen[name][7].split(",")) | used[p]))
            continue
        if p.endswith(".y4m"):
            h = y4m_header(p)
            w, ht, c = h["W"], h["H"], h["c"]
            depth = 10 if "p10" in c else 8
            if not c.startswith("420"):
                continue
            num, den = h.get("F", "30:1").split(":")
            size = os.path.getsize(p)
            frames = size // (w * ht * 3 // 2 * (2 if depth > 8 else 1) + 6)
        elif p.endswith(".yuv") and name in yuvlib:
            e = yuvlib[name]
            w, ht, depth = int(e["width"]), int(e["height"]), int(e["bitdepth"])
            num, den = int(float(e["fps_num"])), int(float(e["fps_denom"]))
            frames = os.path.getsize(p) // (w * ht * 3 // 2 * (2 if depth > 8 else 1))
        else:
            continue
        sets_ = used[p]
        if w * ht >= 3840 * 2000 or max(w, ht) >= 3840:
            continue                                   # 4K: left out
        if sets_ & {"sc_test_set"}:
            pool = "SC10" if depth > 8 else "SC"
        elif sets_ <= {"still_image", "all_intra"}:
            pool = "STILL"
        elif name.startswith("corrupted_source"):
            pool = "CORRUPT"
        elif min(w, ht) < 100:
            pool = "TINY"
        elif ht > w:
            pool = "PORTHD" if w * ht > 1280 * 720 else "PORT"
        else:
            pool = ("HD" if w * ht > 1280 * 720 else "LOW") + ("10" if depth > 8 else "8")
        row = [ALIAS.get(name, name), pool, os.path.relpath(p, ROOT), w, ht, depth, "%s:%s" % (num, den),
               ",".join(sorted(sets_)), min(30, frames)]
        seen[name] = row
        rows.append(row)
    print("# key\tpool\tfile (under weekend_run_set)\tw\th\tbits\tfps\tSVT-AV1 sets\tframes")
    for r in sorted(rows, key=lambda r: (r[1], r[0].lower())):
        print("\t".join(str(x) for x in r))


if __name__ == "__main__":
    main()
