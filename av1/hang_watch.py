#!/usr/bin/env python3
"""Hang detector for one SVT-AV1 test step (started by av1/run_test.sh, Linux only).

PyFeaturesControl.py runs the encodes with GNU parallel in the background, so they are not children of the step:
they are found by their working folder (the runner's work folder). Every 30 s it looks at the SvtAv1EncApp /
SvtAv1DecApp processes running there. One is called hung when
  - stalled: it used no CPU for STALL_MIN minutes (a deadlock: every thread waits), or
  - too slow: it has run SLOW_X times longer than the longest finished encode of the same clip and preset
    (at least 2 of them finished) and at least SLOW_MIN minutes (a thread spinning forever). The finished
    times come from the /usr/bin/time --verbose output in the encode logs under bitstreams/.
For a hung process it writes what /proc shows (command, run time, CPU time, each thread's state and wait point,
the last progress line of its log) to <prefix>.hang, <prefix>.log and the step log, then kills it, so the test goes on and
the job summary can name the encode instead of the whole step timing out.
    python3 hang_watch.py <work folder> <result prefix> <pid to watch>
"""
import json
import os
import re
import shlex
import signal
import sys
import time

NAMES = ('SvtAv1EncApp', 'SvtAv1DecApp')
STALL_MIN = float(os.environ.get('SVT_HANG_STALL_MIN', '15'))
SLOW_X = float(os.environ.get('SVT_HANG_SLOW_X', '10'))
SLOW_MIN = float(os.environ.get('SVT_HANG_SLOW_MIN', '20'))
POLL = float(os.environ.get("SVT_HANG_POLL_S", "30"))
HZ = os.sysconf('SC_CLK_TCK')


def read(path, n=-1):
    try:
        with open(path, 'rb') as f:
            return f.read(n).decode('utf-8', 'replace')
    except OSError:
        return ''


def cpu_ticks(stat):
    # fields after the "(comm)" part: state is [0], utime [11], stime [12]
    rest = stat[stat.rfind(')') + 2:].split()
    return int(rest[11]) + int(rest[12]) if len(rest) > 12 else 0


def arg(argv, *keys):
    for i, a in enumerate(argv[:-1]):
        if a in keys:
            return argv[i + 1]
    return ''


def btime():
    for line in read('/proc/stat').splitlines():
        if line.startswith('btime '):
            return int(line.split()[1])
    return 0


ELAPSED = re.compile(r'Elapsed \(wall clock\) time \([^)]*\):\s*(?:(\d+):)?(\d+):([\d.]+)')
COMMAND = re.compile(r'Command being timed: "(.*)"')


def finished_times(workdir, since, cache):
    """{(comm, preset, input): [wall seconds]} of the encodes /usr/bin/time logged since the step started."""
    root = os.path.join(workdir, 'bitstreams')
    for d, _, files in os.walk(root):
        for n in files:
            if not n.endswith(('.txt', '.log')):
                continue
            p = os.path.join(d, n)
            try:
                mt = os.path.getmtime(p)
            except OSError:
                continue
            if mt < since or cache.get(p, (None,))[0] == mt:
                continue
            txt = read(p)
            c, e = COMMAND.search(txt), ELAPSED.search(txt)
            item = None
            if c and e:
                try:
                    argv = shlex.split(c.group(1))
                except ValueError:
                    argv = c.group(1).split()
                if argv:
                    secs = int(e.group(1) or 0) * 3600 + int(e.group(2)) * 60 + float(e.group(3))
                    item = (key_of(os.path.basename(argv[0]), argv), secs)
            cache[p] = (mt, item)
    out = {}
    for mt, item in cache.values():
        if item:
            out.setdefault(item[0], []).append(item[1])
    return out


def key_of(comm, argv):
    return (comm, arg(argv, '--preset', '--enc-mode'), arg(argv, '-i'))


