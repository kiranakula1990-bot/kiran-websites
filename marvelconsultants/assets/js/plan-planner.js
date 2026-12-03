/* Marvel Consultants - building plan approval planner (no dependencies).
   Rules and rates live in /assets/js/plan-rates.js. */
(function () {
  'use strict';
  var R = window.MARVEL_PLAN_RULES;
  var root = document.getElementById('planner');
  if (!R || !root) return;

  var RUPEE = '\u20b9';
  var SQFT_TO_SQM = 0.09290304;
  var FT_TO_M = 0.3048;

  var form = root.querySelector('.pp-form');
  var steps = [].slice.call(root.querySelectorAll('.pp-q'));
  var progress = [].slice.call(root.querySelectorAll('.pp-progress li'));
  var btnBack = root.querySelector('[data-pp="back"]');
  var btnNext = root.querySelector('[data-pp="next"]');
  var result = root.querySelector('.pp-result');
  var fileEl = root.querySelector('.pp-file');
  var cur = 0;

  root.classList.add('pp-js');

  function track(name, params) {
    try { if (typeof gtag === 'function') gtag('event', name, Object.assign({ page_path: location.pathname }, params || {})); } catch (e) {}
  }
  function inr(n) { return RUPEE + Math.round(n).toLocaleString('en-IN'); }
  function num(name) { var el = form.elements[name]; var v = el ? parseFloat(String(el.value).replace(/,/g, '')) : NaN; return isFinite(v) ? v : NaN; }
  function val(name) {
    var el = form.elements[name];
    if (!el) return '';
    if (el.length !== undefined && el.tagName !== 'SELECT') { for (var i = 0; i < el.length; i++) if (el[i].checked) return el[i].value; return ''; }
    return el.value;
  }
  function labelOf(name) {
    var v = val(name); if (!v) return '';
    var el = form.querySelector('[name="' + name + '"][value="' + v + '"]');
    if (el && el.tagName === 'INPUT') { var l = el.closest('label'); return l ? (l.querySelector('.t') || l).textContent.trim() : v; }
    var sel = form.elements[name];
    if (sel && sel.tagName === 'SELECT') return sel.options[sel.selectedIndex].text;
    return v;
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  // ---------- presets from the URL (?where=panchayat&khata=b&build=house) ----------
  (function presets() {
    var q = new URLSearchParams(location.search);
    ['build', 'where', 'khata'].forEach(function (k) {
      var v = q.get(k); if (!v) return;
      var el = form.querySelector('[name="' + k + '"][value="' + v + '"]');
      if (el) el.checked = true;
    });
  })();

  // ---------- derived numbers ----------
  var FLOORS = { g1: { hab: 2, stilt: false, label: 'Ground + 1' }, g2: { hab: 3, stilt: false, label: 'Ground + 2' },
    s3: { hab: 3, stilt: true, label: 'Stilt + 3' }, g3: { hab: 4, stilt: false, label: 'Ground + 3' }, g4: { hab: 5, stilt: false, label: 'Ground + 4 or more' } };
  var ROADS = { lt9: { m: 7.5, label: 'under 9 m (under 30 ft)' }, '9to12': { m: 10.5, label: '9 to 12 m (30 to 40 ft)' }, '12to18': { m: 15, label: '12 to 18 m (40 to 60 ft)' }, gt18: { m: 24, label: 'over 18 m (over 60 ft)' } };

  function setbacksFor(plotSqm, wM, dM) {
    var row = R.setbacks.filter(function (r) { return plotSqm <= r.upTo; })[0];
    var s = {
      front: row.frontPctDepth ? row.frontPctDepth * dM : row.front,
      rear: row.rearPctDepth ? row.rearPctDepth * dM : row.rear,
      side: row.sidePctWidth ? row.sidePctWidth * wM : row.side,
      oneSide: !!row.oneSide
    };
    s.sideTotal = s.oneSide ? s.side : s.side * 2;
    return s;
  }

  function compute() {
    var w = num('width'), d = num('depth');
    var c = { build: val('build'), where: val('where'), khata: val('khata'), road: val('road'), floors: val('floors') };
    c.ok = w > 0 && d > 0;
    if (!c.ok) return c;
    c.w = w; c.d = d;
    c.plotSqft = w * d; c.plotSqm = c.plotSqft * SQFT_TO_SQM;
    c.wM = w * FT_TO_M; c.dM = d * FT_TO_M;
    c.sb = setbacksFor(c.plotSqm, c.wM, c.dM);
    var fpW = Math.max(0, c.wM - c.sb.sideTotal), fpD = Math.max(0, c.dM - c.sb.front - c.sb.rear);
    c.footSqm = fpW * fpD;
    c.nonres = c.build === 'commercial';
    var roadKey = c.road || '9to12';
    var com = R.commercial[roadKey];
    c.covPct = c.nonres ? com.cov : R.coverage.filter(function (x) { return c.plotSqm <= x.upTo; })[0].pct;
    c.far = c.nonres ? com.far : R.farByRoad[roadKey];
    c.coverageCapped = false;
    if (c.footSqm > c.plotSqm * c.covPct / 100) { c.footSqm = c.plotSqm * c.covPct / 100; c.coverageCapped = true; }
    c.footSqft = c.footSqm / SQFT_TO_SQM;
    var fl = FLOORS[c.floors] || FLOORS.g2; c.fl = fl;
    c.heightM = fl.hab * R.floorHeightM; c.heightWithStiltM = c.heightM + (fl.stilt ? 2.4 : 0);
    c.farSqft = c.plotSqft * c.far;
    c.extraFar = R.premiumFar.extraByRoad[roadKey] || 0;
    var bua = num('bua');
    c.buaAuto = !(bua > 0);
    c.buaSqft = bua > 0 ? bua : Math.round(Math.min(c.footSqft * fl.hab, c.farSqft));
    c.buaSqm = c.buaSqft * SQFT_TO_SQM;
    c.gvSqft = num('gv'); c.gvKnown = c.gvSqft > 0;
    c.costSqft = num('cost') > 0 ? num('cost') : R.labourCess.defaultCostPerSqft;
    c.costAssumed = !(num('cost') > 0) || num('cost') === R.labourCess.defaultCostPerSqft;
    return c;
  }

  // ---------- live site sketch ----------
  function sketch(c) {
    var svg = fileEl.querySelector('.pp-sketch');
    if (!svg) return;
    if (!c.ok) { svg.innerHTML = '<text x="50%" y="50%" text-anchor="middle" class="pp-sk-hint">Enter plot size to draw your site</text>'; svg.setAttribute('viewBox', '0 0 300 220'); return; }
    var pad = 26, maxW = 260, maxH = 220;
    var k = Math.min(maxW / c.w, maxH / c.d);
    var W = c.w * k, H = c.d * k, mPerFt = 1 / FT_TO_M;
    var sf = function (m) { return m * mPerFt * k; };
    var front = sf(c.sb.front), rear = sf(c.sb.rear), side = sf(c.sb.side);
    var left = c.sb.oneSide ? 0 : side, right = side;
    var fx = pad + left, fy = pad + rear, fw = Math.max(0, W - left - right), fh = Math.max(0, H - front - rear);
    if (c.coverageCapped) { var shrink = Math.sqrt((c.footSqm) / ((fw / k * FT_TO_M) * (fh / k * FT_TO_M) || 1)); var nw = fw * shrink, nh = fh * shrink; fx += (fw - nw) / 2; fy += (fh - nh) / 2; fw = nw; fh = nh; }
    var vbW = W + pad * 2, vbH = H + pad * 2 + 30;
    svg.setAttribute('viewBox', '0 0 ' + vbW.toFixed(1) + ' ' + vbH.toFixed(1));
    svg.innerHTML =
      '<defs><pattern id="pp-hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="6" class="pp-sk-hatch"/></pattern></defs>' +
      '<rect x="' + pad + '" y="' + pad + '" width="' + W.toFixed(1) + '" height="' + H.toFixed(1) + '" class="pp-sk-setback"/>' +
      '<rect x="' + fx.toFixed(1) + '" y="' + fy.toFixed(1) + '" width="' + fw.toFixed(1) + '" height="' + fh.toFixed(1) + '" class="pp-sk-build"/>' +
      '<rect x="' + pad + '" y="' + pad + '" width="' + W.toFixed(1) + '" height="' + H.toFixed(1) + '" class="pp-sk-plot"/>' +
      '<text x="' + (pad + W / 2).toFixed(1) + '" y="' + (pad - 8) + '" text-anchor="middle" class="pp-sk-dim">' + c.w + ' ft</text>' +
      '<text x="' + (pad - 8) + '" y="' + (pad + H / 2).toFixed(1) + '" text-anchor="middle" class="pp-sk-dim" transform="rotate(-90 ' + (pad - 8) + ' ' + (pad + H / 2).toFixed(1) + ')">' + c.d + ' ft</text>' +
      '<text x="' + (fx + fw / 2).toFixed(1) + '" y="' + (fy + fh / 2 + 4).toFixed(1) + '" text-anchor="middle" class="pp-sk-lbl">' + Math.round(c.footSqft).toLocaleString('en-IN') + ' sq ft</text>' +
      '<line x1="' + (pad - 10) + '" y1="' + (pad + H + 14).toFixed(1) + '" x2="' + (pad + W + 10).toFixed(1) + '" y2="' + (pad + H + 14).toFixed(1) + '" class="pp-sk-road"/>' +
      '<text x="' + (pad + W / 2).toFixed(1) + '" y="' + (pad + H + 28).toFixed(1) + '" text-anchor="middle" class="pp-sk-dim">Road' + (c.road && ROADS[c.road] ? ', ' + ROADS[c.road].label : '') + '</text>';
    svg.setAttribute('aria-label', 'Sketch of a ' + c.w + ' by ' + c.d + ' ft plot. Front setback ' + c.sb.front.toFixed(2) + ' m, rear ' + c.sb.rear.toFixed(2) + ' m, side ' + c.sb.side.toFixed(2) + ' m. Ground floor footprint about ' + Math.round(c.footSqft) + ' sq ft.');
  }

  function fileSummary(c) {
    var rows = [
      ['Building', labelOf('build')], ['Site in', labelOf('where')], ['Record', labelOf('khata')],
      ['Plot', c.ok ? c.w + ' \u00d7 ' + c.d + ' ft (' + Math.round(c.plotSqft).toLocaleString('en-IN') + ' sq ft)' : ''],
      ['Floors', c.ok ? c.fl.label : ''],
      ['Built-up', c.ok ? Math.round(c.buaSqft).toLocaleString('en-IN') + ' sq ft' + (c.buaAuto ? ' (estimated)' : '') : '']
    ];
    var dl = fileEl.querySelector('.pp-file-dl');
    if (dl) dl.innerHTML = rows.map(function (r) { return '<div><dt>' + r[0] + '</dt><dd>' + (r[1] ? esc(r[1]) : '<span class="pp-blank">not answered</span>') + '</dd></div>'; }).join('');
    var bua = form.elements.bua;
    if (bua && c.ok && !bua.value) bua.placeholder = 'about ' + Math.round(c.buaSqft).toLocaleString('en-IN');
  }

  // ---------- plan output ----------
  var AUTH = {
    gba: { who: 'Your city corporation under the Greater Bengaluru Authority (GBA, formerly BBMP)', portal: 'GBA online building plan approval system (BPAS), or Nambike Nakshe for eligible homes' },
    bda: { who: 'BDA as the planning authority, or the city corporation if the BDA layout falls inside GBA limits', portal: 'BDA or GBA online system, depending on where the layout sits' },
    bmrda: { who: 'The local planning authority under BMRDA (for example Anekal, Hoskote, Nelamangala, Magadi, Kanakapura) for technical approval, and the local body for the licence', portal: 'LPA application, then the town municipality or panchayat licence' },
    panchayat: { who: 'The gram panchayat for a building licence on a small house, with the local planning authority or town planning for larger buildings, layouts and change of land use', portal: 'Panchayat office or online, with an e-Swathu property record' },
    city: { who: 'The city corporation or municipality, with the urban development authority or town planning wing', portal: 'The local body\u2019s online building approval system' },
    unsure: { who: 'Depends on your survey number. We confirm it before anything else', portal: 'We tell you after checking the survey number' }
  };

  function stepsFor(c) {
    var s = [];
    var isB = c.khata === 'b';
    if (c.where === 'unsure') s.push(['Find the right authority', 'Check the survey number against GBA, BDA and BMRDA limits. This decides the rules, fees and portal.']);
    if (isB && (c.where === 'gba' || c.where === 'unsure')) s.push(['Convert B Khata to A Khata first', 'B Khata sites are generally not eligible for plan sanction. Apply for conversion on the GBA portal; the fee is ' + R.bkhata.pct + '% of guidance value for applications from ' + R.bkhata.from + '.']);
    if (c.khata === 'eswathu' || c.where === 'panchayat') s.push(['Get the land record in order', 'An e-Swathu record (Form 9 or 11), conversion to non-agricultural use (DC conversion) and an approved layout are usually needed before a panchayat licence.']);
    if (c.where === 'bmrda') s.push(['Confirm land use and conversion', 'Outside GBA, agricultural land still needs DC conversion and an approved layout before building approval.']);
    s.push(['Check what the site allows', 'Road width, zoning, setbacks, height and floor area for your plot size. Do this before paying for drawings.']);
    s.push(['Get drawings from a registered architect or engineer', 'Drawings must follow the setbacks and limits for your plot. Structural design is needed for larger buildings.']);
    if (c.where === 'gba' && c.plotSqft <= R.nambikeNakshe.maxPlotSqft && !c.nonres) s.push(['Apply online (Nambike Nakshe may apply)', 'Homes on plots up to 4,000 sq ft can use the automated Nambike Nakshe route through an empanelled architect. Others apply through the regular online system.']);
    else s.push(['Apply to ' + (c.where === 'panchayat' ? 'the panchayat' : 'the authority'), (AUTH[c.where] || AUTH.unsure).portal + '.']);
    s.push(['Pay the demand notice', 'The authority issues a fee demand. Labour welfare cess of 1% of construction cost is paid separately.']);
    s.push(['Receive the sanction / building licence', 'Under Section 15 of the KTCP Act the authority must decide within three months, or permission is deemed granted if the plan conforms to the master plan. GBA licences are valid for five years.']);
    s.push(['Build to the sanctioned plan', 'Get the plinth certified when the plinth is complete. Deviations beyond the allowed limit can block the OC and invite penalties.']);
    var ocFree = c.where === 'gba' && c.plotSqft <= R.ocExempt.maxPlotSqft && R.ocExempt.floors.indexOf(c.floors) > -1 && !c.nonres;
    s.push([ocFree ? 'Completion: OC likely not required' : 'Apply for the occupancy certificate (OC)', ocFree ? 'Ground + 2 or stilt + 3 homes on plots up to 1,200 sq ft are exempt from OC under Section 241(7) of the GBA Act 2024. You still update the Khata and tax.' : 'The OC is needed before occupation, utility connections and resale. Then update the Khata and property tax.']);
    return s;
  }

  function limitsFor(c) {
    var L = [];
    function add(level, title, text) { L.push({ level: level, title: title, text: text }); }
    var sb = c.sb, n0 = function (x) { return Math.round(x).toLocaleString('en-IN'); };
    add('info', 'Setbacks for your plot', 'Front ' + sb.front.toFixed(2) + ' m, rear ' + sb.rear.toFixed(2) + ' m, ' + (sb.oneSide ? 'one side ' : 'each side ') + sb.side.toFixed(2) + ' m (buildings up to 12 m tall). Ground floor footprint about ' + n0(c.footSqft) + ' sq ft' + (c.coverageCapped ? ', limited by the ' + c.covPct + '% ground coverage cap.' : '.'));
    if (c.heightM > R.tallBuildingM) add('warn', 'Taller than 12 m', 'At about ' + c.heightM.toFixed(1) + ' m, larger all-round setbacks apply (5 m up to 15 m height, more above), so the footprint shrinks.');
    if (c.plotSqm <= R.smallPlotHeight.upToSqm && c.heightM > R.smallPlotHeight.lawFirmM) add('warn', 'Height on a small plot: confirm with your architect', c.fl.label + ' is about ' + c.heightM.toFixed(1) + ' m. For plots up to 250 sq m, published summaries of the 2026 rules differ: 12 m excluding stilt, or 15 m including stilt.');
    if (c.road === 'lt9' && c.heightWithStiltM > R.narrowRoad.maxHeightM) add('stop', 'Too tall for a road under 9 m', 'On roads narrower than 9 m the building height is capped at 15 m including stilt.');
    if (c.heightM > R.fireNocAboveM) add('warn', 'Fire safety', 'Buildings above 15 m must meet National Building Code fire norms and need a fire NOC.');
    var farTxt = 'FAR ' + c.far + ' for ' + (c.nonres ? 'commercial use' : 'residential use') + ' on this road width allows about ' + n0(c.farSqft) + ' sq ft of built-up area.';
    if (c.buaSqft > c.farSqft) {
      var extraSqft = c.buaSqft - c.farSqft, allowedExtra = c.plotSqft * c.extraFar;
      if (extraSqft <= allowedExtra && !c.nonres) add('warn', 'Above base FAR: premium FAR needed', farTxt + ' Your ' + n0(c.buaSqft) + ' sq ft needs about ' + n0(extraSqft) + ' sq ft of premium FAR, which this road width allows (see the fee estimate).');
      else add('stop', 'Built-up area above what the road allows', farTxt + ' Your ' + n0(c.buaSqft) + ' sq ft is more than base FAR' + (c.extraFar ? ' plus the premium FAR this road allows' : '') + '. Reduce the plan or check TDR.');
    } else add('ok', 'Within base FAR', farTxt + ' Yours is ' + n0(c.buaSqft) + ' sq ft.');
    if (c.build === 'rental' || c.build === 'commercial') {
      var cap = R.unitCaps.filter(function (u) { return c.plotSqm >= u.from && c.plotSqm < u.to; })[0];
      if (c.plotSqm < 200) add('warn', 'Number of homes', 'On plots under 200 sq m, multi-unit buildings face tight limits. Confirm the unit count before design.');
      else if (cap) add('info', 'Number of homes', 'Plots of ' + cap.from + ' to ' + cap.to + ' sq m are capped at ' + cap.units + ' dwelling units, on roads at least 9 m wide.');
      if (c.road === 'lt9') add('stop', 'Road width for apartments', 'Multi-unit residential buildings need a road at least 9 m wide.');
    }
    if (c.khata === 'b') add('stop', 'B Khata blocks plan sanction', 'Convert to A Khata before applying. Conversion covers vacant plots and single-unit buildings and does not regularise construction already done.' + (c.gvKnown ? ' Estimated conversion fee: ' + inr(R.bkhata.pct / 100 * c.gvSqft * c.plotSqft) + ' (' + R.bkhata.pct + '% of ' + inr(c.gvSqft) + ' per sq ft \u00d7 ' + n0(c.plotSqft) + ' sq ft).' : ' The fee is ' + R.bkhata.pct + '% of guidance value. Add your guidance value to see the amount.'));
    if (c.khata === 'unsure') add('warn', 'Record not confirmed', 'In GBA an e-Khata (ePID) is required for plan approval; in panchayats, e-Swathu. We can check it from your documents.');
    if ((c.where === 'gba' || c.where === 'city') && !c.nonres && c.plotSqft <= R.ocExempt.maxPlotSqft && R.ocExempt.floors.indexOf(c.floors) > -1) add('ok', 'OC exemption likely', 'Plot up to 1,200 sq ft with ' + c.fl.label + ': occupancy certificate not required. Plan approval is still required.');
    else if (c.where === 'gba' && !c.nonres && c.plotSqft <= 2400) add('info', 'OC exemption may widen', R.ocExempt.note);
    if (c.where === 'gba' && !c.nonres && c.plotSqft <= R.nambikeNakshe.maxPlotSqft) add('ok', 'Nambike Nakshe eligible by size', 'Independent homes on plots up to 4,000 sq ft with up to ' + R.nambikeNakshe.maxUnits + ' units can use the automated approval route. No separate fee.');
    if (c.where === 'panchayat') add('warn', 'Panchayat limits', 'Panchayats license small houses only in approved layouts. Larger buildings, more floors or layouts go to the local planning authority. The ceiling varies; we confirm it with the panchayat development officer.');
    if (c.where === 'bda') add('info', 'BDA or GBA', 'Since 2025 the split of planning powers between BDA and GBA has been changing. We confirm which office takes your file from the survey number.');
    return L;
  }

  function feesFor(c) {
    var F = { rows: [] };
    var costTotal = c.buaSqft * c.costSqft;
    var gba = c.where === 'gba' || c.where === 'unsure';
    if (gba) {
      var gvSqm = c.gvKnown ? c.gvSqft / SQFT_TO_SQM : 0;
      var basis = Math.max(gvSqm, R.gba.gvFloorPerSqm);
      F.basisNote = c.gvKnown && gvSqm >= R.gba.gvFloorPerSqm ? 'Using your guidance value of ' + inr(c.gvSqft) + ' per sq ft.' : 'Using the minimum guidance value of ' + inr(R.gba.gvFloorPerSqm) + ' per sq m (about ' + inr(R.gba.gvFloorPerSqm * SQFT_TO_SQM) + ' per sq ft) that applies for fee purposes.';
      R.gba.components.forEach(function (comp) {
        var pct = c.nonres ? comp.nonres : comp.res;
        F.rows.push({ label: comp.label, when: comp.when, how: pct + '% of guidance value \u00d7 ' + Math.round(c.buaSqm).toLocaleString('en-IN') + ' sq m', amt: pct / 100 * basis * c.buaSqm });
      });
      if (c.buaSqft > c.farSqft && !c.nonres && c.buaSqft - c.farSqft <= c.plotSqft * c.extraFar) {
        var extraSqm = (c.buaSqft - c.farSqft) * SQFT_TO_SQM;
        if (c.gvKnown) F.rows.push({ label: 'Premium FAR (optional purchase)', when: 'At sanction', how: R.premiumFar.pctOfGv + '% of guidance value \u00d7 ' + Math.round(extraSqm).toLocaleString('en-IN') + ' sq m of extra area', amt: R.premiumFar.pctOfGv / 100 * gvSqm * extraSqm });
        else F.rows.push({ label: 'Premium FAR (optional purchase)', when: 'At sanction', how: R.premiumFar.pctOfGv + '% of guidance value per sq m of extra area. Add your guidance value to see it.', amt: 0, zeroNote: 'Needs guidance value' });
      }
    } else {
      F.authNote = 'This authority\u2019s fees are not published in a form we can verify, so we do not estimate them. We get you the exact figure for your site.';
    }
    if (c.khata === 'b' && c.gvKnown) F.rows.unshift({ label: 'B Khata to A Khata conversion (before sanction)', when: 'Before you apply', how: R.bkhata.pct + '% of guidance value \u00d7 plot area', amt: R.bkhata.pct / 100 * c.gvSqft * c.plotSqft });
    F.rows.push({ label: 'Labour welfare cess', when: 'At sanction', how: '1% of construction cost (' + Math.round(c.buaSqft).toLocaleString('en-IN') + ' sq ft \u00d7 ' + inr(c.costSqft) + (c.costAssumed ? ', assumed' : '') + ')', amt: costTotal > R.labourCess.threshold ? R.labourCess.pct / 100 * costTotal : 0, zeroNote: costTotal > R.labourCess.threshold ? '' : 'Not payable: cost under ' + inr(R.labourCess.threshold) });
    F.total = F.rows.reduce(function (a, r) { return a + r.amt; }, 0);
    F.totalLabel = gba ? 'Estimated total of the charges above' : 'Estimated labour cess (authority fees not included)';
    return F;
  }

  function docsFor(c) {
    var d = ['Registered title deed (and the earlier deeds in the chain)', 'Encumbrance Certificate', 'Latest property tax paid receipt'];
    if (c.where === 'panchayat' || c.khata === 'eswathu') d.push('e-Swathu Form 9 or Form 11, DC conversion order and layout approval');
    else if (c.where === 'gba') d.push('e-Khata with ePID (required for plan approval in GBA since July 2025)');
    else d.push('Khata, e-Khata or e-Aasthi record in the owner\u2019s name, and the conversion order or layout approval');
    d.push('Survey sketch and site plan', 'Architect drawings with the architect\u2019s licence and declarations', 'Aadhaar for e-KYC and photographs of the site');
    if (c.heightM > R.tallBuildingM) d.push('Structural stability certificate and the NOCs that apply (fire, airport height, utilities)');
    return d;
  }

  function summaryText(c, F) {
    var lines = ['Plan approval planner summary', 'Building: ' + labelOf('build'), 'Site in: ' + labelOf('where'), 'Record: ' + labelOf('khata')];
    if (c.ok) {
      lines.push('Plot: ' + c.w + ' x ' + c.d + ' ft (' + Math.round(c.plotSqft) + ' sq ft)', 'Road: ' + (ROADS[c.road] ? ROADS[c.road].label : 'not given'), 'Floors: ' + c.fl.label, 'Built-up: ' + Math.round(c.buaSqft) + ' sq ft');
      if (F) lines.push('Planner estimate (fees + cess): Rs ' + Math.round(F.total).toLocaleString('en-IN'));
    }
    return lines.join('\n');
  }

  function render() {
    var c = compute();
    if (!c.ok) return;
    var auth = AUTH[c.where] || AUTH.unsure;
    var F = feesFor(c);
    var L = limitsFor(c);
    var S = stepsFor(c);
    var cls = { stop: 'Needs fixing', warn: 'Check', ok: 'Looks fine', info: 'Rule' };
    var html = '';
    html += '<div class="pp-r-head"><h3 id="pp-result-title" tabindex="-1">Your plan approval route</h3><p class="pp-r-who"><strong>Who approves:</strong> ' + esc(auth.who) + '.</p></div>';
    html += '<div class="pp-r-grid">';
    html += '<section class="pp-r-block pp-r-steps"><h4>Steps, in order</h4><ol>' + S.map(function (s) { return '<li><strong>' + esc(s[0]) + '</strong><span>' + esc(s[1]) + '</span></li>'; }).join('') + '</ol></section>';
    html += '<section class="pp-r-block pp-r-fees"><h4>Fee estimate</h4>';
    if (F.basisNote) html += '<p class="pp-r-note">' + esc(F.basisNote) + '</p>';
    if (F.authNote) html += '<p class="pp-r-note">' + esc(F.authNote) + '</p>';
    html += '<table class="pp-fee"><thead><tr><th scope="col">Charge</th><th scope="col">How it is worked out</th><th scope="col" class="n">Estimate</th></tr></thead><tbody>';
    F.rows.forEach(function (r) { html += '<tr><th scope="row">' + esc(r.label) + '<small>' + esc(r.when) + '</small></th><td>' + esc(r.how) + '</td><td class="n">' + (r.amt ? inr(r.amt) : '<small>' + esc(r.zeroNote || '\u2014') + '</small>') + '</td></tr>'; });
    html += '</tbody><tfoot><tr><th scope="row" colspan="2">' + esc(F.totalLabel) + '</th><td class="n">' + inr(F.total) + '</td></tr></tfoot></table>';
    html += '<details class="pp-r-more"><summary>Charges this estimate leaves out</summary><ul>' + R.gba.notEstimated.map(function (t) { return '<li>' + esc(t) + '</li>'; }).join('') + '<li>Architect, structural engineer and our professional fees</li></ul></details>';
    html += '<details class="pp-r-more"><summary>How we estimate</summary><ul>' + R.uncertainties.map(function (t) { return '<li>' + esc(t) + '</li>'; }).join('') + '</ul></details>';
    html += '<p class="pp-r-fine">Estimate only, based on rules checked ' + esc(R.checked) + '. The authority\u2019s demand notice is final.</p></section>';
    html += '<section class="pp-r-block pp-r-limits"><h4>What your site allows</h4><ul class="pp-limits">' + L.map(function (l) { return '<li class="pp-l-' + l.level + '"><span class="pp-l-tag">' + cls[l.level] + '</span><strong>' + esc(l.title) + '</strong><span>' + esc(l.text) + '</span></li>'; }).join('') + '</ul></section>';
    html += '<section class="pp-r-block pp-r-docs"><h4>Documents to keep ready</h4><ul class="check">' + docsFor(c).map(function (t) { return '<li>' + esc(t) + '</li>'; }).join('') + '</ul></section>';
    html += '</div>';
    var wa = 'https://wa.me/919187598642?text=' + encodeURIComponent('Hi Marvel Consultants, I used your plan approval planner.\n' + summaryText(c, F));
    html += '<section class="pp-r-cta" aria-labelledby="pp-cta-h"><div class="pp-r-cta-copy"><h4 id="pp-cta-h">Want us to confirm this for your site?</h4><p>Send your answers to Marvel. We check the survey number, the record and the rules for your site, and tell you if sanction is achievable before you pay for drawings. The first check is free.</p>' +
      '<p class="pp-r-cta-alt"><a class="btn btn-wa" href="' + wa + '" target="_blank" rel="noopener" data-cta="planner_whatsapp">Send on WhatsApp</a> <a class="btn btn-outline" href="tel:+919187598642" data-cta="planner_call">Call +91 91875 98642</a></p></div>' +
      '<form class="form pp-lead" data-enquiry="Marvel Website - Plan approval planner" data-form="plan_planner" novalidate>' +
      '<div><label for="pp-name">Your name</label><input id="pp-name" name="name" type="text" required autocomplete="name"></div>' +
      '<div><label for="pp-mobile">Mobile number</label><input id="pp-mobile" name="mobile" type="tel" inputmode="numeric" required autocomplete="tel" placeholder="10-digit mobile"></div>' +
      '<div class="full"><label for="pp-loc">Site location or survey number <span class="opt">(optional)</span></label><input id="pp-loc" name="location" type="text"></div>' +
      '<input type="hidden" name="service" value="Building plan approval (planner)">' +
      '<div class="full"><label for="pp-msg">Your answers (you can edit this)</label><textarea id="pp-msg" name="message" rows="6">' + esc(summaryText(c, F)) + '</textarea></div>' +
      '<div class="hp" aria-hidden="true"><label>Website<input name="website" tabindex="-1" autocomplete="off"></label></div>' +
      '<div class="status full" role="status" aria-live="polite"></div>' +
      '<div class="full"><button type="submit" class="btn btn-primary">Send my plan to Marvel</button></div></form></section>';
    html += '<p class="pp-r-restart"><button type="button" class="pp-link" data-pp="restart">Change my answers</button></p>';
    result.innerHTML = html;
    result.hidden = false;
    bindLeadForm(result.querySelector('.pp-lead'));
    result.querySelector('[data-pp="restart"]').addEventListener('click', function () { go(0); });
    track('planner_result', { authority: c.where, khata: c.khata, build: c.build, estimate: Math.round(F.total) });
  }

  // The site-wide v2.js binds forms present at load; this form is created later, so bind it here the same way.
  function bindLeadForm(f) {
    if (!f) return;
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var st = f.querySelector('.status');
      var g = function (n) { var el = f.querySelector('[name="' + n + '"]'); return el ? el.value.trim() : ''; };
      if (g('website')) return;
      if (!g('name')) { st.className = 'status err full'; st.textContent = 'Please add your name.'; return; }
      if (g('mobile').replace(/\D/g, '').length < 10) { st.className = 'status err full'; st.textContent = 'Please enter a 10-digit mobile number.'; return; }
      var lines = ['Need help with: ' + g('service')];
      if (g('location')) lines.push('Property/business location: ' + g('location'));
      lines.push('Details: ' + g('message'), 'Source page: ' + location.href);
      var payload = { recipientEmail: 'info@marvelconsultants.co.in', subject: f.getAttribute('data-enquiry'), htmlS3FileId: 0,
        templateURl: 'https://glintcloudshopuploads.s3.ap-south-1.amazonaws.com/templates/Marveltemplate.html',
        templateData: { fullName: g('name'), email: 'not provided', mobileNumber: g('mobile'), message: lines.join('\n') } };
      var b = f.querySelector('button[type="submit"]'); b.disabled = true; st.className = 'status full'; st.textContent = 'Sending\u2026';
      fetch('/api/contact', { method: 'POST', headers: { 'Content-Type': 'application/json', 'x-tenant': 'default-t' }, body: JSON.stringify(payload) })
        .then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); track('cta_click', { cta_label: 'form_submit_plan_planner' }); track('generate_lead', { form: 'plan_planner' }); location.href = '/contact/thank-you/'; })
        .catch(function () { b.disabled = false; st.className = 'status err full'; st.textContent = 'This did not send. Call +91 91875 98642 or use WhatsApp, or try again in a minute.'; });
    });
  }

  // ---------- stepper ----------
  function answered(i) {
    var fs = steps[i];
    var radios = fs.querySelectorAll('input[type="radio"]');
    if (radios.length) { for (var j = 0; j < radios.length; j++) if (radios[j].checked) return true; return false; }
    return num('width') > 0 && num('depth') > 0 && !!val('road') && !!val('floors');
  }
  function go(i) {
    cur = Math.max(0, Math.min(steps.length - 1, i));
    steps.forEach(function (s, k) { s.hidden = k !== cur; });
    progress.forEach(function (p, k) {
      p.classList.toggle('is-current', k === cur);
      p.classList.toggle('is-done', k < cur);
      if (k === cur) p.setAttribute('aria-current', 'step'); else p.removeAttribute('aria-current');
    });
    btnBack.hidden = cur === 0;
    btnNext.textContent = cur === steps.length - 1 ? 'Show my plan' : 'Next question';
    var lg = steps[cur].querySelector('legend'); if (lg) { lg.setAttribute('tabindex', '-1'); lg.focus({ preventScroll: true }); }
    track('planner_step', { step: cur + 1 });
  }
  function next() {
    var err = steps[cur].querySelector('.pp-err');
    if (!answered(cur)) { if (err) { err.hidden = false; } return; }
    if (err) err.hidden = true;
    if (cur < steps.length - 1) { go(cur + 1); return; }
    render();
    progress[progress.length - 1].classList.add('is-done');
    var t = document.getElementById('pp-result-title');
    if (t) { t.focus({ preventScroll: true }); result.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' }); }
  }

  btnNext.addEventListener('click', next);
  btnBack.addEventListener('click', function () { go(cur - 1); });
  form.addEventListener('submit', function (e) { e.preventDefault(); next(); });
  progress.forEach(function (p, k) {
    var b = p.querySelector('button'); if (!b) return;
    b.addEventListener('click', function () { for (var j = 0; j < k; j++) if (!answered(j)) { go(j); return; } go(k); });
  });
  // auto-advance on a radio choice (keyboard users keep control: only on click/tap)
  form.addEventListener('change', function (e) {
    var c = compute(); sketch(c); fileSummary(c);
    if (e.target.type === 'radio' && e.target.closest('.pp-q') === steps[cur] && e.isTrusted && e.target._ppPointer) { setTimeout(next, 180); }
    if (!result.hidden) render();
  });
  form.addEventListener('pointerdown', function (e) { var r = e.target.closest('label') && e.target.closest('label').querySelector('input[type="radio"]'); if (r) r._ppPointer = true; });
  form.addEventListener('keydown', function (e) { if (e.target.type === 'radio') e.target._ppPointer = false; });
  form.addEventListener('input', function (e) { if (e.target.type !== 'radio') { var c = compute(); sketch(c); fileSummary(c); } });
  // plot size quick picks
  root.querySelectorAll('[data-plot]').forEach(function (b) {
    b.addEventListener('click', function () {
      var p = b.getAttribute('data-plot').split('x');
      form.elements.width.value = p[0]; form.elements.depth.value = p[1];
      var c = compute(); sketch(c); fileSummary(c);
    });
  });

  // first unanswered step (respects URL presets)
  var start = 0; while (start < steps.length - 1 && answered(start)) start++;
  steps.forEach(function (s) { s.hidden = true; });
  var c0 = compute(); sketch(c0); fileSummary(c0);
  cur = start; steps[cur].hidden = false;
  progress.forEach(function (p, k) { p.classList.toggle('is-current', k === cur); if (k === cur) p.setAttribute('aria-current', 'step'); });
  btnBack.hidden = cur === 0;
  btnNext.textContent = cur === steps.length - 1 ? 'Show my plan' : 'Next question';
})();
