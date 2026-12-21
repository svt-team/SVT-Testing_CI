#!/usr/bin/env python3
"""SVT-AV2 manual stability run: runs the cases of one machine.

  python3 runner.py --list split_weekend_4m/Ubuntu11.txt --jobs 24          # the real run
  python3 runner.py --list all --validate --jobs 30                      # quick accept/reject check (5 frames, M5)

Layout under ROOT (the folder of this script):
  bin/rel/svtav2  bin/dbg/svtav2  bin/avmdec  clips/  cases.jsonl
  results/<case>#<k>.json   one file per task (task = case x run/variant)
  work/<case>#<k>/          kept only when the task fails
A task that already has a result is skipped, so the runner can be restarted.
"""
import argparse, fcntl, hashlib, json, os, re, shutil, signal, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.abspath(__file__))
BIN = {"rel": os.path.join(ROOT, "bin", "rel", "svtav2"), "dbg": os.path.join(ROOT, "bin", "dbg", "svtav2")}
AVMDEC = os.path.join(ROOT, "bin", "avmdec")
CLIPS = os.path.join(ROOT, "clips")
RES = os.path.join(ROOT, "results")
WORK = os.path.join(ROOT, "work")
CFG_KEYS = {"--keyint": "Keyint", "--hierarchical-levels": "HierarchicalLevels", "--tune": "Tune",
            "--fast-decode": "FastDecode", "--enable-tf": "EnableTf"}
mem_lock = threading.Lock()
print_lock = threading.Lock()
# Several runners on one machine (the CI's test jobs): SVT_SLOTS_DIR + SVT_SLOTS make them share the machine,
# at most SVT_SLOTS encodes at once over all of them, and one memory gate for all of them.
SLOTS_DIR = os.environ.get("SVT_SLOTS_DIR", "")
SLOTS = int(os.environ.get("SVT_SLOTS", "0") or 0)
live = set()  # process groups of the running encoders/decoders, killed when the job is cancelled
live_lock = threading.Lock()


class machine_slot:
    """One of the SVT_SLOTS encode slots of the machine (a flock on SVT_SLOTS_DIR/slot<i>); no-op if unset."""
    def __enter__(self):
        self.f = None
        while SLOTS_DIR and SLOTS > 0:
            for i in range(SLOTS):
                f = open(os.path.join(SLOTS_DIR, "slot%d" % i), "w")
                try:
                    fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    self.f = f
                    return self
                except OSError:
                    f.close()
            time.sleep(2)
        return self

    def __exit__(self, *a):
        if self.f:
            self.f.close()


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def mem_avail_gb():
    with open("/proc/meminfo") as f:
        for l in f:
            if l.startswith("MemAvailable:"):
                return int(l.split()[1]) / 1048576.0
    return 999.0


def need_gb(case, clipinfo):
    c = clipinfo[case["clip"]]
    px = c["w"] * c["h"] * (int(case["clip"][2]) if case["clip"].startswith("mv") else 1)
    g = 1.0 + px / 2.0e6 * 3.0
    if case["preset"] is not None and case["preset"] <= 0:
        g *= 2.5
    if case["debug"]:
        g *= 1.5
    return min(g, 40.0)


def wait_for_memory(gb, reserve=8.0):
    # one task at a time passes the gate, then gives a big encoder a moment to allocate before the next one checks
    with mem_lock:
        f = open(os.path.join(SLOTS_DIR, "memory"), "w") if SLOTS_DIR else None
        try:
            if f:
                fcntl.flock(f, fcntl.LOCK_EX)
            while mem_avail_gb() < gb + reserve:
                time.sleep(5)
            if gb >= 3.0:
                time.sleep(2)
        finally:
            if f:
                f.close()