def procs(workdir):
    out = {}
    for p in os.listdir('/proc'):
        if not p.isdigit():
            continue
        # by program name: the encoder renames its main thread (comm is "svt-app-main")
        argv = read('/proc/%s/cmdline' % p).split('\0')[:-1]
        comm = os.path.basename(argv[0]) if argv else ''
        if comm not in NAMES:
            continue
        try:
            if os.path.realpath(os.readlink('/proc/%s/cwd' % p)) != workdir:
                continue
        except OSError:
            continue
        stat = read('/proc/%s/stat' % p)
        if stat:
            rest = stat[stat.rfind(')') + 2:].split()
            out[int(p)] = (comm, argv, cpu_ticks(stat), int(rest[19]) / HZ if len(rest) > 19 else None)
    return out


def threads(pid):
    rows = {}
    base = '/proc/%d/task' % pid
    try:
        tids = os.listdir(base)
    except OSError:
        return ''
    for t in tids:
        st = read('%s/%s/stat' % (base, t))
        state = st[st.rfind(')') + 2:].split()[0] if st else '?'
        wchan = read('%s/%s/wchan' % (base, t)).strip() or '-'
        rows[(state, wchan)] = rows.get((state, wchan), 0) + 1
    return ', '.join('%d %s %s' % (n, s, w) for (s, w), n in sorted(rows.items(), key=lambda x: -x[1]))


def last_progress(argv, workdir):
    out = arg(argv, '-b', '-o')
    if not out:
        return ''
    log = os.path.join(workdir, re.sub(r'\.(bin|ivf|obu|yuv)$', '', out) + '.txt')
    try:
        with open(log, 'rb') as f:
            f.seek(max(0, os.path.getsize(log) - 4000))
            tail = f.read().decode('utf-8', 'replace')
    except OSError:
        return ''
    parts = [x.strip() for x in re.split(r'[\r\n]', tail) if x.strip()]
    return parts[-1][:200] if parts else ''


def main():
    if not os.path.isdir('/proc/self/task'):
        return 0   # no /proc (Mac): nothing to watch
    workdir, prefix, watch = os.path.realpath(sys.argv[1]), sys.argv[2], int(sys.argv[3])
    seen = {}       # pid -> dict(first, cpu, cpu_t, key, argv, comm)
    cache, since, boot = {}, time.time(), btime()
    while True:
        try:
            os.kill(watch, 0)
        except OSError:
            return 0
        now = time.time()
        cur = procs(workdir)
        for pid in list(seen):
            if pid not in cur:
                seen.pop(pid)
        done = None
        for pid, (comm, argv, cpu, start) in cur.items():
            s = seen.get(pid)
            if s is None or s['argv'] != argv:
                seen[pid] = dict(first=boot + start if boot and start is not None else now, cpu=cpu, cpu_t=now,
                                 argv=argv, comm=comm, key=key_of(comm, argv))
                continue
            if s.get('hung'):
                continue
            if cpu != s['cpu']:
                s['cpu'], s['cpu_t'] = cpu, now
            run = now - s['first']
            why = ''
            if now - s['cpu_t'] >= STALL_MIN * 60:
                why = 'stalled: no CPU used for %.0f min (deadlock)' % ((now - s['cpu_t']) / 60)
            elif run >= SLOW_MIN * 60:
                if done is None:
                    done = finished_times(workdir, since, cache)
                prev = done.get(s['key'], [])
                if len(prev) >= 2 and run >= max(SLOW_MIN * 60, SLOW_X * max(prev)):
                    why = ('too slow: running %.1f min, the other %d encodes of this clip and preset took at most %d s'
                           % (run / 60, len(prev), max(prev)))
            if not why:
                continue
            s['hung'] = True
            rec = dict(why=why, prog=comm, run_min=round(run / 60, 1), cpu_s=round(cpu / HZ, 1),
                       threads=threads(pid), progress=last_progress(argv, workdir),
                       cmd=' '.join(argv))
            with open(prefix + '.hang', 'a') as f:
                f.write(json.dumps(rec) + '\n')
            line = ('HANG: %s | %s | threads: %s | last output: %s | %s'
                    % (comm, why, rec['threads'], rec['progress'] or '-', rec['cmd']))
            print(line, flush=True)            # the step log
            with open(prefix + '.log', 'a') as f:
                f.write(line + '\n')
            try:
                os.kill(pid, signal.SIGTERM)
                time.sleep(10)
                os.kill(pid, signal.SIGKILL)
            except OSError:
                pass
        time.sleep(POLL)


if __name__ == '__main__':
    sys.exit(main())
