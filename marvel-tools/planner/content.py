# -*- coding: utf-8 -*-
"""Content for the plan-approval planner page and guides. Numbers mirror /assets/js/plan-rates.js:
if you change a rate there, change it here too and re-run build_pages.py."""
from urllib.parse import quote

TODAY = '2026-12-03'
CHECKED = '3 December 2026'

# ---- rules mirrored from plan-rates.js ----
GV_FLOOR_SQM = 50000
GBA = [('Inspection fee', 0.009, 0.014, 'At sanction'),
       ('Basic amenities and environmental impact fee', 0.10, 0.25, 'At sanction (covers the 5-year licence period)'),
       ('Plinth certificate fee', 0.11, 0.18, 'Later, when the plinth is certified')]
CESS_PCT = 1
COST_SQFT = 2000
BKHATA_PCT = 5
SQFT_TO_SQM = 0.09290304
FT_TO_M = 0.3048


def inr(n):
    n = int(round(n))
    s = str(n)
    if len(s) <= 3:
        return '₹' + s
    last3, rest = s[-3:], s[:-3]
    groups = []
    while len(rest) > 2:
        groups.insert(0, rest[-2:])
        rest = rest[:-2]
    if rest:
        groups.insert(0, rest)
    return '₹' + ','.join(groups + [last3])


def setbacks(plot_sqm, w_m, d_m):
    if plot_sqm <= 60:
        return 0.75, 0, 0.6, True
    if plot_sqm <= 150:
        return 0.9, 0.7, 0.7, True
    if plot_sqm <= 250:
        return 1.0, 0.8, 0.8, False
    if plot_sqm <= 4000:
        return 0.12 * d_m, 0.08 * d_m, 0.08 * w_m, False
    return 5, 5, 5, False


def footprint_sqft(w, d):
    plot_sqm = w * d * SQFT_TO_SQM
    wm, dm = w * FT_TO_M, d * FT_TO_M
    f, r, s, one = setbacks(plot_sqm, wm, dm)
    fp = max(0, wm - (s if one else 2 * s)) * max(0, dm - f - r)
    cov = 0.75 if plot_sqm <= 360 else 0.65 if plot_sqm <= 1000 else 0.60 if plot_sqm <= 2000 else 0.55
    fp = min(fp, plot_sqm * cov)
    fp = min(fp * 3, plot_sqm * 1.75) / 3  # keep a G+2 plan within FAR 1.75
    return fp / SQFT_TO_SQM, (f, r, s)


def gba_fees(bua_sqft, gv_sqm=GV_FLOOR_SQM, nonres=False):
    sqm = bua_sqft * SQFT_TO_SQM
    basis = max(gv_sqm, GV_FLOOR_SQM)
    return [(n, (nr if nonres else r), (nr if nonres else r) / 100 * basis * sqm, w) for n, r, nr, w in GBA]


def wa(text):
    return 'https://wa.me/919187598642?text=' + quote('Hi Marvel Consultants, ' + text, safe='')


EX_BUA = 2100  # 30 x 40 plot at FAR 1.75
EX = gba_fees(EX_BUA)
EX_NOTIFIED = sum(a for _, _, a, _ in EX)
EX_CESS = CESS_PCT / 100 * EX_BUA * COST_SQFT


def plot_rows():
    rows = []
    for w, d in [(20, 30), (30, 40), (30, 50), (40, 60), (50, 80)]:
        fp, _ = footprint_sqft(w, d)
        bua = round(fp * 3 / 50) * 50
        notified = sum(a for _, _, a, _ in gba_fees(bua))
        cess = CESS_PCT / 100 * bua * COST_SQFT
        rows.append('<tr><td>%d × %d ft (%s sq ft)</td><td>about %s sq ft</td><td>%s</td><td>%s</td><td><strong>%s</strong></td></tr>'
                    % (w, d, format(w * d, ','), format(bua, ','), inr(notified), inr(cess), inr(notified + cess)))
    return ''.join(rows)


def setback_rows():
    return ('<tr><td>Up to 60 sq m (about 645 sq ft)</td><td>0.75 m</td><td>none</td><td>0.60 m, one side</td></tr>'
            '<tr><td>60 to 150 sq m (about 645 to 1,615 sq ft)</td><td>0.90 m</td><td>0.70 m</td><td>0.70 m, one side</td></tr>'
            '<tr><td>150 to 250 sq m (about 1,615 to 2,690 sq ft)</td><td>1.0 m</td><td>0.80 m</td><td>0.80 m, both sides</td></tr>'
            '<tr><td>250 to 4,000 sq m</td><td>12% of plot depth</td><td>8% of plot depth</td><td>8% of plot width</td></tr>'
            '<tr><td>Above 4,000 sq m</td><td>5 m</td><td>5 m</td><td>5 m</td></tr>')


# ---------- sources ----------
SRC = {
    'gbaFee': ('GBA notification on building approval fees under the GBA Act, as reported by NewsFirst Prime, 28 July 2026', 'https://newsfirstprime.com/bengaluru/greater-bengaluru-authority-notifies-fresh-fee-structure-for-building-plan-approvals-under-gba-act-12204405'),
    'bocw': ('Building and Other Construction Workers Welfare Cess Act, 1996 (India Code)', 'https://www.indiacode.nic.in/handle/123456789/1880'),
    'btoa': ('GBA B to A Khata portal: 2% up to 23 Aug 2026, 5% from 24 Aug 2026 (checked 3 Dec 2026)', 'https://bbmp.karnataka.gov.in/BtoAKhata/'),
    'rmp': ('RMP-2015 Zoning Regulations, Amendment 2025, Table 8 setbacks (in force 5 Jan 2026), summary by Eco Space Realtors', 'https://esrs.in/blog/karnataka-setback-rules-2026-complete-guide-for-bengaluru-greater-bengaluru'),
    'rmp2015': ('BDA Zoning Regulations, Revised Master Plan 2015 (Tables 8 to 14)', 'https://data-opencity.sgp1.cdn.digitaloceanspaces.com/Documents/DocumentCloud/bda-zoning-regulations-rmp2015.pdf'),
    'six': ('Deccan Herald, 7 Jan 2026: Karnataka eases norms, up to 6 flats allowed on 60x40 sites', 'https://www.deccanherald.com/india/karnataka/karnataka-govt-eases-norms-up-to-6-flats-allowed-on-60x40-sites-3853685'),
    'prem': ('Deccan Herald, Dec 2025: premium FAR now open in GBA', 'https://www.deccanherald.com/india/karnataka/bengaluru/premium-far-now-open-gba-eyes-rs-2-000-cr-annual-revenue-3822532'),
    'kgspr': ('Karnataka Gram Swaraj and Panchayat Raj Act, 1993 (India Code)', 'https://www.indiacode.nic.in/bitstream/123456789/7595/1/14_of_1993_Eng.pdf'),
    'gprules': ('Karnataka Panchayat Raj (Grama Panchayats Control Over Erection of Buildings) Rules, 1994', 'https://www.courtkutchehry.com/bare-acts/karnataka-panchayat-raj-grama-panchayats-control-over-erection-of-buildings-rules-1994'),
    'oc': ('Deccan Herald: no OC needed for buildings on plots of up to 1,200 sq ft', 'https://www.deccanherald.com/india/karnataka/bengaluru/it-s-official-no-oc-needed-for-buildings-on-plots-of-up-to-1-200-sqft-3720236'),
    'nn': ('Deccan Herald: Nambike Nakshe rolled out across the city', 'https://www.deccanherald.com/india/karnataka/bengaluru/nambike-nakshe-rolled-out-across-city-3174333'),
    'ktcp15': ('Karnataka Town and Country Planning Act, 1961, Section 15 (Indian Kanoon)', 'https://indiankanoon.org/doc/126924414/'),
    'ktcp': ('Karnataka Town and Country Planning Act, 1961 (India Code)', 'https://www.indiacode.nic.in/handle/123456789/7905'),
    'auto': ('Deccan Herald, 7 Feb 2026: Karnataka removes land conversion requirement in GBA', 'https://www.deccanherald.com/india/karnataka/bengaluru/karnataka-removes-land-conversion-requirement-in-gba-3890475'),
    'bnc': ('Bengaluru North City Corporation building licence GBA/BNCC/Addl.CTP/0015/25-26 (Jan 2026), published by the developer', 'https://d1zk2x7mtoyb2b.cloudfront.net/ProjectImages/679-sumadhura-solea/developmentRights.pdf'),
    'bkplan': ('Deccan Herald explainer: B Khata to A Khata conversion scheme in Bengaluru', 'https://www.deccanherald.com/india/karnataka/bengaluru/explained-b-khata-to-a-khata-conversion-scheme-in-bengaluru-3767337'),
}


