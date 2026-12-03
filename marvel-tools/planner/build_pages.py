# -*- coding: utf-8 -*-
"""Build the plan-approval planner page and the plan-approval Q&A guides (Marvel Consultants v2 shell).

Run from the marvelconsultants/ folder:  python tools/planner/build_pages.py
Shell (top bar, header, footer, tracking) is copied from real-estate/bbmp-plan-approval/index.html so the
pages always match the live v2 site. Content is in content.py next to this file. Output: HTML with
non-ASCII characters entity-encoded, plus an index.md mirror for each page.
"""
import html as H
import io
import json
import os
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.abspath(os.path.join(HERE, '..', '..', 'marvelconsultants'))  # scripts live outside the public site folder
sys.path.insert(0, HERE)
import content as C  # noqa: E402

BASE = 'https://www.marvelconsultants.co.in'
TEMPLATE = os.path.join(SITE, 'real-estate', 'bbmp-plan-approval', 'index.html')


def read_template():
    t = open(TEMPLATE, 'rb').read().decode('utf-8')
    head_common = t[t.index('<link rel="icon"'):t.index('<script type="application/ld+json">')]
    org = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', t, re.S).group(1))['@graph']
    org = [g for g in org if g.get('@id', '').endswith('#organization') or g.get('@id', '').endswith('#website')]
    body_top = t[t.index('<body>'):t.index('</header>') + len('</header>')]
    tail = t[t.index('<section class="cta-band">'):]
    return head_common, org, body_top, tail


def ent(s):
    """Entity-encode every non-ASCII character (site rule: ASCII-safe HTML)."""
    return s.encode('ascii', 'xmlcharrefreplace').decode('ascii')


def faq_html(faqs):
    out = ['<h2 id="faq">Frequently asked questions</h2><div class="faq">']
    for q, a in faqs:
        out.append('<details><summary>%s</summary><div class="a"><p>%s</p></div></details>' % (q, a))
    out.append('</div>')
    return ''.join(out)


def strip(s):
    return re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', '', s))).strip()


