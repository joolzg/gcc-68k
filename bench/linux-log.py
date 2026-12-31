#!/usr/bin/env python3
"""Compare two logs of bench/linux.sh, without addresses, sizes and times.

    bench/linux-log.py <boot.log of the new compiler> <boot.log of the old one> [lines to show]
"""
import re, sys, difflib

def load(name):
    lines = []; on = False
    for l in open(name, errors='replace'):
        if 'Linux version' in l: on = True; continue
        if not on or l.startswith(('WARN : ', 'INFO :')): continue
        l = re.sub(r'\b0x[0-9a-f]+\b|\b[0-9a-f]{6,8}\b', 'ADR', l.rstrip())
        l = re.sub(r'runtime: [\d.N]+s|[\d.]+s elapsed|kunit_try_catch/\d+|PID: \d+|BogoMIPS.*|[\d.]+ BogoMIPS.*', 'N', l)
        l = re.sub(r'\d+ (cycles|ns|nsecs|us|ms|KB|kB|MB|K\b)', r'N \1', l)
        l = re.sub(r'(:\s+)\d{4,}', r'\1N', l); l = re.sub(r'\d+K', 'N', l)
        if not re.fullmatch(r'\s*(\[<ADR>\].*)?', l) and 'should be marked slow' not in l: lines.append(l)
    return lines

a, b = load(sys.argv[1]), load(sys.argv[2])
d = [l for l in difflib.unified_diff(b, a, 'old', 'new', lineterm='', n=0) if not l.startswith('@@')]
print(f'{len(a)} and {len(b)} lines, {max(0, len(d) - 2)} different')
print('\n'.join(l[:170] for l in d[:int(sys.argv[3]) if len(sys.argv) > 3 else 60]))
sys.exit(len(d) > 0)