def SOURCES_HTML(keys):
    items = ''.join('<li><a href="%s" target="_blank" rel="noopener">%s</a></li>' % (SRC[k][1], SRC[k][0]) for k in keys)
    return '<h2 id="sources">Sources we used</h2><p>Checked on %s. Rules and fees change; the authority’s own notice decides.</p><ul class="sources">%s</ul>' % (CHECKED, items)


DISCLAIMER = ('<p class="fineprint">This page is general information, not legal advice or an approval decision. Marvel Consultants is a private firm '
              'and is not part of the GBA, BDA, BMRDA, any panchayat or any government body. Fee estimates are worked out from published rules and '
              'your own inputs; the authority’s demand notice is final. Where a matter needs a legal opinion or court representation, that work is '
              'done by enrolled advocates / associated legal counsel.</p>')


def entry(preset, title, text, label='Open the planner'):
    return ('<div class="pp-entry"><p><strong>%s</strong>%s</p>'
            '<a class="btn btn-primary" href="/bbmp/building-plan-approval-fees-calculator/%s#planner" data-cta="entry_planner">%s</a></div>') % (title, text, preset, label)


def cta_group(n, wa_text, form_label='Ask Marvel about your site'):
    return ('<div class="cta-group" data-cta-block="%d"><a class="btn btn-primary" href="/contact/#problem" data-cta="click_form" data-cta-block="%d">%s</a>'
            '<a class="btn btn-wa" href="%s" target="_blank" rel="noopener" data-cta="click_whatsapp" data-cta-block="%d">WhatsApp us</a>'
            '<a class="btn btn-call" href="tel:+919187598642" data-cta="click_call" data-cta-block="%d">Call +91 91875 98642</a></div>') % (n, n, form_label, wa(wa_text), n, n)


# ---------- the planner (tool) ----------
def opt(name, value, title, sub=''):
    return ('<label class="pp-opt"><input type="radio" name="%s" value="%s"><span><span class="t">%s</span>%s</span></label>'
            % (name, value, title, '<span class="s">%s</span>' % sub if sub else ''))


PLANNER = (
    '<section class="pp wrap" id="planner" aria-labelledby="pp-title">'
    '<h2 id="pp-title" class="sr">Plan approval planner</h2>'
    '<div class="pp-grid"><div>'
    '<ol class="pp-progress" aria-label="Planner progress">'
    '<li><button type="button">Building</button></li><li><button type="button">Location</button></li>'
    '<li><button type="button">Record</button></li><li><button type="button">Site</button></li><li><button type="button">Your plan</button></li></ol>'
    '<form class="pp-form" novalidate>'
    '<fieldset class="pp-q"><legend>What are you planning to build?</legend>'
    '<p class="pp-help">This decides the fee rates and the rules that apply.</p><div class="pp-opts">'
    + opt('build', 'house', 'A house for my family', 'Independent house for own use')
    + opt('build', 'rental', 'A house with rental floors', 'Two or more homes in one building')
    + opt('build', 'commercial', 'Shops, office or mixed use', 'Any non-residential use')
    + opt('build', 'extension', 'An extra floor or extension', 'On an existing building')
    + '</div><p class="pp-err" hidden>Choose one option to continue.</p></fieldset>'
    '<fieldset class="pp-q"><legend>Where is the site?</legend>'
    '<p class="pp-help">The authority depends on the survey number, not the locality name. Pick the closest; choose “Not sure” if you don’t know.</p><div class="pp-opts">'
    + opt('where', 'gba', 'Bengaluru city (GBA, formerly BBMP)', 'Within the five city corporations')
    + opt('where', 'bda', 'A BDA layout or BDA area', 'Including layouts outside GBA limits')
    + opt('where', 'bmrda', 'Around Bengaluru (BMRDA area)', 'Anekal, Hoskote, Nelamangala, Magadi, Kanakapura and others')
    + opt('where', 'panchayat', 'A village panchayat', 'Gram panchayat limits anywhere in Karnataka')
    + opt('where', 'city', 'Another city or town in Karnataka', 'City corporation or municipality')
    + opt('where', 'unsure', 'Not sure', 'We work it out from the survey number')
    + '</div><p class="pp-err" hidden>Choose one option to continue.</p></fieldset>'
    '<fieldset class="pp-q"><legend>What property record does the site have?</legend>'
    '<p class="pp-help">Plan sanction depends on the record more than on the drawing.</p><div class="pp-opts">'
    + opt('khata', 'a', 'A Khata or e-Khata (A)', 'Regular record with the city corporation')
    + opt('khata', 'b', 'B Khata', 'Record for sites in unapproved layouts or with violations')
    + opt('khata', 'eswathu', 'e-Swathu (panchayat)', 'Form 9 or Form 11 from the gram panchayat')
    + opt('khata', 'unsure', 'Not sure', 'We can check from your documents')
    + '</div><p class="pp-err" hidden>Choose one option to continue.</p></fieldset>'
    '<fieldset class="pp-q"><legend>Tell us about the site</legend>'
    '<p class="pp-help">Width is the side facing the road. Leave the optional boxes empty if you don’t know them.</p>'
    '<div class="pp-fields">'
    '<div class="full"><span class="pp-plots" aria-label="Common plot sizes">'
    '<button type="button" data-plot="20x30">20 × 30</button><button type="button" data-plot="30x40">30 × 40</button>'
    '<button type="button" data-plot="30x50">30 × 50</button><button type="button" data-plot="40x60">40 × 60</button>'
    '<button type="button" data-plot="50x80">50 × 80</button></span></div>'
    '<div><label for="pp-w">Plot width (ft)</label><input id="pp-w" name="width" type="number" inputmode="decimal" min="5" max="1000" step="0.5" required></div>'
    '<div><label for="pp-d">Plot depth (ft)</label><input id="pp-d" name="depth" type="number" inputmode="decimal" min="5" max="1000" step="0.5" required></div>'
    '<div><label for="pp-road">Road in front</label><select id="pp-road" name="road" required><option value="">Choose road width</option>'
    '<option value="lt9">Under 9 m (under 30 ft)</option><option value="9to12">9 to 12 m (30 to 40 ft)</option>'
    '<option value="12to18">12 to 18 m (40 to 60 ft)</option><option value="gt18">Over 18 m (over 60 ft)</option></select></div>'
    '<div><label for="pp-fl">Floors</label><select id="pp-fl" name="floors" required><option value="">Choose floors</option>'
    '<option value="g1">Ground + 1</option><option value="g2">Ground + 2</option><option value="s3">Stilt + 3</option>'
    '<option value="g3">Ground + 3</option><option value="g4">Ground + 4 or more</option></select></div>'
    '<div><label for="pp-bua">Total built-up area (sq ft) <span class="opt">(optional)</span></label><input id="pp-bua" name="bua" type="number" inputmode="numeric" min="100" step="10"><span class="hint">Empty means we estimate it from your plot and floors.</span></div>'
    '<div><label for="pp-gv">Guidance value (₹ per sq ft) <span class="opt">(optional)</span></label><input id="pp-gv" name="gv" type="number" inputmode="numeric" min="100" step="50"><span class="hint">From the Kaveri portal or your sale deed.</span></div>'
    '<div><label for="pp-cost">Construction cost (₹ per sq ft)</label><input id="pp-cost" name="cost" type="number" inputmode="numeric" min="500" step="50" value="2000"><span class="hint">Used for labour cess only.</span></div>'
    '</div><p class="pp-err" hidden>Add plot width, depth, road width and floors to continue.</p></fieldset>'
    '<div class="pp-nav"><button type="button" class="btn btn-outline" data-pp="back" hidden>Back</button>'
    '<button type="button" class="btn btn-primary" data-pp="next">Next question</button></div>'
    '<noscript><p class="note">The planner needs JavaScript. The fee rules, setbacks and steps are all written out on this page below, or call +91 91875 98642.</p></noscript>'
    '</form></div>'
    '<aside class="pp-file" aria-labelledby="pp-file-h"><h3 id="pp-file-h">Your site</h3>'
    '<p class="pp-file-sub">Drawn to scale as you answer. Road at the bottom.</p>'
    '<svg class="pp-sketch" role="img" viewBox="0 0 300 220" aria-label="Site sketch"><text x="50%" y="50%" text-anchor="middle" class="pp-sk-hint">Enter plot size to draw your site</text></svg>'
    '<ul class="pp-legend"><li><i></i>Plot boundary</li><li><i class="ls"></i>Setback (keep open)</li><li><i class="lb"></i>Where you can build</li></ul>'
    '<dl class="pp-file-dl"></dl></aside>'
    '</div>'
    '<div class="pp-result" hidden aria-live="polite"></div>'
    '</section>'
)

