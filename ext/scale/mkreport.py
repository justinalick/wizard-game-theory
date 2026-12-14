#!/usr/bin/env python3
"""mkreport.py -- assembles REPORT.md from the text blocks below and the tables that agg.py, scaling.py, rules.py and
pimc_table.py write to out/.  usage: python3 mkreport.py"""
import os, re, sys
from report_blocks import BLOCKS
TEMPLATE = open('report_template.txt').read()
def inc(m):
    fn = m.group(1).strip()
    return open(fn).read().strip() if os.path.exists(fn) else '(missing: %s)' % fn
txt = re.sub(r'<<INCLUDE ([^>]+)>>', inc, TEMPLATE)
for k, v in BLOCKS.items(): txt = txt.replace('@@%s@@' % k, v.strip())
left = re.findall(r'@@[A-Z0-9_]+@@', txt)
if left: print('unfilled blocks:', left)
open('REPORT.md', 'w').write(txt)
print('REPORT.md written,', len(txt.split()), 'words')
