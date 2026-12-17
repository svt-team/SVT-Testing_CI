#!/usr/bin/env python3
"""Aggregates task results into case results.

  python3 summarize.py [--list ids.txt ...] [--out dir] results_dir [results_dir ...]
    results_dir: each machine's results/ folder, or copies of them
    --list:      only the cases in these files (e.g. one machine's split, or all of a nightly split); default all
    --out:       where summary.md and summary.csv go (default: next to this script)
Prints the totals; exit code 1 if any case is not PASS.
"""
import argparse, collections, csv, glob, json, os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="append", default=[])
    ap.add_argument("--out", default=ROOT)
    ap.add_argument("--title", default="SVT-AV2 stability run: results")
    ap.add_argument("dirs", nargs="*")
    opts = ap.parse_args()
    dirs = opts.dirs or [os.path.join(ROOT, "results")]
    keep = None
    if opts.list:
        keep = set()
        for p in opts.list:
            with open(p) as f:
                keep.update(l.strip() for l in f if l.strip())
    cases = collections.OrderedDict()
    with open(os.path.join(ROOT, "cases.jsonl")) as f:
        for l in f:
            c = json.loads(l)
            if keep is None or c["id"] in keep:
                cases[c["id"]] = c
    tasks = collections.defaultdict(dict)
    for d in dirs:
        for p in glob.glob(os.path.join(d, "*.json")):
            with open(p) as f:
                r = json.load(f)
            cid, k = r["task"].rsplit("#", 1)
            tasks[cid][int(k)] = r
    rows = []
    for cid, c in cases.items():
        n = len(c["variants"]) if c["check"] == "compare" else (c["runs"] if c["check"] == "r2r" else 1)
        t = tasks.get(cid, {})
        host = ",".join(sorted({r.get("host", "?") for r in t.values()}))
        if not t:
            rows.append((c, "NOT_RUN", "", host, ""))
            continue
        if len(t) < n:
            rows.append((c, "INCOMPLETE", "%d of %d tasks done" % (len(t), n), host, ""))
            continue
        bad = [r for r in t.values() if r["outcome"] != "PASS"]
        if bad:
            worst = sorted(bad, key=lambda r: {"CRASH": 0, "HANG": 1, "RUNNER_ERROR": 2}.get(r["outcome"], 3))[0]
            rows.append((c, worst["outcome"], "%s: %s" % (worst["task"].rsplit("#", 1)[1], worst.get("detail", "")),
                         host, worst.get("cmd", "")))
            continue
        status, detail = "PASS", ""
        if c["check"] in ("r2r", "compare"):
            obu = c["check"] == "compare" and any("--obu" in v for v in c["variants"])
            key = "dec_md5" if obu else "enc_md5"
            md5s = [t[k].get(key) for k in range(n)]
            if len(set(md5s)) != 1:
                status = "R2R_MISMATCH" if c["check"] == "r2r" else "COMPARE_MISMATCH"
                groups = collections.Counter(md5s)
                detail = "%d distinct %s: %s" % (len(groups), key, ", ".join("%s x%d" % ((m or "none")[:8], v)
                                                                            for m, v in groups.most_common()))
        rows.append((c, status, detail, host, t[0].get("cmd", "")))

    tot = collections.Counter(r[1] for r in rows)
    by_group = collections.defaultdict(collections.Counter)
    for r in rows:
        by_group[r[0]["group"]][r[1]] += 1
    L = ["# %s\n" % opts.title,
         "Cases: %d. %s\n" % (len(rows), ", ".join("%s %d" % kv for kv in tot.most_common())),
         "| Group | Cases | PASS | not PASS |", "|---|---|---|---|"]
    for g, cnt in by_group.items():
        L.append("| %s | %d | %d | %d |" % (g, sum(cnt.values()), cnt["PASS"], sum(cnt.values()) - cnt["PASS"]))
    L.append("\n## Not passing\n")
    L.append("| Case | Status | Detail | Host |\n|---|---|---|---|")
    for c, s, d, h, cmd in rows:
        if s != "PASS":
            L.append("| %s | %s | %s | %s |" % (c["id"], s, d.replace("|", "/")[:200], h))
    L.append("\n## Commands of the failures\n")
    for c, s, d, h, cmd in rows:
        if s not in ("PASS", "NOT_RUN", "INCOMPLETE") and cmd:
            L.append("- `%s` (%s)\n  `%s`" % (c["id"], s, cmd))
    with open(os.path.join(opts.out, "summary.md"), "w") as f:
        f.write("\n".join(L) + "\n")
    with open(os.path.join(opts.out, "summary.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["case", "test", "group", "check", "preset", "clip", "status", "detail", "host", "cmd"])
        for c, s, d, h, cmd in rows:
            w.writerow([c["id"], c["test"], c["group"], c["check"], c["preset"], c["clip"], s, d, h, cmd])
    print("cases %d: %s" % (len(rows), dict(tot)))
    return 0 if tot["PASS"] == len(rows) else 1


if __name__ == "__main__":
    sys.exit(main())