SCRIPTS = '<script src="/assets/js/plan-rates.js" defer></script><script src="/assets/js/plan-planner.js" defer></script>\n'

STEPS_GBA = [
    ('Check what the site allows', 'Confirm the e-Khata (ePID, required since July 2025), tax status, road width, zoning, setbacks and floor area for your plot before paying for drawings.'),
    ('Get drawings from a registered architect or engineer', 'Drawings must keep the setbacks and height limits for your plot size and road width.'),
    ('Apply online', 'Use the GBA online building plan approval system. Homes on plots up to 4,000 sq ft can use the automated Nambike Nakshe route through an empanelled architect.'),
    ('Pay the demand notice and labour cess', 'The demand notice lists the fees. Labour welfare cess of 1% of construction cost is paid separately.'),
    ('Receive the building licence', 'The sanction (building licence) is valid for five years.'),
    ('Build to the sanctioned plan and get the plinth certified', 'Deviations beyond the permitted limit can block the occupancy certificate.'),
    ('Get the occupancy certificate, unless exempt', 'Ground + 2 or stilt + 3 homes on plots up to 1,200 sq ft are exempt. Then update the Khata and property tax.'),
]

TOOL_FAQS = [
    ('How much does building plan approval cost in Bangalore?',
     'For a home in GBA limits, the notified fees are a percentage of guidance value times built-up area: inspection 0.009%%, basic amenities and environmental impact fee 0.10%% and plinth certificate 0.11%%, with guidance value taken at no less than ₹50,000 per sq m. Labour cess of 1%% of construction cost is added. For a %s sq ft ground + 2 home that is about %s in notified fees plus about %s cess at ₹2,000 per sq ft, before utility, deposit and deviation charges.' % (format(EX_BUA, ','), inr(EX_NOTIFIED), inr(EX_CESS))),
    ('Is there an official building plan approval fees calculator for Bangalore?',
     'The authority works out the exact amount on its online system and sends a demand notice after scrutiny. Our planner uses the published rates to give you an estimate before you apply, so you can budget and catch problems early.'),
    ('Are BBMP and GBA plan approval fees the same thing?',
     'BBMP is now part of the Greater Bengaluru Authority. Since July 2026 building approval fees are charged under the GBA Act, replacing the earlier BBMP fee structure. People still search for “BBMP plan approval cost”; it means the same approval.'),
    ('Do I pay all the fees at once?',
     'No. The inspection fee and the basic amenities and environmental impact fee are paid at sanction with the labour cess. The plinth certificate fee is paid later, when the plinth is inspected.'),
    ('What is the minimum guidance value used for the fee?',
     'For fee purposes the GBA does not take guidance value below ₹50,000 per sq m (about ₹4,645 per sq ft), even if the actual value of your land is lower.'),
    ('Who pays labour cess and when is it not payable?',
     'The owner pays 1% of the cost of construction to the construction workers’ welfare board. It applies where the cost of construction is more than ₹10 lakh.'),
    ('How long does plan approval take?',
     'Under Section 15 of the KTCP Act the planning authority has three months to decide, failing which permission is deemed granted if the plan conforms to the master plan. Nambike Nakshe applications for small homes give a draft approval quickly and final approval within about 15 days.'),
    ('Can I get approval on a B Khata site?',
     'Generally no. Convert to A Khata first; the conversion fee is 5% of guidance value for applications from 24 August 2026. See our guide on <a href="/bbmp/building-plan-approval-b-khata/">plan approval for B Khata</a>.'),
]

