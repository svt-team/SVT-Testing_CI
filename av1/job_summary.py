#!/usr/bin/env python3
"""Job summary of the SVT-AV1 tests of one job: PASS / FAIL per test and, for a failure, why (the messages
PyFeaturesControl.py printed). Reads what av1/run_test.sh kept:
    python3 ci/av1/job_summary.py "$RUNNER_TEMP/av1_results" >> "$GITHUB_STEP_SUMMARY"
"""
import ast
import glob
import json
import os
import re
import sys

MAX_LINES = 40
ANSI = re.compile(r'\x1b\[[0-9;]*m')
WORKDIR = re.compile(r'/(?:home/gitlab-runner|Users/[^/]+)/actions-runner[^/]*/_work/[^/]+/[^/]+/')
NOISE = ("Logs were not successfully copied",)


def read_meta(path):
    m = {}
    with open(path, errors='replace') as f:
        for line in f:
            if '=' in line:
                k, v = line.rstrip('\n').split('=', 1)
                m[k] = v
    return m


def read_hangs(path):
    """Message lines for the hung encodes av1/hang_watch.py wrote to <prefix>.hang."""
    msgs = []
    if not os.path.exists(path):
        return msgs
    with open(path, errors='replace') as f:
        for line in f:
            try:
                h = json.loads(line)
            except ValueError:
                continue
            msgs += ['%s %s; ran %s min, %s s of CPU' % (h.get('prog', ''), h.get('why', ''), h.get('run_min', '?'),
                                                         h.get('cpu_s', '?')),
                     '  threads (state, wait point): %s' % (h.get('threads') or '-'),
                     '  last output: %s' % (h.get('progress') or '-'),
                     '  command: %s' % clean(h.get('cmd', ''))]
    return msgs


def clean(line):
    return WORKDIR.sub('', ANSI.sub('', line.rstrip('\n')))


