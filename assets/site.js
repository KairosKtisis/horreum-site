/* horreum.cloud, site.js (v4). No dependencies.
   Jobs: the phone menu, the demo dock, the forms (posted straight to the platform's guarded RPC,
   submit_site_lead), and the one bottle followed down the Venues page. All content is in the HTML;
   nothing here reveals or hides copy on scroll. */
(function () {
  'use strict';

  /* One place for the addresses the site quotes. */
  var HZ = {
    app: 'https://app.horreum.cloud',
    email: 'gabriel@horreum.cloud',
    support: 'gabriel@horreum.cloud',
    supabaseUrl: 'https://kecyxblkcuautnxdeutl.supabase.co',
    // The anon (publishable) key. Safe to ship: it can only call the one guarded RPC below.
    anonKey: 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImtlY3l4YmxrY3VhdXRueGRldXRsIiwicm9sZSI6ImFub24iLCJpYXQiOjE3ODI4MzU3MDgsImV4cCI6MjA5ODQxMTcwOH0.y3_83affF2m5y9nFDVaontMb9f3ZtEgAm1k9Tzvig2I'
  };
  window.HZ_SITE = HZ;
  var root = document.documentElement, body = document.body;

  function fill() {
    var nodes = document.querySelectorAll('[data-hz]');
    for (var i = 0; i < nodes.length; i++) {
      if (nodes[i].getAttribute('data-hz') === 'year') nodes[i].textContent = String(new Date().getFullYear());
    }
  }

  /* phone menu */
  function menu() {
    var sheet = document.getElementById('menu'); if (!sheet) return;
    var btns = document.querySelectorAll('[data-menu]');
    var behind = document.querySelectorAll('header.top, main, footer.foot, .dock');
    function set(open) {
      var was = root.classList.contains('menu-open');
      root.classList.toggle('menu-open', open);
      for (var i = 0; i < btns.length; i++) btns[i].setAttribute('aria-expanded', open ? 'true' : 'false');
      /* everything behind the open sheet is out of reach of Tab and screen readers */
      for (var k = 0; k < behind.length; k++) { behind[k].inert = open; if (open) behind[k].setAttribute('aria-hidden', 'true'); else behind[k].removeAttribute('aria-hidden'); }
      if (open) { var c = sheet.querySelector('[data-menu]'); if (c) c.focus(); }
      else if (was) { var o = document.querySelector('header .menu-btn'); if (o && o.offsetParent) o.focus(); }
    }
    /* Tab stays inside the sheet even where inert is not supported */
    sheet.addEventListener('keydown', function (e) {
      if (e.key !== 'Tab') return;
      var f = sheet.querySelectorAll('a[href], button'); if (!f.length) return;
      var first = f[0], last = f[f.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    });
    for (var i = 0; i < btns.length; i++) btns[i].addEventListener('click', function () { set(!root.classList.contains('menu-open')); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') set(false); });
    sheet.addEventListener('click', function (e) { if (e.target.closest && e.target.closest('a')) set(false); });
    window.addEventListener('resize', function () { if (window.innerWidth > 860) set(false); });
  }

  /* header backing on desktop, demo dock on phones: both switch once the first screen has passed */
  function past() {
    var first = document.querySelector('.hero, .head');
    function on() {
      var y = window.scrollY || 0;
      var edge = first ? Math.max(120, first.offsetHeight - 80) : 240;
      body.classList.toggle('scrolled', y > 24);
      body.classList.toggle('past', y > Math.min(edge, window.innerHeight - 80));
    }
    on(); window.addEventListener('scroll', on, { passive: true }); window.addEventListener('resize', on);
  }

  /* forms → submit_site_lead (validation, honeypot and rate limits live server-side) */
  function forms() {
    var fs = document.querySelectorAll('form[data-lead]');
    for (var i = 0; i < fs.length; i++) wire(fs[i]);
  }
  function wire(form) {
    var msg = form.querySelector('.form-msg'), btn = form.querySelector('button[type="submit"]');
    var label = btn ? btn.textContent : '';
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var data = {};
      var els = form.elements;
      for (var i = 0; i < els.length; i++) { if (els[i].name) data[els[i].name] = els[i].value; }
      data.kind = (form.elements.kind && form.elements.kind.value) || form.getAttribute('data-lead') || 'contact';
      data.source_page = location.pathname;
      data.user_agent = navigator.userAgent.slice(0, 300);
      if (!data.name || data.name.trim().length < 2) return fail('Enter your name.', 'name');
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]{2,}$/.test(data.email || '')) return fail('Check that email address.', 'email');
      if (btn) { btn.disabled = true; btn.textContent = 'Sending…'; }
      if (msg) msg.textContent = '';
      fetch(HZ.supabaseUrl + '/rest/v1/rpc/submit_site_lead', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'apikey': HZ.anonKey, 'Authorization': 'Bearer ' + HZ.anonKey },
        body: JSON.stringify({ p: data })
      }).then(function (r) {
        /* a failure that isn't JSON (a gateway page, say) reads as a plain "didn't send", never a parser error */
        return r.json().then(function (j) { return j; }, function () { return null; }).then(function (j) {
          if (!r.ok) throw new Error((j && (j.message || j.hint)) || 'That didn’t send.');
          if (j === null) throw new Error('That didn’t send.');
          return j;
        });
      }).then(function () {
        var done = document.createElement('div'); done.className = 'form-done'; done.setAttribute('role', 'status');
        var h = document.createElement('h3'), p = document.createElement('p');
        h.textContent = 'Sent. Thank you.';
        p.textContent = data.kind === 'support' ? 'Expect a reply within one business day.' : 'Gabriel replies within one business day.';
        done.appendChild(h); done.appendChild(p);
        done.setAttribute('tabindex', '-1');
        form.parentNode.replaceChild(done, form);
        try { done.focus({ preventScroll: true }); } catch (e2) { done.focus(); }
      }).catch(function (err) {
        fail(((err && err.message) || 'That didn’t send.') + ' You can also email ' + HZ.email + '.');
        if (btn) { btn.disabled = false; btn.textContent = label; }
      });
    });
    function fail(t, name) { if (msg) msg.textContent = t; if (name && form.elements[name]) form.elements[name].focus(); }
  }

  /* prefill from the URL, e.g. /contact?kind=pricing&venue=… */
  function prefill() {
    try {
      var q = new URLSearchParams(location.search);
      q.forEach(function (v, k) { var f = document.querySelector('form[data-lead] [name="' + k + '"]'); if (f && k !== 'website') f.value = v; });
      /* the contact page speaks to what was asked: a demo (default), pricing, or a plain question */
      var kind = q.get('kind'), h = document.querySelector('[data-kind-h]'), p = document.querySelector('[data-kind-p]');
      var m = document.querySelector('form[data-lead] [name="message"]');
      if (kind === 'pricing') {
        if (h) h.textContent = 'Contact for pricing.';
        if (p) p.textContent = 'Tell us about your program and Gabriel will reply within one business day.';
      } else if (kind === 'contact') {
        if (h) h.textContent = 'Get in touch.';
        if (p) p.textContent = 'A question, an introduction, anything else. Gabriel replies within one business day.';
        if (m && !m.value) m.placeholder = 'What can we help with?';
      }
    } catch (e) {}
  }

  /* Venues: the bottle beside the steps shows where it stands for the step being read. That step is the last one
     whose heading has reached the reading line: just under the sticky strip on phones, two fifths of the way down
     the window beside the desktop figure. It is worked out from where the headings are on every scroll, so it is
     the same in both directions and after a fast flick, and never runs ahead. */
  function trace() {
    var fig = document.querySelector('.trace-fig'); if (!fig) return;
    var strip = document.querySelector('.trace-strip');
    var heads = document.querySelectorAll('.trace .steps li h3'), groups = document.querySelectorAll('.trace .state');
    if (!heads.length) return;
    var cur = -1, queued = false;
    function show(i) {
      if (i === cur) return; cur = i;
      for (var g = 0; g < groups.length; g++) { var states = groups[g].querySelectorAll('span'); for (var k = 0; k < states.length; k++) states[k].classList.toggle('on', k === i); }
      var num = i === 1 || i === 2;   /* its locker number is written on the tag while it sits in a locker */
      fig.classList.toggle('numbered', num);
      if (strip) strip.classList.toggle('numbered', num);
    }
    function line() {
      if (strip && strip.offsetParent !== null) {
        var top = parseFloat(getComputedStyle(strip).top) || 0;
        return top + strip.offsetHeight + 64;   /* a step counts once its number and heading sit just under the strip */
      }
      return window.innerHeight * 0.4;
    }
    function measure() {
      queued = false;
      var y = line(), i = 0;
      for (var k = 0; k < heads.length; k++) if (heads[k].getBoundingClientRect().top <= y) i = k;
      show(i);
    }
    function ask() { if (!queued) { queued = true; requestAnimationFrame(measure); } }
    root.classList.add('trace-live');
    window.addEventListener('scroll', ask, { passive: true });
    window.addEventListener('resize', ask);
    window.addEventListener('load', ask);
    measure();
  }

  /* short muted loops inside phone screens: play only while on screen, and not at all under reduced motion
     (the poster stays). Nothing downloads until one comes near. */
  function films() {
    var vs = document.querySelectorAll('video[data-film]'); if (!vs.length) return;
    if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    var c = navigator.connection; if (c && c.saveData) return;
    if (!('IntersectionObserver' in window)) return;
    var io = new IntersectionObserver(function (en) {
      en.forEach(function (e) {
        var v = e.target;
        if (e.isIntersecting) { v.muted = true; var pr = v.play(); if (pr && pr.catch) pr.catch(function () {}); }
        else if (!v.paused) v.pause();
      });
    }, { threshold: 0.35 });
    for (var i = 0; i < vs.length; i++) io.observe(vs[i]);
  }

  /* "Get the app" goes straight to the store for the phone in hand; elsewhere it stays an in-page link */
  function store() {
    var as = document.querySelectorAll('a[data-store]'); if (!as.length) return;
    var ua = navigator.userAgent || '', href = '';
    if (/Android/i.test(ua)) href = 'https://play.google.com/store/apps/details?id=cloud.horreum.app';
    else if (/iPhone|iPad|iPod/i.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1)) href = 'https://apps.apple.com/us/app/id6812951302';
    if (href) for (var i = 0; i < as.length; i++) as[i].href = href;
  }

  function safe(fn) { try { fn(); } catch (e) { try { console.warn(e); } catch (e2) {} } }
  function boot() { [fill, menu, past, forms, prefill, trace, films, store].forEach(safe); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();

/* Phones stay upright. A browser gives a page no way to lock rotation, so a phone held sideways sees one plain line,
   "Turn your phone upright", until it is. Phones only: a tablet or a laptop turns freely. Same guard as the app's
   assets/hz-upright.js, unchanged: it reads the screen, not the window, so an upright phone with its keyboard open
   is never mistaken for a sideways one. (site.css keeps a no-JS fallback.) */
(function () {
  'use strict';
  if (window.__hzUpright) return;
  window.__hzUpright = 1;
  try { if (window.Capacitor && window.Capacitor.isNativePlatform && window.Capacitor.isNativePlatform()) return; } catch (e) {}
  var coarse = window.matchMedia ? window.matchMedia('(pointer: coarse)') : null;
  function phone() {
    var s = Math.min(screen.width || 0, screen.height || 0);   // the short side, whichever way the phone is held
    return s > 0 && s < 500 && (!coarse || coarse.matches);
  }
  function sideways() {
    var t = screen.orientation && screen.orientation.type;
    if (t) return t.indexOf('landscape') === 0;
    if (typeof window.orientation === 'number') return Math.abs(window.orientation) === 90;
    return window.innerWidth > window.innerHeight;
  }
  var el = null;
  function build() {
    var st = document.createElement('style');
    st.textContent =
      '#hz-upright{display:none;position:fixed;inset:0;z-index:2147483000;flex-direction:column;align-items:center;justify-content:center;' +
      'gap:14px;padding:24px;text-align:center;-webkit-user-select:none;user-select:none;touch-action:none}' +
      'html.hz-sideways #hz-upright{display:flex}html.hz-sideways,html.hz-sideways body{overflow:hidden}' +
      '#hz-upright svg{width:34px;height:34px;fill:none;stroke:currentColor;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round;opacity:.7}' +
      '#hz-upright p{margin:0;font:400 21px/1.3 var(--display,"Playfair Display",Georgia,serif);letter-spacing:.01em}';
    document.head.appendChild(st);
    el = document.createElement('div');
    el.id = 'hz-upright';
    el.setAttribute('role', 'alert');
    el.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="7" y="2.5" width="10" height="19" rx="2.2"/><path d="M11 18.5h2"/></svg><p>Turn your phone upright</p>';
    document.body.appendChild(el);
  }
  function solid(c) { return c && c !== 'transparent' && !/rgba\([^)]*,\s*0\)$/.test(c); }
  function paint() {   /* the page's own ground and ink, whatever theme it wears */
    var b = getComputedStyle(document.body), h = getComputedStyle(document.documentElement);
    el.style.background = solid(b.backgroundColor) ? b.backgroundColor : (solid(h.backgroundColor) ? h.backgroundColor : '#0B0C11');
    el.style.color = b.color || '#EFE6D6';
  }
  function apply() {
    if (!document.body) return;
    var on = phone() && sideways();
    document.documentElement.classList.toggle('hz-sideways', on);
    if (!on) return;
    if (!el) build();
    paint();
    try { var a = document.activeElement; if (a && a !== document.body && a.blur) a.blur(); } catch (e) {}   // the keyboard goes down too
  }
  function soon() { apply(); setTimeout(apply, 250); }   // some phones report the new orientation a beat late
  if (screen.orientation && screen.orientation.addEventListener) screen.orientation.addEventListener('change', soon);
  window.addEventListener('orientationchange', soon);
  window.addEventListener('resize', apply);
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', apply); else apply();
})();