TOOL_BODY = (
    '<div class="quick-answer" role="note"><p class="qa-title">Quick answer</p>'
    '<p><strong>Notified GBA fees for a home:</strong> inspection 0.009%%, basic amenities and environmental impact fee 0.10%% and plinth certificate 0.11%%, each on guidance value × built-up area (guidance value taken at no less than ₹50,000 per sq m).</p>'
    '<p><strong>Plus:</strong> labour welfare cess of 1%% of construction cost.</p>'
    '<p><strong>Example:</strong> a %s sq ft ground + 2 house comes to about <strong>%s</strong> in notified fees and <strong>%s</strong> cess (at ₹2,000 per sq ft), about <strong>%s</strong> in all, before utility, deposit and deviation charges.</p></div>'
    % (format(EX_BUA, ','), inr(EX_NOTIFIED), inr(EX_CESS), inr(EX_NOTIFIED + EX_CESS))
    + '<h2 id="how">How is the building plan approval fee calculated?</h2>'
    '<p>Since July 2026 the Greater Bengaluru Authority (GBA) charges building approval fees under the GBA Act. Each fee is a percentage of two things multiplied together: the <strong>guidance value</strong> of the land per square metre, and the <strong>total built-up area</strong> of the building in square metres. If the guidance value is below ₹50,000 per sq m, ₹50,000 is used.</p>'
    '<div class="table-wrap"><table><thead><tr><th>Charge</th><th>Residential</th><th>Non-residential and commercial</th><th>When you pay</th></tr></thead><tbody>'
    + ''.join('<tr><td>%s</td><td>%s%%</td><td>%s%%</td><td>%s</td></tr>' % (n, r, nr, w) for n, r, nr, w in GBA)
    + '<tr><td>Labour welfare cess</td><td colspan="2">1%% of construction cost, where it exceeds ₹10 lakh</td><td>At sanction</td></tr></tbody></table></div>'
    '<p>The percentages are applied to guidance value × built-up area. That is our reading of the notification as reported; the demand notice from the authority is the final figure.</p>'
    '<div class="note" id="method"><p><strong>How we estimate.</strong> We say plainly where the rules are not settled:</p><ul>'
    '<li>The GBA rates come from news reports of the July 2026 notification. We have not seen the notification itself, and older fee heads (licence fee, betterment, security deposit) may still be charged on top.</li>'
    '<li>Labour cess uses the construction cost you enter (₹2,000 per sq ft if you leave the default); the authority may use its own figure.</li>'
    '<li>Sources disagree on the height limit for plots up to 250 sq m.</li>'
    '<li>Panchayat, BDA, local planning authority and other town fees are not published in a form we can verify, so the planner does not estimate them.</li></ul></div>'
    '<h2 id="example">Worked example: 30 × 40 site, ground + 2</h2>'
    '<p>Built-up area %s sq ft (%s sq m), guidance value below ₹50,000 per sq m, so ₹50,000 is used.</p>'
    % (format(EX_BUA, ','), format(round(EX_BUA * SQFT_TO_SQM, 1), ','))
    + '<div class="table-wrap"><table><thead><tr><th>Charge</th><th>Working</th><th>Amount</th></tr></thead><tbody>'
    + ''.join('<tr><td>%s</td><td>%s%% × ₹50,000 × %s sq m</td><td>%s</td></tr>' % (n, r, format(round(EX_BUA * SQFT_TO_SQM, 1), ','), inr(a)) for n, r, a, w in EX)
    + '<tr><td>Labour cess</td><td>1%% × %s sq ft × ₹2,000</td><td>%s</td></tr>' % (format(EX_BUA, ','), inr(EX_CESS))
    + '<tr><td><strong>Total of these charges</strong></td><td></td><td><strong>%s</strong></td></tr></tbody></table></div>' % inr(EX_NOTIFIED + EX_CESS)
    + '<h2 id="by-size">How much for a 20 × 30, 30 × 40, 40 × 60 or 50 × 80 site?</h2>'
    '<p>Estimates for a ground + 2 home built to the full footprint the setbacks allow, at the minimum guidance value and ₹2,000 per sq ft construction cost. Use the planner above for your own figures.</p>'
    '<div class="table-wrap"><table><thead><tr><th>Plot</th><th>Built-up area (G+2)</th><th>Notified GBA fees</th><th>Labour cess</th><th>Total</th></tr></thead><tbody>'
    + plot_rows() + '</tbody></table></div>'
    '<h2 id="other">What else can appear on the demand notice?</h2>'
    '<ul><li>Scrutiny or licence fee and any security deposit</li><li>Water and sewer connection and pro-rata charges (BWSSB) and the power connection (BESCOM)</li>'
    '<li>Purchasable FAR or TDR, if you build beyond the base floor area</li><li>Penalty or compounding fees for deviations</li></ul>'
    '<p>Architect, structural engineer and consultant fees are separate from government charges.</p>'
    + cta_group(1, 'I need the plan approval cost for my site. Location: ___')
    + '<h2 id="limits">What does my plot allow? Setbacks, height and floor area</h2>'
    '<p>Setbacks are the open margins you must leave inside your boundary. For buildings up to 12 m tall (excluding stilt), the 2025 amendment to Bengaluru’s zoning regulations (in force from 5 January 2026) sets:</p>'
    '<div class="table-wrap"><table><thead><tr><th>Plot size</th><th>Front</th><th>Rear</th><th>Side</th></tr></thead><tbody>' + setback_rows() + '</tbody></table></div>'
    '<ul><li><strong>Height:</strong> on roads narrower than 9 m, height is capped at 15 m including stilt. For plots up to 250 sq m, published summaries of the 2026 rules differ (12 m excluding stilt, or 15 m including stilt); confirm with your architect.</li>'
    '<li><strong>Taller buildings:</strong> above 12 m, all-round setbacks apply (5 m up to 15 m height, more above); above 15 m, National Building Code fire norms and a fire NOC apply.</li>'
    '<li><strong>Ground coverage</strong> (residential): up to 75% on plots up to 360 sq m, 65% up to 1,000 sq m, 60% up to 2,000 sq m, 55% up to 4,000 sq m.</li>'
    '<li><strong>FAR</strong> (residential) by road width: 1.75 up to 12 m, 2.25 for 12 to 18 m, 2.50 for 18 to 24 m, 3.00 for 24 to 30 m. Commercial on roads under 9 m: 1.50.</li>'
    '<li><strong>Premium FAR:</strong> extra floor area can be bought at 28% of guidance value per sq m: up to 0.2 more FAR on 9 to 12 m roads and 0.4 on wider roads (plus 0.2 through TDR above 18 m).</li>'
    '<li><strong>Number of homes:</strong> plots of 200 to 360 sq m are capped at 6 dwelling units and 360 to 750 sq m at 8, on roads at least 9 m wide.</li></ul>'
    '<h2 id="oc">Do I need an occupancy certificate?</h2>'
    '<p>Ground + 2 or stilt + 3 homes on plots up to 1,200 sq ft do not need an occupancy certificate under Section 241(7) of the GBA Act 2024 (notified September 2025, and extended to other towns in October 2025). Plan approval is still required. A June 2026 order reported by a law firm extends the exemption to plots up to 2,400 sq ft in GBA; we have not confirmed it yet. Larger or taller buildings still need an OC before occupation, utility connections and resale.</p>'
    '<h2 id="fast">Is there a faster route for small homes?</h2>'
    '<p>Yes. <strong>Nambike Nakshe</strong> is the automated, trust-based route for independent homes on plots up to 4,000 sq ft (50 × 80 ft) with up to four units in Bengaluru. An empanelled architect or engineer uploads the plan, the software checks it against the zoning rules and buffers (drains, lakes, railway), a provisional licence follows payment and the final licence comes in about 15 days. There is no separate fee. A fully automated version that aims to approve compliant plans in about 30 minutes was piloted in September 2026.</p>'
    '<h2 id="who">Who approves my plan?</h2>'
    '<div class="table-wrap"><table><thead><tr><th>Where the site is</th><th>Who approves</th><th>Read more</th></tr></thead><tbody>'
    '<tr><td>Bengaluru city (GBA, formerly BBMP)</td><td>The city corporation under the GBA</td><td><a href="/real-estate/bbmp-plan-approval/">BBMP and GBA plan approval</a></td></tr>'
    '<tr><td>BDA layout or BDA area</td><td>BDA, or the city corporation inside GBA limits (the split has been changing since 2025)</td><td><a href="/blog/plan-approval-consultants-bangalore-bbmp-bda-bmrda/">BBMP, BDA and BMRDA guide</a></td></tr>'
    '<tr><td>Around Bengaluru (BMRDA)</td><td>The local planning authority, then the local body</td><td><a href="/blog/building-plan-approval-karnataka/">Plan approval in Karnataka</a></td></tr>'
    '<tr><td>Village panchayat</td><td>The gram panchayat, with the planning authority for larger buildings</td><td><a href="/blog/building-plan-approval-village-panchayat-karnataka/">Panchayat plan approval</a></td></tr>'
    '<tr><td>Site with a B Khata</td><td>Convert to A Khata first</td><td><a href="/bbmp/building-plan-approval-b-khata/">Plan approval for B Khata</a></td></tr>'
    '</tbody></table></div>'
    '<p>Every sanction in a planning area is granted under <a href="/blog/building-plan-approval-section-15-ktcp-act/">Section 15 of the KTCP Act</a>.</p>'
    '<h2 id="steps">Step-by-step: building plan approval in Bengaluru</h2><ol>'
    + ''.join('<li><strong>%s.</strong> %s</li>' % s for s in STEPS_GBA) + '</ol>'
    + cta_group(2, 'please check if my site can get plan sanction. Survey or PID number: ___', 'Get a free eligibility check')
)

