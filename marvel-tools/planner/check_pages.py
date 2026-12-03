# -*- coding: utf-8 -*-
"""Checks for the planner pages: JSON-LD parses, internal links resolve, no mojibake, tags balanced. Run from marvelconsultants/."""
import io
import json
import os
import re
import sys
from html.parser import HTMLParser

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
FILES = [
    'bbmp/building-plan-approval-fees-calculator/index.html', 'bbmp/building-plan-approval-b-khata/index.html',
    'blog/building-plan-approval-village-panchayat-karnataka/index.html', 'blog/building-plan-approval-section-15-ktcp-act/index.html',
    'blog/building-plan-approval-karnataka/index.html', 'real-estate/bbmp-plan-approval/index.html', 'property/build/index.html',
    'real-estate/index.html', 'resources/index.html', 'blog/plan-approval-consultants-bangalore-bbmp-bda-bmrda/index.html',
    'bbmp/b-khata-to-a-khata-conversion/index.html']
MOJI = [b'\xc3\x83', b'\xc3\xa2\xe2\x82\xac', b'\xc3\x82\xc2', b'\xef\xbf\xbd']
VOID = {'meta', 'link', 'img', 'br', 'hr', 'input', 'source', 'wbr', 'area', 'col', 'base', 'embed', 'track', 'param'}


WORKER = open('_worker.js', encoding='utf-8').read()  # redirects handled by the worker count as resolving


def resolves(href):
    p = href.split('#')[0].split('?')[0]
    if "'%s':" % p in WORKER:
        return True
    if not p or not p.startswith('/') or p.startswith('//'):
        return True
    local = p.lstrip('/')
    if p.endswith('/'):
        return os.path.exists(os.path.join(local, 'index.html')) or local == ''
    return os.path.exists(local)


class Bal(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack, self.errs = [], []

    def handle_starttag(self, tag, a):
        if tag not in VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if tag in self.stack:
            while self.stack and self.stack[-1] != tag:
                self.errs.append('unclosed <%s> before </%s>' % (self.stack.pop(), tag))
            self.stack.pop()
        else:
            self.errs.append('stray </%s>' % tag)


bad = 0
for f in FILES:
    raw = open(f, 'rb').read()
    t = raw.decode('utf-8-sig')
    issues = []
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', t, re.S):
        try:
            json.loads(m.group(1))
        except Exception as e:
            issues.append('JSON-LD: %s' % e)
    for h in re.findall(r'href="([^"]+)"', t):
        if not resolves(h.replace('&amp;', '&')):
            issues.append('broken link %s' % h)
    for mj in MOJI:
        if mj in raw:
            issues.append('mojibake bytes %r x%d' % (mj, raw.count(mj)))
    new = 'building-plan-approval' in f
    if new:
        b = Bal()
        b.feed(t)
        issues += b.errs[:5] + (['unclosed at end: %s' % b.stack] if b.stack else [])
        if re.search(rb'[\x80-\xff]', raw):
            issues.append('non-ASCII bytes in generated HTML')
    print(('OK  ' if not issues else 'FAIL') + ' ' + f)
    for i in sorted(set(issues))[:12]:
        print('     -', i)
    bad += bool(issues)
sys.exit(1 if bad else 0)