def run(cmd, cwd, timeout, stdin_path=None):
    """Returns (rc, log, seconds). rc None = timeout (whole process group killed)."""
    t0 = time.time()
    log_path = os.path.join(cwd, "log_%d.txt" % int(t0 * 1000))
    with open(log_path, "wb") as logf:
        p = subprocess.Popen(cmd, cwd=cwd, stdout=logf, stderr=subprocess.STDOUT,
                             stdin=subprocess.PIPE if stdin_path else subprocess.DEVNULL, start_new_session=True)
        with live_lock:
            live.add(p.pid)
        feeder = None
        if stdin_path:
            def feed():
                try:
                    with open(stdin_path, "rb") as f:
                        for chunk in iter(lambda: f.read(1 << 20), b""):
                            p.stdin.write(chunk)
                except (BrokenPipeError, OSError):
                    pass
                finally:
                    try:
                        p.stdin.close()
                    except OSError:
                        pass
            feeder = threading.Thread(target=feed, daemon=True)
            feeder.start()
        try:
            rc = p.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except OSError:
                pass
            p.wait()
            rc = None
        finally:
            with live_lock:
                live.discard(p.pid)
    with open(log_path, "rb") as f:
        log = f.read().decode(errors="replace")
    os.remove(log_path)
    return rc, log, time.time() - t0


def classify(rc, bitstream):
    if rc is None:
        return "HANG"
    if rc < 0 or rc > 128:
        return "CRASH"
    if rc != 0:
        return "rejected"
    if not os.path.exists(bitstream) or os.path.getsize(bitstream) == 0:
        return "no_output"
    return "encoded"


def build_cmd(case, k, clipinfo, work, frames, preset, binary, recon):
    """Returns (cmd, stdin_path). k = run index (r2r) or variant index (compare)."""
    clip = clipinfo[case["clip"]]
    args = list(case["args"])
    if case["variants"]:
        args = list(case["variants"][k]) + args
    inp = os.path.join(CLIPS, clip["file"])
    in_args = list(clip["args"])
    stdin_path = None
    pre = []
    if "@YUV" in args:
        args.remove("@YUV")
        y = clipinfo[case["clip"] + "_yuv"]
        inp, in_args = os.path.join(CLIPS, y["file"]), list(y["args"])
    if "@STDIN" in args:
        args.remove("@STDIN")
        stdin_path, inp = inp, "stdin"
    if "@TAIL15" in args:
        args.remove("@TAIL15")
        inp = os.path.join(CLIPS, clipinfo["c480_tail15"]["file"])
    if "@NOINPUT" in args:
        args.remove("@NOINPUT")
        inp = os.path.join(CLIPS, "does_not_exist.y4m")
    if "@QPFILE" in args:
        qp = os.path.join(work, "qp.txt")
        with open(qp, "w") as f:
            f.write("".join("%d\n" % (60 + 20 * (i % 6)) for i in range(frames)))
        args[args.index("@QPFILE")] = qp
    if "@CFG" in args:
        args.remove("@CFG")
        ref = case["variants"][0]
        cfg = os.path.join(work, "test.cfg")
        with open(cfg, "w") as f:
            for i in range(0, len(ref), 2):
                f.write("%s : %s\n" % (CFG_KEYS[ref[i]], ref[i + 1]))
        args = ["-c", cfg] + args
    i_args = ["-i", inp]
    if "@MVFILES" in args:
        args.remove("@MVFILES")
        # --num-views must come before the per-view -i options
        pre = ["--num-views", args[args.index("--num-views") + 1]]
        j = args.index("--num-views")
        del args[j:j + 2]
        i_args = []
        for v in ("mv_v0.y4m", "mv_v1.y4m"):
            i_args += ["-i", os.path.join(CLIPS, v)]
    bitstream = os.path.join(work, "out.ivf")
    cmd = [binary] + pre + i_args + ["-b", bitstream, "-n", str(frames), "--progress", "0"] + in_args
    if preset is not None:
        cmd += ["--preset", str(preset)]
    if recon:
        cmd += ["-o", os.path.join(work, "recon.yuv")]
    cmd += args
    return cmd, stdin_path, bitstream


def n_tasks(case):
    if case["check"] == "r2r":
        return case["runs"]
    if case["check"] == "compare":
        return len(case["variants"])
    return 1


def decode(work, bitstream, timeout):
    out = os.path.join(work, "dec.yuv")
    rc, log, sec = run([AVMDEC, "--rawvideo", "--skip-film-grain", "-o", out, bitstream], work, timeout)
    if rc != 0 or not os.path.exists(out):
        return None, "avmdec exit %s: %s" % (rc, " | ".join(log.strip().splitlines()[-3:])), sec
    return md5(out), "", sec