# ---------- B Khata ----------
BK_FAQS = [
    ('Can I get building plan approval for a B Khata property in Bangalore?',
     'Generally no. B Khata sites are not eligible for plan sanction in GBA limits. Convert the record to A Khata first, then apply for the plan.'),
    ('How much does B Khata to A Khata conversion cost?',
     'For applications submitted from 24 August 2026 the fee is 5% of the guidance value of the property. Applications submitted on or before 23 August 2026 pay 2%, even if approved later.'),
    ('Can I start construction on a B Khata site and regularise later?',
     'We advise against it. Under Section 15(4) of the KTCP Act the planning authority can stop unauthorised work and remove it at the owner’s cost, and an unsanctioned building cannot get an occupancy certificate.'),
    ('Does a bank give a home construction loan on a B Khata site?',
     'Most banks ask for an A Khata and a sanctioned plan before releasing a construction loan, which is another reason to convert first.'),
    ('Is B Khata to A Khata conversion available outside Bengaluru?',
     'The state cabinet extended B Khata to A Khata conversion to all urban local bodies in January 2026. The fee and process are set by each body; we check the current rule for your town.'),
    ('My panchayat site has e-Swathu, not a B Khata. Does this apply?',
     'No. e-Swathu is the panchayat property record. Panchayat building licences follow different rules; see our guide on <a href="/blog/building-plan-approval-village-panchayat-karnataka/">panchayat plan approval</a>.'),
    ('How long does conversion take before I can apply for the plan?',
     'It depends on the file. Conversion needs the documents, tax and conversion fee in order; we check your record and give you a realistic timeline before you start.'),
]


def bk_rows():
    rows = ''
    for gv in (4000, 6000, 8000, 10000):
        rows += '<tr><td>%s per sq ft</td><td>%s</td><td>%s</td></tr>' % (inr(gv), inr(0.05 * gv * 1200), inr(0.05 * gv * 2400))
    return rows


BK_BODY = (
    '<div class="quick-answer" role="note"><p class="qa-title">Quick answer</p>'
    '<p><strong>No, not directly.</strong> In Bengaluru (GBA limits) a B Khata site is not eligible for building plan sanction. Convert it to A Khata first, then apply for the plan.</p>'
    '<p><strong>Conversion fee:</strong> 5% of the guidance value for applications from 24 August 2026 (2% if you applied on or before 23 August 2026).</p>'
    '<p><strong>Example:</strong> a 30 × 40 site at a guidance value of ₹6,000 per sq ft pays about ₹3,60,000 to convert.</p></div>'
    + entry('?khata=b&where=gba', 'Plan your B Khata site', 'Answer four questions. See the conversion fee, the plan fees and what your plot allows, in one place.')
    + '<h2 id="why">Why does a B Khata block plan approval?</h2>'
    '<p>A B Khata is a record kept for tax collection on sites that are not fully regular: unapproved layouts, revenue sites, or buildings with violations. It records that the property exists; it does not confirm that the land use and layout are approved. A building plan can only be sanctioned on a site whose land use and layout the authority accepts, so the record has to be regularised first.</p>'
    '<p>In February 2026 the state said B Khata to A Khata conversion for individual owners is now enabled by law, and that inside the GBA land conversion will happen automatically as part of plan approval for developers applying under the master plan.</p>'
    '<h2 id="route">What is the right order of steps?</h2><ol>'
    '<li><strong>Check eligibility for conversion.</strong> The scheme covers vacant plots and single-unit buildings (not flats) that existed on or before 30 September 2024, with title and tax in order.</li>'
    '<li><strong>Apply for B Khata to A Khata conversion</strong> on the GBA portal and pay the conversion fee.</li>'
    '<li><strong>Get the A Khata / e-Khata issued</strong> in your name.</li>'
    '<li><strong>Apply for building plan approval</strong> with drawings that keep the setbacks for your plot.</li>'
    '<li><strong>Build to the sanctioned plan</strong>, then get the occupancy certificate unless your home is exempt.</li></ol>'
    '<p>We handle <a href="/bbmp/b-khata-to-a-khata-conversion/">B Khata to A Khata conversion</a> and the plan approval that follows.</p>'
    '<h2 id="cost">How much does conversion cost?</h2>'
    '<p>The conversion fee is 5% of the property’s guidance value. Some examples:</p>'
    '<div class="table-wrap"><table><thead><tr><th>Guidance value</th><th>30 × 40 site (1,200 sq ft)</th><th>40 × 60 site (2,400 sq ft)</th></tr></thead><tbody>'
    + bk_rows() + '</tbody></table></div>'
    '<p>After conversion, the normal plan approval fees and labour cess apply. Use the <a href="/bbmp/building-plan-approval-fees-calculator/">plan approval fees calculator</a> to add them up.</p>'
    + cta_group(1, 'I have a B Khata site and want to build. Location: ___', 'Check my B Khata site')
    + '<h2 id="built">What if a house is already built on the B Khata site?</h2>'
    '<p>Then the question is regularisation, not fresh sanction. Converting the Khata does not regularise construction already done. What applies depends on what was built, when, and how far it is from the rules. Send us the details and the record; we tell you which route applies before you spend on drawings.</p>'
    '<h2 id="risks">What are the risks of building without sanction?</h2>'
    '<ul><li>The authority can order work to stop and remove unauthorised construction at the owner’s cost (Section 15(4) and (5) of the KTCP Act).</li>'
    '<li>No occupancy certificate, which affects water, sewer and power connections and resale.</li><li>Banks usually will not fund construction or lend to buyers.</li></ul>'
)

# ---------- Panchayat ----------
PN_FAQS = [
    ('Can a gram panchayat approve a building plan in Karnataka?',
     'Yes, for small buildings. The gram panchayat issues a building licence for houses on sites with an e-Swathu record and converted land in an approved layout. Larger buildings, more floors and layouts need the local planning authority or town planning.'),
    ('What documents are needed for panchayat building approval?',
     'Title deed, e-Swathu Form 9 or Form 11, DC conversion order, layout approval, tax paid receipt, Encumbrance Certificate, site plan and drawings by a registered architect or engineer, and identity proof.'),
    ('How many floors can a panchayat approve?',
     'There is no single answer that holds for every panchayat; it depends on the building rules in force and whether the village is inside a planning authority’s area. We confirm the limit with the panchayat development officer before you design.'),
    ('What if the panchayat does not reply to my application?',
     'Under Section 64 of the Karnataka Gram Swaraj and Panchayat Raj Act, permission is deemed given if the panchayat does not decide within sixty days of the application. This only helps a proposal that is otherwise lawful; it does not cure an unapproved layout.'),
    ('Is DC conversion needed to build in a panchayat?',
     'Yes, if the land is agricultural. Outside GBA, land must be converted to non-agricultural use and sit in an approved layout before a building licence is issued.'),
    ('Is labour cess payable on a panchayat house?',
     'Yes, where the construction cost is more than ₹10 lakh. It is 1% of the cost of construction.'),
    ('What if my village is inside a BMRDA planning area?',
     'Then the local planning authority (for example Anekal, Hoskote or Nelamangala) gives technical approval under its zoning rules, and the panchayat issues the licence.'),
]

