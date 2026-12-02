(function () {
  var btn = document.querySelector('.nav-toggle');
  var nav = document.getElementById('primary-nav');
  if (btn && nav) {
    btn.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && nav.classList.contains('open')) {
        nav.classList.remove('open');
        btn.setAttribute('aria-expanded', 'false');
        btn.focus();
      }
    });
  }
})();

(function () {
  var form = document.getElementById('contact-form');
  if (!form) return;
  var status = document.getElementById('form-status');
  var OK = 'Thank you! Your message was sent. We will be in touch soon.';
  function show(kind, msg) { status.className = 'form-status show ' + kind; status.textContent = msg; }
  if (/[?&]sent=1/.test(location.search)) show('ok', OK);
  var params = new URLSearchParams(location.search);
  var want = params.get('interest');
  var sel = document.getElementById('interest');
  if (want && sel) { for (var i = 0; i < sel.options.length; i++) { if (sel.options[i].value === want) sel.selectedIndex = i; } }
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var button = form.querySelector('button[type="submit"]');
    button.disabled = true;
    show('ok', 'Sending…');
    fetch(form.action, { method: 'POST', headers: { Accept: 'application/json' }, body: new FormData(form) })
      .then(function (r) { return r.json().then(function (j) { return { ok: r.ok, body: j }; }); })
      .then(function (res) {
        if (res.ok) {
          form.reset();
          if (window.turnstile) { try { window.turnstile.reset(); } catch (err) {} }
          show('ok', OK);
          window.location.href = '/thanks/';
        } else {
          show('err', (res.body && res.body.error) || 'Something went wrong. Please call (706) 866-4000.');
        }
      })
      .catch(function () { show('err', 'Something went wrong. Please call (706) 866-4000.'); })
      .then(function () { button.disabled = false; });
  });
})();
