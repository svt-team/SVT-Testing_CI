#!/usr/bin/env python3
"""Cuts one machine's SVT-AV2 cases into GitHub jobs: one job per test group, the big groups in parts.

  python3 ci_jobs.py --mode nightly --label Ubuntu11 --matrix        # JSON list of the jobs, longest first
  python3 ci_jobs.py --mode nightly --label Ubuntu11 --part GOP_2 --out cases.txt   # the case ids of one job

nightly / weekend: the cases of split_<mode>_4m/<host>.txt (one file per runner label).
validate:          every case of the nightly list (the quick check, 5 frames at M5, on one machine).
In a run of both encoders (SVT_AV2_AFTER_AV1=1) nightly / weekend take split_<mode>_4m_after_av1/<label>.txt.
The cut only depends on the files of this folder, so every job finds the same parts.
"""
import argparse, collections, json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PARTS = 12  # about this many jobs per machine; a group bigger than 1/PARTS of the machine is cut in parts


def host_of(label):
    if not label.startswith("Ubuntu") or not label[6:].isdigit():
        sys.exit("label %s: want Ubuntu<N>" % label)
    return label


def parts(mode, label):
    cases = collections.OrderedDict()
    with open(os.path.join(HERE, "cases.jsonl")) as f:
        for l in f:
            c = json.loads(l)
            cases[c["id"]] = c
    if mode == "validate":
        # every case of the nightly list (every test; the weekend only adds clips)
        ids = []
        for h in sorted(os.listdir(os.path.join(HERE, "split_nightly_4m"))):
            with open(os.path.join(HERE, "split_nightly_4m", h)) as f:
                ids += [l.strip() for l in f if l.strip()]
        pos = {c: k for k, c in enumerate(cases)}
        ids.sort(key=pos.get)
        cost = {i: 1.0 for i in ids}          # validate: every case is one short M5 encode
    else:
        # a run of both encoders (SVT_AV2_AFTER_AV1=1): the split that allows for each machine's SVT-AV1 time
        sub = "split_%s_4m_after_av1" if os.environ.get("SVT_AV2_AFTER_AV1") == "1" else "split_%s_4m"
        path = os.path.join(HERE, sub % mode, host_of(label) + ".txt")
        with open(path) as f:
            ids = [l.strip() for l in f if l.strip()]
        cost = {i: max(cases[i]["cost"], 0.02) for i in ids}
    groups = collections.OrderedDict()
    for i in ids:
        groups.setdefault(cases[i]["group"], []).append(i)
    target = sum(cost.values()) / PARTS
    out = []
    for g in sorted(groups):
        gids = groups[g]
        n = max(1, min(len(gids), math.ceil(sum(cost[i] for i in gids) / target)))
        bins = [[] for _ in range(n)]
        load = [0.0] * n
        for i in sorted(gids, key=lambda i: (-cost[i], i)):   # longest first to the least loaded part
            k = min(range(n), key=lambda k: (load[k], k))
            bins[k].append(i)
            load[k] += cost[i]
        for k in range(n):
            out.append(dict(key=g if n == 1 else "%s_%d" % (g, k + 1),
                            name=g if n == 1 else "%s %d/%d" % (g, k + 1, n),
                            cases=len(bins[k]), cost=round(load[k], 1), ids=bins[k]))
    out.sort(key=lambda p: (-p["cost"], p["key"]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", required=True, choices=["nightly", "weekend", "validate"])
    ap.add_argument("--label", required=True, help="runner label of the machine, Ubuntu11..Ubuntu14")
    ap.add_argument("--matrix", action="store_true", help="print the jobs as a JSON list for a GitHub matrix")
    ap.add_argument("--part", help="write the case ids of this part")
    ap.add_argument("--out", help="file for --part (default stdout)")
    a = ap.parse_args()
    P = parts(a.mode, a.label)
    if a.matrix:
        print(json.dumps([dict(key=p["key"], name="%s (%d case%s)" % (p["name"], p["cases"], "" if p["cases"] == 1 else "s")) for p in P]))
    elif a.part:
        p = [p for p in P if p["key"] == a.part]
        if not p:
            sys.exit("no part %s in the %s list of %s" % (a.part, a.mode, a.label))
        txt = "".join(i + "\n" for i in p[0]["ids"])
        if a.out:
            with open(a.out, "w") as f:
                f.write(txt)
        else:
            sys.stdout.write(txt)
    else:
        for p in P:
            print("%-22s %4d cases  cost %7.1f" % (p["name"], p["cases"], p["cost"]))
        print("total %d cases in %d jobs" % (sum(p["cases"] for p in P), len(P)))


if __name__ == "__main__":
    main()