PN_BODY = (
    '<div class="quick-answer" role="note"><p class="qa-title">Quick answer</p>'
    '<p><strong>Who approves:</strong> the gram panchayat issues the building licence for small houses; larger buildings, more floors and layouts need the local planning authority or town planning.</p>'
    '<p><strong>Before you apply:</strong> an e-Swathu record (Form 9 or 11), land converted to non-agricultural use (DC conversion) and an approved layout.</p>'
    '<p><strong>Fees:</strong> set by the panchayat and planning authority; labour cess of 1% of construction cost applies above ₹10 lakh.</p></div>'
    + entry('?where=panchayat&khata=eswathu', 'Plan your panchayat site', 'See the steps, documents and limits for your plot and road.')
    + '<h2 id="who">Who approves a building plan in a village panchayat?</h2>'
    '<p>In village areas the <strong>gram panchayat</strong> grants the building licence for houses within its limits. Section 64 of the Karnataka Gram Swaraj and Panchayat Raj Act, 1993 requires its written permission to put up or alter a building, under the 1994 rules on erection of buildings; if the panchayat does not decide within sixty days, permission is deemed given. Panchayats must follow the KTCP Act and cannot license buildings in unapproved layouts. If the village is inside a <strong>local planning authority</strong> (around Bengaluru these sit under BMRDA, such as Anekal, Hoskote, Nelamangala, Magadi and Kanakapura), the planning authority applies its zoning rules and gives technical approval, and any permission for development is granted under Sections 14 and 15 of the KTCP Act. Layout approval and change of land use are never decided by the panchayat alone.</p>'
    '<h2 id="before">What must be in place before you apply?</h2>'
    '<ul class="check"><li><strong>e-Swathu record:</strong> Form 9 (for land) or Form 11 (for property) in the owner’s name. Since e-Swathu, panchayats were told not to permit new layouts until e-Swathu registration was complete.</li>'
    '<li><strong>DC conversion:</strong> agricultural land converted to non-agricultural (residential) use.</li>'
    '<li><strong>Approved layout:</strong> the site must be in a layout approved by the planning authority, not a revenue site.</li>'
    '<li><strong>Taxes:</strong> panchayat property tax paid up to date.</li></ul>'
    '<h2 id="steps">Step-by-step: panchayat building licence</h2><ol>'
    '<li><strong>Check the record and land use.</strong> e-Swathu, conversion order and layout approval.</li>'
    '<li><strong>Find out the limits.</strong> Floors, height and setbacks allowed for your plot and road, and whether the planning authority must approve first.</li>'
    '<li><strong>Get drawings</strong> from a registered architect or engineer.</li>'
    '<li><strong>Apply to the panchayat</strong> (and the planning authority where needed) with the documents.</li>'
    '<li><strong>Pay the fees and labour cess.</strong></li>'
    '<li><strong>Receive the licence and build to it.</strong></li></ol>'
    + cta_group(1, 'I want to build on a panchayat site. Village and taluk: ___', 'Check my panchayat site')
    + '<h2 id="problems">Common problems we see</h2>'
    '<ul><li>Revenue sites with no conversion or layout approval, sold as “panchayat approved”</li><li>e-Swathu in a previous owner’s name</li>'
    '<li>Plans for more floors than the panchayat can license, rejected after drawings were paid for</li><li>Confusing e-Swathu (panchayat) with e-Khata (city corporation)</li></ul>'
    '<p>We also help with <a href="/blog/panchayat-khata-guide.html">panchayat Khata</a> and <a href="/blog/panchayat-khata-vs-e-khata.html">panchayat Khata vs e-Khata</a>.</p>'
)

# ---------- KTCP Section 15 ----------
KT_FAQS = [
    ('What is building plan approval u/s 15 of the KTCP Act?',
     'It is permission for development of a building or land granted by a planning authority under Section 15 of the Karnataka Town and Country Planning Act, 1961, in answer to an application under Section 14. Sanction letters cite it as the legal basis of the approval.'),
    ('Is permission deemed granted if the authority does not reply?',
     'Under Section 15(2), if the planning authority does not communicate its decision within three months of acknowledging the application, the commencement certificate is deemed granted, but only where the proposal conforms to the outline development plan and the approved regulations.'),
    ('Can I appeal a refusal under Section 15?',
     'Yes. Section 15(6) allows an appeal to the prescribed authority within thirty days of the decision. The appellate authority is to decide, as far as possible, within four months.'),
    ('What happens if I build without Section 15 permission?',
     'Under Section 15(4) the planning authority can order the work to stop and, after an inquiry, remove it and restore the land. Under Section 15(5) the cost is recovered from the person in default or the owner.'),
    ('Why does my GBA sanction letter mention both the KTCP Act and the GBA Act?',
     'Because Bengaluru is a planning area under the KTCP Act and the city corporations sanction buildings under the GBA Act 2024. A January 2026 Bengaluru North City Corporation licence, for example, accords permission under Section 15 of the KTCP Act 1961 and Section 231 of the GBA Act 2024.'),
    ('Does Section 15 cover change of land use?',
     'Yes. The explanation to Section 15 says the power to permit a change of use includes permitting the retention of buildings or uses that existed before the outline development plan was declared.'),
]