def do_task(case, k, clipinfo, opts):
    tid = "%s#%d" % (case["id"], k)
    res_path = os.path.join(RES, tid + ".json")
    if os.path.exists(res_path) and not opts.redo:
        return None
    work = os.path.join(WORK, tid)
    shutil.rmtree(work, ignore_errors=True)
    os.makedirs(work)
    binary = BIN["dbg" if case["debug"] else "rel"]
    frames, preset = case["frames"], case["preset"]
    if opts.validate:
        frames = min(frames, 5)
        preset = 5 if preset is not None else None
    chk = case["check"]
    want_recon = not opts.validate and chk in ("conform", "nocrash", "multipass") or (chk in ("r2r", "compare") and k == 0)
    want_recon = want_recon and not opts.validate
    r = dict(task=tid, case=case["id"], test=case["test"], k=k, check=chk, host=(os.environ.get("SVT_LABEL") or os.uname()[1]), outcome="", detail="",
             enc_md5=None, dec_md5=None, recon_md5=None, seconds=0.0, cmd="")
    timeout = 600 if opts.validate else case["timeout"]
    wait_for_memory(need_gb(case, clipinfo) if not opts.validate else 1.0)

    if chk == "multipass" and not opts.validate:
        stats = os.path.join(work, "pass.stat")
        cmd1, _, bs = build_cmd(case, k, clipinfo, work, frames, preset, binary, False)
        cmd1 += ["--pass", "1", "--stats", stats]
        rc, log1, s1 = run(cmd1, work, timeout)
        o1 = classify(rc, bs) if rc != 0 else "encoded"
        if o1 != "encoded":
            r.update(outcome=o1 if o1 in ("HANG", "CRASH") else "FAIL", detail="pass 1: " + last_error(log1, rc),
                     cmd=" ".join(cmd1), seconds=s1)
            return finish(r, work, log1, res_path, opts)
        cmd, stdin_path, bs = build_cmd(case, k, clipinfo, work, frames, preset, binary, True)
        cmd += ["--pass", "2", "--stats", stats]
        log_prefix = " ".join(cmd1) + "\n" + log1 + "\n"
    else:
        cmd, stdin_path, bs = build_cmd(case, k, clipinfo, work, frames, preset, binary, want_recon)
        log_prefix = ""
    r["cmd"] = " ".join(cmd)
    rc, log, sec = run(cmd, work, timeout, stdin_path)
    r["seconds"] = round(sec, 1)
    log = log_prefix + log
    o = classify(rc, bs)
    r["rc"] = rc

    if o in ("HANG", "CRASH"):
        r.update(outcome=o, detail="timeout %d s" % timeout if o == "HANG" else "exit %s" % rc)
    elif chk == "reject":
        r.update(outcome="PASS" if o == "rejected" else "FAIL",
                 detail=last_error(log, rc) if o == "rejected" else "accepted (expected a rejection): " + o)
    elif o == "rejected":
        if chk == "nocrash":
            r.update(outcome="PASS", detail="rejected cleanly: " + last_error(log, rc))
        else:
            r.update(outcome="FAIL", detail="rejected: " + last_error(log, rc))
    elif o == "no_output":
        r.update(outcome="FAIL", detail="exit 0 but no bitstream")
    elif opts.validate:
        r.update(outcome="PASS", detail="accepted")
    else:
        r["enc_md5"] = md5(bs)
        r["outcome"], r["detail"] = "PASS", ""
        if want_recon:
            recon = os.path.join(work, "recon.yuv")
            r["recon_md5"] = md5(recon) if os.path.exists(recon) else None
            dmd5, derr, dsec = decode(work, bs, timeout)
            r["dec_md5"] = dmd5
            r["seconds"] = round(sec + dsec, 1)
            if dmd5 is None:
                r.update(outcome="FAIL", detail="DECODE_ERROR " + derr)
            elif r["recon_md5"] is None:
                r.update(outcome="FAIL", detail="no recon file")
            elif dmd5 != r["recon_md5"]:
                r.update(outcome="FAIL", detail="MISMATCH recon %s decoded %s" % (r["recon_md5"][:8], dmd5[:8]))
        elif case["check"] == "compare" and any(v in ("--obu", "--ivf") for v in case["variants"][k]):
            dmd5, derr, dsec = decode(work, bs, timeout)
            r["dec_md5"] = dmd5
            if dmd5 is None:
                r.update(outcome="FAIL", detail="DECODE_ERROR " + derr)
    warn_k = n_tasks(case) - 1 if chk == "compare" else 0
    if r["outcome"] == "PASS" and case["warn"] and k == warn_k and not opts.validate \
            and not re.search(case["warn"], log, re.IGNORECASE):
        r.update(outcome="FAIL", detail="missing expected warning /%s/" % case["warn"])
    return finish(r, work, log, res_path, opts)