def ld(page, org):
    url = BASE + page['path']
    graph = list(org)
    graph.append({'@type': 'WebPage', '@id': url + '#webpage', 'url': url, 'name': page['h1'],
                  'description': page['desc'], 'isPartOf': {'@id': BASE + '/#website'},
                  'about': {'@id': BASE + '/#organization'}, 'dateModified': C.TODAY, 'inLanguage': 'en-IN'})
    crumbs = [('Home', BASE + '/')] + [(n, BASE + p) for n, p in page['crumbs']] + [(page['crumb'], url)]
    graph.append({'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate(crumbs)]})
    if page.get('kind') == 'article':
        graph.append({'@type': 'Article', '@id': url + '#article', 'headline': page['h1'], 'description': page['desc'],
                      'datePublished': C.TODAY, 'dateModified': C.TODAY, 'inLanguage': 'en-IN',
                      'author': {'@id': BASE + '/#organization'}, 'publisher': {'@id': BASE + '/#organization'},
                      'mainEntityOfPage': {'@id': url + '#webpage'}, 'image': BASE + '/assets/image/bbmp.jpg'})
    if page.get('app'):
        graph.append({'@type': 'WebApplication', '@id': url + '#app', 'name': page['app'], 'url': url + '#planner',
                      'applicationCategory': 'UtilitiesApplication', 'operatingSystem': 'Any (web browser)',
                      'isAccessibleForFree': True, 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'INR'},
                      'provider': {'@id': BASE + '/#organization'}, 'description': page['desc']})
    if page.get('howto'):
        name, steps = page['howto']
        graph.append({'@type': 'HowTo', 'name': name, 'step': [
            {'@type': 'HowToStep', 'position': i + 1, 'name': strip(n), 'text': strip(t)} for i, (n, t) in enumerate(steps)]})
    if page.get('faqs'):
        graph.append({'@type': 'FAQPage', '@id': url + '#faq', 'mainEntity': [
            {'@type': 'Question', 'name': strip(q), 'acceptedAnswer': {'@type': 'Answer', 'text': strip(a)}} for q, a in page['faqs']]})
    return '<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False) + '</script>'


def head(page, head_common, org):
    url = BASE + page['path']
    t, d = page['title'], page['desc']
    extra = '<link rel="stylesheet" href="/assets/css/plan-planner.css">\n'
    return ('<!DOCTYPE html>\n<html lang="en-IN">\n<head>\n<meta charset="UTF-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            '<title>%s</title>\n<meta name="description" content="%s">\n'
            '<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">\n'
            '<link rel="canonical" href="%s">\n'
            '<link rel="alternate" type="text/markdown" href="%sindex.md" title="Markdown version for agents">\n'
            '<meta property="og:type" content="%s">\n<meta property="og:site_name" content="Marvel Consultants">\n'
            '<meta property="og:url" content="%s">\n<meta property="og:title" content="%s">\n'
            '<meta property="og:description" content="%s">\n'
            '<meta property="og:image" content="https://www.marvelconsultants.co.in/assets/image/bbmp.jpg">\n'
            '<meta property="og:locale" content="en_IN">\n<meta name="twitter:card" content="summary_large_image">\n'
            '<meta name="twitter:title" content="%s">\n<meta name="twitter:description" content="%s">\n'
            % (H.escape(t), H.escape(d), url, url, 'article' if page.get('kind') == 'article' else 'website',
               url, H.escape(t), H.escape(d), H.escape(t), H.escape(d))
            + head_common + extra + ld(page, org) + '\n</head>\n')


def aside(page):
    toc = ''.join('<li><a href="#%s">%s</a></li>' % (i, n) for i, n in page['toc'])
    rel = ''.join('<li><a href="%s">%s</a></li>' % (u, n) for n, u in page['related'])
    return ('<aside class="aside"><div class="sticky-aside">\n'
            '  <div class="box cta-card"><h3>Ask about your site</h3><p>Tell us the location and what you plan to build. '
            'We say whether sanction is achievable before you pay for drawings.</p>'
            '<a class="tel" href="tel:+919187598642" data-cta="aside_call">+91 91875 98642</a>'
            '<a class="btn btn-primary" href="/bbmp/building-plan-approval-fees-calculator/#planner" data-cta="aside_planner">Use the planner</a>'
            '<a class="btn btn-wa" href="%s" target="_blank" rel="noopener" data-cta="aside_whatsapp">WhatsApp us</a></div>\n'
            '  <div class="box"><h3>On this page</h3><ul>%s</ul></div>\n'
            '  <div class="box"><h3>Related</h3><ul>%s</ul></div>\n'
            '</div></aside></div>\n') % (C.wa(page['wa']), toc, rel)


def page_html(page, parts):
    head_common, org, body_top, tail = parts
    crumbs = ''.join('<li><a href="%s">%s</a></li>' % (p, n) for n, p in page['crumbs'])
    out = head(page, head_common, org) + body_top + '\n'
    out += ('<nav class="crumbs wrap" aria-label="Breadcrumb"><ol><li><a href="/">Home</a></li>%s'
            '<li aria-current="page">%s</li></ol></nav>\n') % (crumbs, page['crumb'])
    out += ('<section class="page-head"><div class="wrap"><div><p class="eyebrow">%s</p><h1>%s</h1>'
            '<p class="lede">%s</p>%s</div></div></section>\n') % (page['eyebrow'], page['h1'], page['lede'], page.get('head_actions', ''))
    if page.get('top'):
        out += page['top'] + '\n'
    out += '<div class="wrap layout"><main class="prose">' + '<p class="meta-line">Last reviewed %s &middot; Bengaluru, Karnataka</p>' % C.TODAY
    out += page['body'] + faq_html(page['faqs']) + C.SOURCES_HTML(page['sources']) + C.DISCLAIMER + '</main>\n'
    out += aside(page)
    out += tail.replace('</body>', page.get('scripts', '') + '</body>')
    return ent(out)


def md(page):
    """Markdown mirror built from the same content."""
    url = BASE + page['path']
    body = page['md_top'] + page['body'] + faq_html(page['faqs']) + C.SOURCES_HTML(page['sources'])
    b = body
    b = re.sub(r'<details>.*?<summary>(.*?)</summary>\s*<div class="a">(.*?)</div></details>', lambda m: '\n### ' + strip(m.group(1)) + '\n\n' + m.group(2) + '\n', b, flags=re.S)
    b = re.sub(r'<tr>(.*?)</tr>', lambda m: '\n- ' + ' | '.join(strip(c) for c in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>', m.group(1), re.S)), b, flags=re.S)
    b = re.sub(r'<h2[^>]*>(.*?)</h2>', lambda m: '\n\n## ' + strip(m.group(1)) + '\n\n', b, flags=re.S)
    b = re.sub(r'<h3[^>]*>(.*?)</h3>', lambda m: '\n\n### ' + strip(m.group(1)) + '\n\n', b, flags=re.S)
    b = re.sub(r'<li[^>]*>(.*?)</li>', lambda m: '\n- ' + m.group(1), b, flags=re.S)
    b = re.sub(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', lambda m: '[%s](%s)' % (strip(m.group(2)), (BASE + m.group(1)) if m.group(1).startswith('/') else m.group(1)), b, flags=re.S)
    b = re.sub(r'<(strong|b)>(.*?)</\1>', r'**\2**', b, flags=re.S)
    b = re.sub(r'</p>|<br\s*/?>', '\n\n', b)
    b = re.sub(r'<[^>]+>', '', b)
    b = H.unescape(b)
    b = re.sub(r'[ \t]+', ' ', b)
    b = re.sub(r'\n[ \t]+', '\n', b)
    b = re.sub(r'\n{3,}', '\n\n', b).strip()
    hdr = '# %s\n\n> %s\n\nSource: %s  ·  Organisation: Marvel Consultants, Bengaluru  ·  Phone: +91 91875 98642  ·  WhatsApp: https://wa.me/919187598642  ·  Last reviewed: %s\n\n' % (strip(page['h1']), page['desc'], url, C.TODAY)
    return hdr + strip(page['lede']) + '\n\n' + b + '\n'


def main():
    parts = read_template()
    for page in C.PAGES:
        folder = os.path.join(SITE, page['path'].strip('/').replace('/', os.sep))
        os.makedirs(folder, exist_ok=True)
        html = page_html(page, parts)
        html = html.replace('href="/about.html"', 'href="/about/"').replace('href="/contact.html"', 'href="/contact/"')  # canonical URLs, no 301 hop
        with open(os.path.join(folder, 'index.html'), 'wb') as f:
            f.write(html.encode('ascii'))
        with open(os.path.join(folder, 'index.md'), 'wb') as f:
            f.write(md(page).encode('utf-8'))
        print('built', page['path'])


if __name__ == '__main__':
    main()
