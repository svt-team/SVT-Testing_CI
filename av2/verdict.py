#!/usr/bin/env python3
"""Headline of an SVT-AV2 test job summary: PASS, or FAIL with how many cases did not pass.
    python3 av2/verdict.py summary.csv "<what>"
"""
import csv
import sys

rows = list(csv.DictReader(open(sys.argv[1])))
bad = [r for r in rows if r['status'] != 'PASS']
if bad:
    line = '## \u274c FAIL: %d of %d cases did not pass (%s)' % (len(bad), len(rows), sys.argv[2])
else:
    line = '## \u2705 PASS: all %d cases passed (%s)' % (len(rows), sys.argv[2])
sys.stdout.buffer.write((line + '\n').encode('utf-8'))
