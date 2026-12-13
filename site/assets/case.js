/* Case pages · the fluidity layer (plan: build/v2/PLANO-cases.md; styles in case.css). The head adds html.cm when
   motion is allowed; this file marks itself loaded (window.__cm) so the head's 2.5 s safety net keeps the classes.
   Native scroll drives everything; nothing loops, nothing is scroll-jacked. */
(function () {
  window.__cm = 1;
  var root = document.documentElement;
  if (!root.classList.contains('cm')) return;                  // reduced motion (or the safety net already fired)
  var wide = function () { return innerWidth >= 1024; };
  function view() { return document.querySelector(wide() ? '.view-d' : '.view-m'); }

  /* 1 · the cover enters once ---------------------------------------------------------------------------------- */
  var restore = [];
  function split(p) {                                          // title lines rise out of a mask, then the text is put back
    if (p.children.length || !p.textContent.trim() || !p.offsetWidth) return;
    var html0 = p.innerHTML, toks = p.textContent.split(/(\s+)/), spans = [];
    p.textContent = '';
    toks.forEach(function (t) {
      if (!t) return;
      if (/^\s+$/.test(t)) { p.appendChild(document.createTextNode(t)); return; }
      var s = document.createElement('span'); s.textContent = t; p.appendChild(s); spans.push(s);
    });
    var lines = [], top = null;
    spans.forEach(function (s) {
      var y = s.offsetTop;
      if (top === null || Math.abs(y - top) > 2) { lines.push([]); top = y; }
      lines[lines.length - 1].push(s);
    });
    var texts = lines.map(function (l) {                         // keep the original spacing inside each line
      var a = l[0], z = l[l.length - 1], t = '', n = a;
      while (n) { t += n.textContent; if (n === z) break; n = n.nextSibling; }
      return t;
    });
    p.textContent = '';
    texts.forEach(function (t) {
      var ln = document.createElement('span'), inner = document.createElement('span');
      ln.className = 'ln'; inner.textContent = t; ln.appendChild(inner); p.appendChild(ln);
    });
    p.classList.add('sp');
    restore.push(function () { p.innerHTML = html0; p.classList.remove('sp'); });
  }
  var hero = view() && view().querySelector('section[id$="hero"]'), cover = null, heroImg = null, after = [];
  if (hero) {
    var kids = [].slice.call(hero.children), d = 0, t;
    var title = hero.querySelector('[data-m="title"]');
    var lines = title ? (title.tagName === 'P' ? [title] : [].slice.call(title.querySelectorAll(':scope > p'))) : [];
    lines.forEach(split);
    kids.forEach(function (k) {
      if (k === title) {                                        // 80 ms after the label, 90 ms between lines
        var ls = [].slice.call(title.querySelectorAll('.ln > span')), ps = title.tagName === 'P' ? [title] : [].slice.call(title.children);
        ls.forEach(function (s, i) { s.style.setProperty('--d', (80 + i * 90) + 'ms'); });
        ps.forEach(function (p, i) { p.style.setProperty('--d', (80 + i * 90) + 'ms'); });
        d = 80 + Math.max(ls.length, ps.length) * 90;
      } else if (k.querySelector('[data-m="media"]')) {
        cover = k; heroImg = k.querySelector('img');            // the cover keeps its own clock (see openCover)
      } else if (cover) { k.setAttribute('data-after', ''); after.push(k); }   // what sits under the cover follows it
      else { k.style.setProperty('--d', d + 'ms'); d += 100; }
    });
  }
  function blade(delay) {                                      // the cream light blade rides the curtain's edge
    if (!cover || root.classList.contains('hero-in') || !cover.animate) return;
    if (getComputedStyle(cover).position === 'static') cover.style.position = 'relative';
    var b = document.createElement('span'), h = cover.offsetHeight;
    b.className = 'cm-blade'; b.setAttribute('aria-hidden', 'true'); cover.appendChild(b);
    var a = b.animate([
      { transform: 'translateY(' + h + 'px)', opacity: 0 },
      { transform: 'translateY(' + h * .55 + 'px)', opacity: 1, offset: .35 },
      { transform: 'translateY(' + h * .08 + 'px)', opacity: .9, offset: .8 },
      { transform: 'translateY(0)', opacity: 0 }
    ], { duration: 1200, delay: delay, easing: 'cubic-bezier(.22,1,.36,1)', fill: 'both' });
    a.onfinish = function () { b.remove(); };
  }
  // the words enter as soon as the type is ready (never more than 200 ms); the cover opens 240 ms after them, or as
  // soon as its picture is decoded if that takes longer (never more than 900 ms), so nothing waits on a blank screen
  var t0 = 0, opened = false;
  function go() {
    if (t0) return; t0 = performance.now(); window.__cmGo = t0;
    root.classList.add('go');
    setTimeout(function () { restore.forEach(function (f) { f(); }); restore = []; }, 1700);
    if (picReady) openCover();
  }
  function openCover() {
    if (opened || !t0) return; opened = true;
    if (!cover) { root.classList.add('go-c'); return; }
    var delay = Math.max(0, 240 - (performance.now() - t0));
    cover.style.setProperty('--d', delay + 'ms'); cover.querySelector('[data-m="media"]').style.setProperty('--d', delay + 'ms');
    after.forEach(function (k, i) { k.style.setProperty('--d', (delay + 260 + i * 100) + 'ms'); });
    blade(delay); root.classList.add('go-c');
  }
  addEventListener('resize', function () { restore.forEach(function (f) { f(); }); restore = []; }, { once: true });
  var picReady = false;
  function pic() { picReady = true; openCover(); }
  // the cover is the first thing on screen: fetch it now, not when the lazy loader sees it past the curtain's clip
  if (heroImg && heroImg.loading === 'lazy') { heroImg.fetchPriority = 'high'; heroImg.loading = 'eager'; }
  if (heroImg && heroImg.decode && !heroImg.complete) { heroImg.decode().then(pic, pic); setTimeout(pic, 900); } else pic();
  var cap = setTimeout(go, 200);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { clearTimeout(cap); requestAnimationFrame(go); });

  /* 2 · chapter openers rise once as the chapter arrives ------------------------------------------------------- */
  var heads = [].slice.call(document.querySelectorAll('[data-m="head"]'));
  heads.forEach(function (h) { [].forEach.call(h.children, function (c, i) { c.style.setProperty('--i', i); }); });
  if ('IntersectionObserver' in window) {
    var ho = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (e.isIntersecting || e.boundingClientRect.bottom < 0) { e.target.classList.add('in'); ho.unobserve(e.target); }
      });
    }, { rootMargin: '0px 0px -10% 0px' });
    heads.forEach(function (h) { ho.observe(h); });
  } else heads.forEach(function (h) { h.classList.add('in'); });

  /* 3 · the ink line follows the current chapter in the menus ------------------------------------------------- */
  function ink(row, host, sel, below) {                      // host: where the line lives (not clipped)
    if (!row || !host) return;
    if (getComputedStyle(host).position === 'static') host.style.position = 'relative';
    var ind = document.createElement('span'); ind.className = 'cm-ind now'; ind.setAttribute('aria-hidden', 'true');
    host.appendChild(ind);
    function upd() {
      var a = row.querySelector(sel + '[aria-current="true"]');
      if (!a || !a.offsetWidth) { ind.classList.remove('on'); return; }
      var first = !ind.classList.contains('on'), x, y;
      if (host === row) { x = a.offsetLeft; y = a.offsetTop + a.offsetHeight; }
      else {                                                    // from the boxes on screen, back into the host's (zoomed) px
        var hr = host.getBoundingClientRect(), ar = a.getBoundingClientRect(), z = hr.width / host.offsetWidth || 1;
        x = (ar.left - hr.left) / z - host.clientLeft; y = (ar.bottom - hr.top) / z - host.clientTop;
      }
      if (first) ind.classList.add('now');
      ind.style.width = a.offsetWidth + 'px';
      ind.style.transform = 'translate(' + x.toFixed(2) + 'px,' + (y + below).toFixed(2) + 'px)';
      ind.classList.add('on');
      if (first) requestAnimationFrame(function () { requestAnimationFrame(function () { ind.classList.remove('now'); }); });
    }
    new MutationObserver(upd).observe(row, { subtree: true, attributes: true, attributeFilter: ['aria-current'] });
    addEventListener('resize', upd); upd();
  }
  var dl = document.querySelector('.view-d .menu-link');       // desktop: on the top bar (the link row may clip)
  ink(dl && dl.parentNode, dl && dl.closest('header'), '.menu-link', 6);
  var mr = document.querySelector('.mnav-row');                 // phone: inside the strip, so it scrolls with it
  ink(mr, mr, '.mnav-link', -2);

  /* 4 · the closing line lights up word by word (each layout's largest line in the contact block) ------------- */
  var words = [];
  document.querySelectorAll('.view section[id$="contato"]').forEach(function (sec) {
    var best = null, fs = 0;
    sec.querySelectorAll('p').forEach(function (p) {
      var f = parseFloat(getComputedStyle(p).fontSize);
      if (p.children.length === 0 && f > fs) { fs = f; best = p; }
    });
    if (!best) return;
    var txt = best.textContent;
    best.style.setProperty('--lit', getComputedStyle(best).color);
    best.classList.add('cl-line'); best.textContent = '';
    var sr = document.createElement('span'); sr.className = 'cm-sr'; sr.textContent = txt; best.appendChild(sr);
    var list = [];
    txt.split(/(\s+)/).forEach(function (w) {
      if (!w) return;
      if (/^\s+$/.test(w)) { best.appendChild(document.createTextNode(w)); return; }
      var s = document.createElement('span'); s.className = 'w'; s.setAttribute('aria-hidden', 'true'); s.textContent = w;
      best.appendChild(s); list.push(s);
    });
    words.push({ p: best, w: list });
  });
  var tick = false;
  function frame() {
    tick = false;
    var vh = innerHeight;
    words.forEach(function (o) {                               // lit from the lower fifth of the screen up to 45%
      if (!o.p.offsetWidth) return;
      var r = o.p.getBoundingClientRect(), p = (vh * .9 - r.top) / (vh * .45);
      var n = Math.round(Math.max(0, Math.min(1, p)) * o.w.length);
      for (var i = 0; i < o.w.length; i++) o.w[i].classList.toggle('on', i < n);
    });
  }
  function on() { if (!tick) { tick = true; requestAnimationFrame(frame); } }
  if (words.length) { addEventListener('scroll', on, { passive: true }); addEventListener('resize', on); frame(); }
})();
