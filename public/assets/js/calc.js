(function () {
  var form = document.getElementById('melt-calc');
  if (!form) return;
  var G_PER_OZT = 31.1034768, G_PER_DWT = 1.55517384;
  var PURITY = {
    gold: [['24k (.999)', 0.999], ['22k (.917)', 0.917], ['18k (.750)', 0.75], ['14k (.585)', 0.585], ['10k (.417)', 0.417]],
    silver: [['Fine silver (.999)', 0.999], ['Sterling (.925)', 0.925], ['90% coin silver (.900)', 0.9], ['40% silver (.400)', 0.4], ['35% war nickel (.350)', 0.35]],
    platinum: [['Platinum 950', 0.95], ['Platinum 900', 0.9], ['Platinum 999', 0.999]]
  };
  var metal = form.elements.metal, purity = form.elements.purity, spot = form.elements.spot,
      weight = form.elements.weight, unit = form.elements.unit, pay = form.elements.payout,
      out = document.getElementById('melt-out'), sub = document.getElementById('melt-sub');
  function fill() {
    purity.innerHTML = '';
    PURITY[metal.value].forEach(function (p) {
      var o = document.createElement('option'); o.value = p[1]; o.textContent = p[0]; purity.appendChild(o);
    });
  }
  function fmt(n) { return '$' + n.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 }); }
  function calc() {
    var s = parseFloat(spot.value), w = parseFloat(weight.value), p = parseFloat(purity.value), pc = parseFloat(pay.value);
    if (!(s > 0) || !(w > 0)) { out.textContent = '$0.00'; sub.textContent = 'Enter today’s spot price and your weight.'; return; }
    var grams = unit.value === 'g' ? w : unit.value === 'dwt' ? w * G_PER_DWT : unit.value === 'ozt' ? w * G_PER_OZT : w;
    var pure = grams / G_PER_OZT * p;
    var melt = pure * s;
    out.textContent = fmt(melt);
    var txt = pure.toFixed(3) + ' troy oz of pure metal';
    if (pc > 0 && pc <= 100) txt += ' • at ' + pc + '% of melt: ' + fmt(melt * pc / 100);
    sub.textContent = txt;
  }
  metal.addEventListener('change', function () { fill(); calc(); });
  form.addEventListener('input', calc);
  form.addEventListener('submit', function (e) { e.preventDefault(); calc(); });
  fill(); calc();
})();