KT_BODY = (
    '<div class="quick-answer" role="note"><p class="qa-title">Quick answer</p>'
    '<p><strong>Section 15</strong> of the Karnataka Town and Country Planning Act, 1961 is the provision under which a planning authority grants or refuses permission to develop land or put up a building, applied for under Section 14.</p>'
    '<p><strong>On your sanction letter:</strong> “permission accorded under Section 15 of KTCP Act 1961” means your plan was approved under this section; in Bengaluru the letter also cites Section 231 of the GBA Act 2024.</p>'
    '<p><strong>Deemed approval:</strong> no decision within three months means deemed permission, only if the plan conforms to the master plan and regulations.</p></div>'
    + entry('', 'Planning to build?', 'Our planner shows which authority approves your site, the steps and an estimate of the fees.')
    + '<h2 id="what">What do Sections 14 and 15 say?</h2>'
    '<p><strong>Section 14</strong> requires written permission from the planning authority before any change in land use or development in a planning area. <strong>Section 15</strong> sets out how that permission is decided:</p>'
    '<div class="table-wrap"><table><thead><tr><th>Sub-section</th><th>In plain words</th></tr></thead><tbody>'
    '<tr><td>15(1)</td><td>The authority acknowledges the application in writing, makes any inquiry needed, and grants or refuses a commencement certificate. It can attach conditions.</td></tr>'
    '<tr><td>15(2)</td><td>No decision within three months of the acknowledgment means the certificate is deemed granted, if the proposal conforms to the outline development plan and approved regulations.</td></tr>'
    '<tr><td>15(3)</td><td>No compensation for a refusal or for conditions, subject to Section 16.</td></tr>'
    '<tr><td>15(4)</td><td>Work done without permission can be stopped, and after inquiry removed, with the land restored.</td></tr>'
    '<tr><td>15(5)</td><td>The cost of that action is recovered from the person in default or the owner.</td></tr>'
    '<tr><td>15(6) and (7)</td><td>Appeal within 30 days to the prescribed authority, which decides, as far as possible, within four months.</td></tr>'
    '</tbody></table></div>'
    '<h2 id="letter">What does “approval u/s 15 KTCP Act” on a sanction letter mean?</h2>'
    '<p>It tells you the legal basis of the permission. In Bengaluru, city corporation building licences state that permission is accorded under Section 15 of the KTCP Act 1961 and Section 231 of the GBA Act 2024; one such licence from the Bengaluru North City Corporation in January 2026 also records the fees paid, the labour cess and that the licence is valid for five years. Outside Bengaluru, the letter comes from the local planning authority or urban development authority under the same section.</p>'
    '<h2 id="deemed">When does deemed permission actually help?</h2>'
    '<p>Rarely on its own. It only covers a proposal that already conforms to the master plan and regulations, and banks, buyers and utility companies still ask for the sanction letter. If your file is stuck past three months, the practical step is to follow up the scrutiny remarks and, if refused, appeal within 30 days.</p>'
    + cta_group(1, 'my plan approval is pending or refused. Application number: ___', 'Get help with a stuck file')
    + '<h2 id="landuse">How does it relate to DC conversion and change of land use?</h2>'
    '<p>Changing agricultural land to residential use is a separate revenue process (DC conversion) outside the GBA. Inside the GBA, the state said in February 2026 that land conversion will be done automatically as part of plan approval for developers applying under the master plan. Either way, the development permission itself is the Section 15 permission.</p>'
    '<h2 id="next">What to do next</h2>'
    '<p>Check the authority and the rules for your site with the <a href="/bbmp/building-plan-approval-fees-calculator/">plan approval planner</a>, or read our <a href="/blog/building-plan-approval-karnataka/">guide to building plan approval in Karnataka</a>.</p>'
)

# ---------- Karnataka-wide ----------
KA_FAQS = [
    ('Who gives building plan approval in Karnataka?',
     'It depends on where the site is: the city corporations under the Greater Bengaluru Authority in Bengaluru, BDA in its area, local planning authorities under BMRDA around Bengaluru, the urban development authority with the city corporation or municipality in other cities, and the gram panchayat in villages.'),
    ('What is the legal basis of plan approval in Karnataka?',
     'In planning areas, permission for development is granted under Sections 14 and 15 of the Karnataka Town and Country Planning Act, 1961, together with the local body’s own law (in Bengaluru, the GBA Act 2024).'),
    ('Are plan approval fees the same across Karnataka?',
     'No. Each local body sets its fees. Bengaluru’s GBA fees are linked to guidance value and built-up area. Labour cess of 1% of construction cost applies everywhere when the cost is above ₹10 lakh.'),
    ('Is an occupancy certificate needed everywhere?',
     'Generally yes for buildings that need sanction. In Bengaluru, ground + 2 or stilt + 3 homes on plots up to 1,200 sq ft are exempt under the GBA Act. Check the local rule for other towns.'),
    ('Can Marvel help outside Bengaluru?',
     'Our office is in Bengaluru and most of our work is in GBA, BDA, BMRDA and nearby panchayat areas. For other towns we tell you honestly whether we can help.'),
]

KA_BODY = (
    '<div class="quick-answer" role="note"><p class="qa-title">Quick answer</p>'
    '<p><strong>The authority depends on where the site is:</strong> GBA city corporations in Bengaluru, BDA in its area, BMRDA local planning authorities around Bengaluru, the urban development authority with the city or town body in other cities, and the gram panchayat in villages.</p>'
    '<p><strong>Legal basis:</strong> Sections 14 and 15 of the Karnataka Town and Country Planning Act, 1961, with the local body’s own law.</p>'
    '<p><strong>Same everywhere:</strong> title and record in order, land use permitted, drawings by a registered professional, fees plus 1% labour cess.</p></div>'
    + entry('', 'Find your route', 'Answer five questions to see who approves your site, the steps and an estimate of the fees.')
    + '<h2 id="authorities">Which authority approves your plan?</h2>'
    '<div class="table-wrap"><table><thead><tr><th>Where the site is</th><th>Who approves</th><th>Property record</th></tr></thead><tbody>'
    '<tr><td>Bengaluru city (GBA, formerly BBMP)</td><td>The city corporation under the Greater Bengaluru Authority</td><td>A Khata / e-Khata</td></tr>'
    '<tr><td>BDA layouts and the BDA planning area</td><td>BDA, or the city corporation where the layout is inside GBA limits</td><td>BDA allotment and Khata</td></tr>'
    '<tr><td>Around Bengaluru (BMRDA)</td><td>The local planning authority for technical approval, then the town body or panchayat</td><td>e-Khata or e-Swathu</td></tr>'
    '<tr><td>Other cities (for example Mysuru, Hubballi-Dharwad, Mangaluru, Belagavi)</td><td>The urban development authority and the city corporation or municipality</td><td>Municipal Khata / e-Aasthi</td></tr>'
    '<tr><td>Villages</td><td>The gram panchayat, with the planning authority for larger buildings and layouts</td><td>e-Swathu</td></tr>'
    '</tbody></table></div>'
    '<h2 id="common">What every application needs</h2>'
    '<ul class="check"><li>Registered title deed and Encumbrance Certificate</li><li>Property record in the owner’s name (Khata, e-Khata, e-Aasthi or e-Swathu)</li>'
    '<li>Land use that permits the building (DC conversion where the land was agricultural) and an approved layout</li>'
    '<li>Drawings by a registered architect or engineer that meet the local zoning rules</li><li>Tax paid receipts and identity proof</li></ul>'
    '<h2 id="steps">Step-by-step, anywhere in Karnataka</h2><ol>'
    '<li><strong>Identify the authority</strong> from the survey number.</li><li><strong>Check the record and land use.</strong></li>'
    '<li><strong>Check the zoning rules</strong> for your plot: setbacks, height, floor area. Each planning area has its own; Bengaluru follows the RMP-2015 zoning regulations as amended in 2025.</li>'
    '<li><strong>Get drawings</strong> and apply online or at the office.</li><li><strong>Pay the fees and labour cess</strong> and receive the licence.</li>'
    '<li><strong>Build to plan</strong> and get the occupancy certificate where required.</li></ol>'
    + cta_group(1, 'I need plan approval in Karnataka. Town and survey number: ___', 'Ask about your site')
    + '<h2 id="fees">How much does it cost?</h2>'
    '<p>Fees are set by each local body. In Bengaluru they are worked out from guidance value and built-up area; use our <a href="/bbmp/building-plan-approval-fees-calculator/">plan approval fees calculator</a> for an estimate. Labour cess of 1% of construction cost applies across Karnataka when the cost is more than ₹10 lakh.</p>'
    '<h2 id="more">Guides for specific situations</h2><ul>'
    '<li><a href="/real-estate/bbmp-plan-approval/">BBMP and GBA plan approval in Bengaluru</a></li>'
    '<li><a href="/blog/plan-approval-consultants-bangalore-bbmp-bda-bmrda/">BBMP, BDA and BMRDA plan approval compared</a></li>'
    '<li><a href="/blog/building-plan-approval-village-panchayat-karnataka/">Building plan approval in a village panchayat</a></li>'
    '<li><a href="/bbmp/building-plan-approval-b-khata/">Plan approval for a B Khata site</a></li>'
    '<li><a href="/blog/building-plan-approval-section-15-ktcp-act/">Approval under Section 15 of the KTCP Act</a></li></ul>'
)

