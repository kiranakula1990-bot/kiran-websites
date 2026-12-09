// B-Khata to A-Khata conversion fee: rate x guidance value x site area (GBA portal: 5% from 24 Aug 2026, 2% if submitted by 23 Aug 2026).
(function () {
  var f = document.querySelector('.bk-form'); if (!f) return;
  var SQM = 10.7639, $ = function (id) { return document.getElementById(id); };
  var inr = function (n) { return '₹' + Math.round(n).toLocaleString('en-IN'); };
  function val(name) { var r = f.querySelector('input[name="' + name + '"]:checked'); return r ? r.value : ''; }
  function calc() {
    var area = parseFloat($('bk-area').value) || 0, gv = parseFloat($('bk-gv').value) || 0;
    var areaSqft = val('au') === 'sqm' ? area * SQM : area, gvSqft = val('gu') === 'sqm' ? gv / SQM : gv;
    var rate = val('when') === 'old' ? 2 : 5, value = areaSqft * gvSqft, fee = value * rate / 100;
    $('bk-fee').textContent = inr(fee); $('bk-val').textContent = value ? inr(value) : '–'; $('bk-rate').textContent = rate + '%';
    $('bk-wa').href = 'https://wa.me/919187598642?text=' + encodeURIComponent('Hi Marvel, I used your B-Khata to A-Khata calculator. Site: ' + area + ' ' + (val('au') === 'sqm' ? 'sq m' : 'sq ft') + ', guidance value ₹' + gv + ' per ' + (val('gu') === 'sqm' ? 'sq m' : 'sq ft') + '. Estimated fee ' + inr(fee) + '. Please help me convert.');
    if (fee && typeof gtag === 'function' && !calc.sent) { calc.sent = true; gtag('event', 'bkhata_calc_used'); }
  }
  f.addEventListener('input', calc); f.addEventListener('change', calc);
  f.querySelectorAll('[data-area]').forEach(function (b) { b.addEventListener('click', function () { f.querySelector('input[name="au"][value="sqft"]').checked = true; $('bk-area').value = b.getAttribute('data-area'); calc(); }); });
  calc();
})();