def last_error(log, rc):
    errs = [l.strip() for l in log.splitlines() if "rror" in l]
    return (errs[0] if errs else "exit %s" % rc)[:300]


def finish(r, work, log, res_path, opts):
    r["log_tail"] = "\n".join(log.splitlines()[-25:])
    if r["outcome"] == "PASS":
        shutil.rmtree(work, ignore_errors=True)
    else:
        with open(os.path.join(work, "encoder_log.txt"), "w") as f:
            f.write(r["cmd"] + "\n" + log)
        # recon/decoded files are big: keep the bitstream, drop the yuv unless it is a mismatch
        if "MISMATCH" not in r["detail"]:
            for n in ("recon.yuv", "dec.yuv"):
                try:
                    os.remove(os.path.join(work, n))
                except OSError:
                    pass
    tmp = res_path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(r, f, indent=1)
    os.replace(tmp, res_path)
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", required=True, help="file with case ids, or 'all'")
    ap.add_argument("--jobs", type=int, default=24)
    ap.add_argument("--validate", action="store_true", help="5 frames at M5, only accept/reject (results in results_validate/)")
    ap.add_argument("--redo", action="store_true")
    ap.add_argument("--match", default="", help="only case ids matching this regex")
    opts = ap.parse_args()
    global RES, WORK
    if opts.validate:
        RES, WORK = RES + "_validate", WORK + "_validate"
    os.makedirs(RES, exist_ok=True)
    os.makedirs(WORK, exist_ok=True)
    with open(os.path.join(ROOT, "clips.json")) as f:
        clipinfo = json.load(f)
    cases = {}
    with open(os.path.join(ROOT, "cases.jsonl")) as f:
        for l in f:
            c = json.loads(l)
            cases[c["id"]] = c
    if opts.list == "all":
        ids = sorted(cases, key=lambda i: -cases[i]["cost"])
    else:
        with open(opts.list) as f:
            ids = [l.strip() for l in f if l.strip()]
    if opts.match:
        ids = [i for i in ids if re.search(opts.match, i)]
    tasks = [(cases[i], k) for i in ids for k in range(n_tasks(cases[i]))]
    total = len(tasks)
    done = [0]
    bad = []
    t0 = time.time()

    def one(t):
        try:
            with machine_slot():
                r = do_task(t[0], t[1], clipinfo, opts)
        except Exception as e:  # runner bug: record it, never stop the run
            r = dict(task="%s#%d" % (t[0]["id"], t[1]), outcome="RUNNER_ERROR", detail=repr(e))
            with open(os.path.join(RES, r["task"] + ".json"), "w") as f:
                json.dump(r, f)
        with print_lock:
            done[0] += 1
            if r and r["outcome"] != "PASS":
                bad.append(r["task"])
            if r:
                print("[%d/%d %5.0fs] %-8s %s %s" % (done[0], total, time.time() - t0, r["outcome"], r["task"],
                                                     r.get("detail", "")[:160]), flush=True)

    def stop(sig, frame):  # Cancel workflow: the encoders run in their own sessions, kill them too
        with live_lock:
            for pid in list(live):
                try:
                    os.killpg(pid, signal.SIGKILL)
                except OSError:
                    pass
        print("stopped by signal %d" % sig, flush=True)
        os._exit(128 + sig)

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    print("%s: %d cases, %d tasks, %d jobs%s" % ((os.environ.get("SVT_LABEL") or os.uname()[1]), len(ids), total, opts.jobs,
                                                 " (validate)" if opts.validate else ""), flush=True)
    with ThreadPoolExecutor(max_workers=opts.jobs) as ex:
        list(ex.map(one, tasks))
    print("DONE %d tasks in %.0f s, %d not PASS" % (total, time.time() - t0, len(bad)), flush=True)
    for b in bad:
        print("  NOT PASS", b)


if __name__ == "__main__":
    main()