RELATED = [('Plan approval fees calculator', '/bbmp/building-plan-approval-fees-calculator/'),
           ('BBMP and GBA plan approval', '/real-estate/bbmp-plan-approval/'),
           ('Plan approval for B Khata', '/bbmp/building-plan-approval-b-khata/'),
           ('Panchayat plan approval', '/blog/building-plan-approval-village-panchayat-karnataka/'),
           ('Approval u/s 15 KTCP Act', '/blog/building-plan-approval-section-15-ktcp-act/'),
           ('Plan approval in Karnataka', '/blog/building-plan-approval-karnataka/'),
           ('Building on your site', '/property/build/')]


def rel(exclude):
    return [r for r in RELATED if r[1] != exclude]


def faq_toc(extra):
    return extra + [('faq', 'Frequently asked questions'), ('sources', 'Sources')]


PAGES = [
    dict(path='/bbmp/building-plan-approval-fees-calculator/', kind='tool', app='Building plan approval planner and fees calculator',
         title='Building Plan Approval Fees Calculator Bangalore | Marvel',
         desc='Estimate building plan approval cost in Bangalore: GBA (BBMP) fees, labour cess, B Khata conversion, setbacks and limits for your plot. Free step-by-step planner.',
         eyebrow='Free tool &middot; Bengaluru and Karnataka', crumb='Plan approval fees calculator', crumbs=[('Property &amp; BBMP', '/property/')],
         h1='Building plan approval fees calculator and planner',
         lede='Answer five questions about your site. See who approves it, the steps in order, an estimate of the fees and what your plot allows.',
         top=PLANNER, md_top='Interactive planner: https://www.marvelconsultants.co.in/bbmp/building-plan-approval-fees-calculator/#planner\n\n',
         body=TOOL_BODY, faqs=TOOL_FAQS, howto=('How to get building plan approval in Bengaluru', STEPS_GBA),
         sources=['gbaFee', 'bocw', 'rmp', 'six', 'rmp2015', 'prem', 'oc', 'nn', 'ktcp15', 'btoa'], scripts=SCRIPTS,
         wa='I used the plan approval calculator and need help with my site.',
         toc=faq_toc([('planner', 'The planner'), ('how', 'How the fee is calculated'), ('example', 'Worked example'), ('by-size', 'Cost by plot size'),
                      ('other', 'Other charges'), ('limits', 'Setbacks and limits'), ('oc', 'Occupancy certificate'), ('fast', 'Nambike Nakshe'), ('method', 'How we estimate'),
                      ('who', 'Who approves'), ('steps', 'Step-by-step')]),
         related=rel('/bbmp/building-plan-approval-fees-calculator/')),
    dict(path='/bbmp/building-plan-approval-b-khata/', kind='article',
         title='Building Plan Approval for B Khata Sites in Bangalore | Marvel',
         desc='Can you get building plan approval on a B Khata site in Bangalore? Why it is blocked, the 5% conversion fee, the right order of steps and the risks of building first.',
         eyebrow='Property &amp; BBMP &middot; guide', crumb='Plan approval for B Khata', crumbs=[('Property &amp; BBMP', '/property/')],
         h1='Can you get building plan approval on a B Khata site?',
         lede='Short answer: not until the record is converted. Here is why, what conversion costs and the order of steps that gets you to a sanctioned plan.',
         md_top='', body=BK_BODY, faqs=BK_FAQS, sources=['btoa', 'auto', 'bkplan', 'ktcp15', 'gbaFee'],
         wa='I have a B Khata site and want building plan approval.',
         toc=faq_toc([('why', 'Why B Khata blocks approval'), ('route', 'Order of steps'), ('cost', 'Conversion cost'), ('built', 'Already built?'), ('risks', 'Risks of building first')]),
         related=rel('/bbmp/building-plan-approval-b-khata/') + [('B Khata to A Khata conversion', '/bbmp/b-khata-to-a-khata-conversion/')]),
    dict(path='/blog/building-plan-approval-village-panchayat-karnataka/', kind='article',
         title='Building Plan Approval in Village Panchayat, Karnataka | Marvel',
         desc='How building plan approval works in a village panchayat in Karnataka: who approves, e-Swathu, DC conversion and layout approval, documents, steps, fees and limits.',
         eyebrow='Guide &middot; Karnataka', crumb='Panchayat plan approval', crumbs=[('Blogs', '/blog.html')],
         h1='Building plan approval in a village panchayat in Karnataka',
         lede='What the gram panchayat can approve, what it cannot, and what must be in place before you apply.',
         md_top='', body=PN_BODY, faqs=PN_FAQS, sources=['kgspr', 'gprules', 'ktcp', 'ktcp15', 'bocw'],
         wa='I want to build on a panchayat site and need plan approval.',
         toc=faq_toc([('who', 'Who approves'), ('before', 'Before you apply'), ('steps', 'Step-by-step'), ('problems', 'Common problems')]),
         related=rel('/blog/building-plan-approval-village-panchayat-karnataka/') + [('Panchayat Khata guide', '/blog/panchayat-khata-guide.html')]),
    dict(path='/blog/building-plan-approval-section-15-ktcp-act/', kind='article',
         title='Building Plan Approval u/s 15 KTCP Act, Explained | Marvel',
         desc='What building plan approval under Section 15 of the Karnataka Town and Country Planning Act means: sanction letters, deemed permission after 3 months, appeals and penalties.',
         eyebrow='Guide &middot; Karnataka law', crumb='Approval u/s 15 KTCP Act', crumbs=[('Blogs', '/blog.html')],
         h1='Building plan approval under Section 15 of the KTCP Act, explained',
         lede='The section your sanction letter cites, what it promises you, and what it lets the authority do if you build without it.',
         md_top='', body=KT_BODY, faqs=KT_FAQS, sources=['ktcp15', 'ktcp', 'bnc', 'auto'],
         wa='I have a question about plan approval under Section 15 of the KTCP Act.',
         toc=faq_toc([('what', 'What Sections 14 and 15 say'), ('letter', 'On your sanction letter'), ('deemed', 'Deemed permission'), ('landuse', 'Land use and DC conversion'), ('next', 'What to do next')]),
         related=rel('/blog/building-plan-approval-section-15-ktcp-act/') + [('DC conversion consultants', '/blog/dc-conversion-land-use-change-consultants-bangalore/')]),
    dict(path='/blog/building-plan-approval-karnataka/', kind='article',
         title='Building Plan Approval in Karnataka: Who Approves What | Marvel',
         desc='Building plan approval in Karnataka explained: which authority approves your site (GBA, BDA, BMRDA, city bodies, panchayats), documents, steps, fees and labour cess.',
         eyebrow='Guide &middot; Karnataka', crumb='Plan approval in Karnataka', crumbs=[('Blogs', '/blog.html')],
         h1='Building plan approval in Karnataka: which authority, what rules',
         lede='One page to find the right authority for your site and the steps that are the same everywhere in the state.',
         md_top='', body=KA_BODY, faqs=KA_FAQS, sources=['ktcp', 'ktcp15', 'gbaFee', 'bocw', 'oc', 'rmp'],
         wa='I need building plan approval in Karnataka.',
         toc=faq_toc([('authorities', 'Which authority'), ('common', 'What every application needs'), ('steps', 'Step-by-step'), ('fees', 'Fees'), ('more', 'Guides by situation')]),
         related=rel('/blog/building-plan-approval-karnataka/')),
]