def duration(m):
    try:
        s = int(m['end']) - int(m['start'])
    except (KeyError, ValueError):
        return ''
    h, r = divmod(s, 3600)
    return '%d h %02d min' % (h, r // 60) if h else '%d min %02d s' % divmod(r, 60)


def issues(lines, test=''):
    """[(reason, [message lines])] found in the output of PyFeaturesControl.py."""
    root = test.split('%s')[0]
    found = []
    i = 0
    while i < len(lines):
        l = lines[i]
        if 'Bad Decodes Found' in l:   # python2 prints it as a tuple: ('Bad Decodes Found,', [paths])
            try:
                streams = ast.literal_eval(l[l.index('['):l.rindex(']') + 1])
            except (ValueError, SyntaxError):
                streams = [l]
            streams = [s.split('bitstreams/', 1)[-1] for s in streams]
            other = [s for s in streams if root and root not in s.split('/')[0]]
            found.append(('Bad decode: %d bitstream(s) failed the decode check' % len(streams), streams))
            if other:
                found.append(('Note: %d of these bitstreams come from other tests that ran earlier in the same '
                              'runner folder (PyFeaturesControl.py checks every debug folder), not from %s'
                              % (len(other), test), []))
        elif l.startswith('R2R Found:'):
            found.append(('Run-to-run mismatch: the same encode gave different bitstreams', [l[len('R2R Found:'):].strip()]))
        elif l.startswith('Decode Mismatch Found:'):
            found.append(('Decoder md5 mismatch', [l[len('Decode Mismatch Found:'):].strip()]))
        elif l.startswith('TBR and ABR Deviation Found'):
            block = []
            i += 1
            while i < len(lines) and not lines[i].startswith('-----'):
                if lines[i].strip():
                    block.append(lines[i])
                i += 1
            found.append(('Bitrate deviation above the allowed range', block))
        elif 'PSNR_Y Average less than' in l:
            block = [l.strip()]
            i += 1
            while i < len(lines) and not lines[i].startswith('-----'):
                if lines[i].strip():
                    block.append(lines[i])
                i += 1
            found.append(('PSNR too low', block))
        elif l.startswith('FAILED:'):
            msg = l[len('FAILED:'):].strip()
            low = msg.lower()
            kind = ('Encoder crash (segmentation fault)' if 'segmentation fault' in low or 'signal 11' in low else
                    'Encoder core dumped' if 'core dumped' in low else
                    'Encoder killed by the OS' if 'killed' in low else
                    'Memory error reported by the encoder' if 'svtmalloc' in low or 'memory leak' in low else
                    'Encoder rejected an option (unprocessed token)' if 'unprocessed token' in low else
                    'Encode did not finish' if 'did not start' in low else
                    'Encoder error')
            found.append((kind, [msg]))
        elif l.startswith('Traceback (most recent call last)'):
            block = [l]
            i += 1
            while i < len(lines) and (lines[i].startswith(' ') or not block[-1].strip() or len(block) == 1):
                block.append(lines[i])
                i += 1
            if i < len(lines):
                block.append(lines[i])
            found.append(('The test script crashed (Python error)', block))
        elif l.startswith(('ERROR:', 'CRITICAL ERROR', 'WARNING: Could not find')):
            found.append(('Test setup problem' if 'clip' in l.lower() else 'Error', [l.strip()]))
        elif l.strip() == 'Test Failed':
            found.append(('No valid encode output found for the test', []))
        i += 1
    # merge the same reason
    merged, order = {}, []
    for reason, msgs in found:
        if reason not in merged:
            merged[reason] = []
            order.append(reason)
        merged[reason].extend(msgs)
    return [(r, merged[r]) for r in order]


def main():
    d = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.environ.get('RUNNER_TEMP', '/tmp'), 'av1_results')
    metas = sorted(glob.glob(os.path.join(d, '*.meta')))
    out = []
    if not metas:
        sys.stdout.buffer.write('## ❌ No SVT-AV1 test ran in this job\n\nThe job stopped before its first test (see the failed step).\n'.encode('utf-8'))
        return 0
    rows, details, version, nfail = [], [], '', 0
    for mp in metas:
        m = read_meta(mp)
        logp = mp[:-5] + '.log'
        lines = []
        if os.path.exists(logp):
            with open(logp, errors='replace') as f:
                lines = [clean(l) for l in f if not l.startswith(NOISE)]
        for l in lines:
            if not version and re.match(r'SVT-AV1 v\S+ \(', l):
                version = l.strip()
        presets = next((l.split(':', 1)[1].strip().strip('[]') for l in lines if l.startswith('Testing presets:')), '')
        label = m.get('label') or m.get('test', '?')
        build = 'Debug' if m.get('debug') == '1' else 'Release'
        rc = m.get('rc')
        expect_fail = 'FAIL' in m.get('test', '')
        if rc is None:
            res, why = '⏹️ DID NOT FINISH', [('Stopped before the end: timeout or cancelled', [x for x in lines if x.strip()][-25:])]
        elif rc == '0':
            res, why = '✅ PASS', []
        else:
            res = '❌ FAIL'
            why = issues(lines, m.get('test', ''))
            if expect_fail and not why:
                why = [('This test expects the encoder to reject the settings; it did not', [x for x in lines if x.strip()][-25:])]
            if not why:
                why = [('Exit code %s; last lines of the output' % rc, [x for x in lines if x.strip()][-25:])]
        hangs = read_hangs(mp[:-5] + '.hang')
        if hangs:
            if res == '✅ PASS':
                res, why = '❌ FAIL', []
            why = [('Encode hung: stopped by the hang detector (av1/hang_watch.py)', hangs)] + \
                  [w for w in why if not w[0].startswith(('Exit code', 'Stopped'))]
        if res != '✅ PASS':
            nfail += 1
            details.append((res, label, m, why))
        bins = m.get('bins', '')
        rows.append('| %s | %s | %s | %s | %s | %s |' % (res, label.replace('|', '/'), build, presets or '-',
                                                       bins if bins not in ('', '0') else '-', duration(m)))
    n = len(metas)
    first = read_meta(metas[0]).get('label', 'the test')
    if nfail == 0:
        head = '## ✅ PASS: ' + ('all %d tests passed' % n if n > 1 else first)
    else:
        head = '## ❌ FAIL: ' + ('%d of %d tests did not pass' % (nfail, n) if n > 1 else first)
    out.append(head)
    out.append('\n%s\n' % (version or 'SVT-AV1'))
    out.append('| Result | Test | Build | Presets | Encodes | Time |')
    out.append('|---|---|---|---|---|---|')
    out.extend(rows)
    for res, label, m, why in details:
        out.append('\n### %s: %s\n' % (res, label))
        if m.get('params'):
            out.append('Extra options: `%s`\n' % m['params'])
        for reason, msgs in why:
            n_msg = len([x for x in msgs if not x.startswith(('Bitstream name', ' '))])
            out.append('**%s**%s' % (reason, ' (%d)' % n_msg if n_msg > 1 and not reason.startswith(('Exit code', 'Stopped')) else ''))
            if msgs:
                shown = msgs[:MAX_LINES]
                out.append('```')
                out.extend(s.replace('```', "'''") for s in shown)
                if len(msgs) > len(shown):
                    out.append('... %d more lines in the job log' % (len(msgs) - len(shown)))
                out.append('```')
    sys.stdout.buffer.write(('\n'.join(out) + '\n').encode('utf-8'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
