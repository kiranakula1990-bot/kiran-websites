# -*- coding: utf-8 -*-
"""One-off, idempotent: add links to the plan-approval planner and guides from existing pages.
Byte-level edits only (keeps each file's line endings and BOM). Run from marvelconsultants/."""
import sys

MARK = b'<!-- pp-funnel -->'
CALC = b'/bbmp/building-plan-approval-fees-calculator/'

NOTE = (MARK + b'<div class="note" style="border-left-color:var(--plum)"><p style="margin:0"><strong>Work out the cost first.</strong> '
        b'Our free <a href="' + CALC + b'" data-cta="link_planner">plan approval fees calculator</a> shows who approves your site, '
        b'the steps in order, an estimate of the fees and labour cess, and what your plot allows. '
        b'On a B Khata site? Read <a href="/bbmp/building-plan-approval-b-khata/">plan approval for B Khata</a>.</p></div>\n')

GUIDE_LIS = (b'<li><a href="' + CALC + b'">Plan approval fees calculator and planner</a><span>Free tool</span></li>'
             b'<li><a href="/bbmp/building-plan-approval-b-khata/">Building plan approval for a B Khata site</a><span>Building approvals</span></li>'
             b'<li><a href="/blog/building-plan-approval-village-panchayat-karnataka/">Building plan approval in a village panchayat</a><span>Building approvals</span></li>'
             b'<li><a href="/blog/building-plan-approval-section-15-ktcp-act/">Plan approval under Section 15 of the KTCP Act</a><span>Building approvals</span></li>'
             b'<li><a href="/blog/building-plan-approval-karnataka/">Building plan approval in Karnataka</a><span>Building approvals</span></li>')

RELATED_LIS = (b'<li><a href="' + CALC + b'">Plan approval fees calculator</a></li>'
               b'<li><a href="/bbmp/building-plan-approval-b-khata/">Plan approval for B Khata</a></li>')

EDITS = [
    ('real-estate/bbmp-plan-approval/index.html', [
        (b'<h2 id="timeline">Timeline and fees</h2>', NOTE + b'<h2 id="timeline">Timeline and fees</h2>'),
        (b'<div class="box"><h3>Related</h3><ul>', b'<div class="box"><h3>Related</h3><ul>' + RELATED_LIS)]),
    ('property/build/index.html', [
        (b'<h2 id="what">What usually needs to be done</h2>', NOTE + b'<h2 id="what">What usually needs to be done</h2>'),
        (b'<h2 id="guides">Read before you start</h2>\n<ul class="guides">', b'<h2 id="guides">Read before you start</h2>\n<ul class="guides">' + GUIDE_LIS)]),
    ('real-estate/index.html', [
        (b'<h2 id="where-developers-bring-us-in">', NOTE + b'<h2 id="where-developers-bring-us-in">')]),
    ('resources/index.html', [
        (b'<h2 id="property-and-khata-guides">Property and Khata guides</h2>', b'<h2 id="property-and-khata-guides">Property and Khata guides</h2>' + MARK + b'<ul class="guides">' + GUIDE_LIS + b'</ul>')]),
    ('blog/plan-approval-consultants-bangalore-bbmp-bda-bmrda/index.html', [
        (b'<h2 id="plan-approval-consultants-what-is-the-usual-process"',
         MARK + b'<p style="border-left:4px solid #621755;background:#f4e9f1;padding:12px 16px"><strong>Estimate your fees:</strong> use our free '
         b'<a href="' + CALC + b'">building plan approval fees calculator</a> for the steps, fees and limits for your plot. '
         b'Building in a village? See <a href="/blog/building-plan-approval-village-panchayat-karnataka/">panchayat plan approval</a>.</p>\n'
         b'<h2 id="plan-approval-consultants-what-is-the-usual-process"')]),
    ('bbmp/b-khata-to-a-khata-conversion/index.html', [
        (b'<h2>Frequently Asked Questions',
         MARK + b'<p><strong>Planning to build after conversion?</strong> A B Khata site cannot get plan sanction until it is converted. '
         b'Read <a href="/bbmp/building-plan-approval-b-khata/">building plan approval for B Khata sites</a> or estimate the costs with our '
         b'<a href="' + CALC + b'?khata=b&amp;where=gba">plan approval fees calculator</a>.</p>\n<h2>Frequently Asked Questions')]),
]

for path, reps in EDITS:
    data = open(path, 'rb').read()
    if MARK in data:
        print('skip (done)', path)
        continue
    for old, new in reps:
        n = data.count(old)
        if n != 1:
            sys.exit('anchor count %d in %s: %r' % (n, path, old[:60]))
        data = data.replace(old, new)
    open(path, 'wb').write(data)
    print('linked', path)
