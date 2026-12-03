# -*- coding: utf-8 -*-
"""Idempotent: list the planner pages in sitemap.xml, llms.txt and llms-full.txt. Run after build_pages.py,
from marvelconsultants/."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import content as C  # noqa: E402

BASE = 'https://www.marvelconsultants.co.in'
MARK = 'pp-planner'

# sitemap
sm = open('sitemap.xml', 'rb').read().decode('ascii')
if MARK not in sm:
    add = '<!-- %s -->\n' % MARK
    for p in C.PAGES:
        pr = '0.9' if p.get('kind') == 'tool' else '0.8'
        add += '  <url>\n    <loc>%s%s</loc>\n    <lastmod>%s</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>%s</priority>\n  </url>\n' % (BASE, p['path'], C.TODAY, pr)
    sm = sm.replace('</urlset>', add + '</urlset>')
    open('sitemap.xml', 'wb').write(sm.encode('ascii'))
    print('sitemap: added', len(C.PAGES))

# llms.txt: after the "## Services" heading
ll = open('llms.txt', 'rb').read().decode('utf-8')
if BASE + C.PAGES[0]['path'] + 'index.md' not in ll:
    import html
    import re
    lines = ''.join('- [%s](%s%sindex.md): %s\n' % (html.unescape(re.sub(r'<[^>]+>', '', p['h1'])), BASE, p['path'], p['desc']) for p in C.PAGES)
    head = '## Services\n'
    assert ll.count(head) == 1
    ll = ll.replace(head, head + lines, 1)
    open('llms.txt', 'wb').write(ll.encode('utf-8'))
    print('llms.txt: added', len(C.PAGES))

# llms-full.txt: append each page's markdown mirror
lf = open('llms-full.txt', 'rb').read().decode('utf-8')
if C.PAGES[0]['path'] + 'index.md' not in lf and 'building-plan-approval-fees-calculator/' not in lf:
    footer = ('\n---\nContact: Sanjay +91 91875 98642 · Kiran +91 96635 38037 · info@marvelconsultants.co.in · 17/3, Community Hall Road, '
              'Ashokapuram, Yeshwanthpur Industrial Suburb, Bengaluru 560022\nDisclaimer: Marvel Consultants is a private firm, not a government body. '
              'Approvals rest with the authorities; government fees are separate from professional fees.\n\n')
    out = lf.rstrip('\n') + '\n\n'
    for p in C.PAGES:
        md = open(os.path.join(p['path'].strip('/'), 'index.md'), 'rb').read().decode('utf-8')
        out += '\n---\n\n' + md.rstrip('\n') + '\n' + footer
    open('llms-full.txt', 'wb').write(out.encode('utf-8'))
    print('llms-full.txt: appended', len(C.PAGES))
