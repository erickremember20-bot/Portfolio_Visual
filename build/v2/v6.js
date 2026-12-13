/* v6: the case theatre (plan: build/v2/PLANO-v6.md). Native scroll drives everything; nothing is timed except the
   short crossfade of the facts and the pointer preview. Mounted only on wide, tall screens without reduced motion,
   and only when the measured layout fits the screen; otherwise the v2 chapters stay. */
(function () {
  var work = document.querySelector('.work'); if (!work) return;
  var cases = [].slice.call(work.querySelectorAll('.case')), N = cases.length; if (!N) return;
  var wide = matchMedia('(min-width:1024px) and (min-height:620px)'), still = matchMedia('(prefers-reduced-motion: reduce)');
  var INTRO = .55, SEG = .72, TR = .42, HOLD = .42;          // in screens of scroll
  var PADV = 28, GAP = 24;                                    // pin breathing room, film to facts
  var homes = cases.map(function (c) { return { media: c.querySelector('.case-media'), box: c.querySelector('.case-a') }; });
  var links = cases.map(function (c) { var a = c.querySelector('.case-link'); return a ? a.getAttribute('href') : '#'; });
  var on = false, pin, index, rail, fill, knob, side, stage, facts, blade, layers = [], dims = [], vids = [], cards = [];
  var vh = innerHeight, navH = 61, geo = { s0: 1, tx: 0, ty: 0 }, rowsY = [], hov = -1, act = -1, face = -1, ticking = false, shown = [];

  function cl(x) { return x < 0 ? 0 : x > 1 ? 1 : x; }
  function ss(x) { x = cl(x); return x * x * x * (x * (x * 6 - 15) + 10); }     // smootherstep
  function el(tag, cls, parent, text) {
    var e = document.createElement(tag); if (cls) e.className = cls;
    if (text != null) e.textContent = text; if (parent) parent.appendChild(e); return e;
  }
  function txt(c, sel) { var e = c.querySelector(sel); return e ? e.textContent.trim() : ''; }
  function pad(n) { return ('0' + n).slice(-2); }

  function fact(c, i) {
    var f = el('div', 'th-fact');
    el('p', 'th-k', f, pad(i + 1) + ' / ' + pad(N));
    el('p', 'th-d', f, txt(c, '.case-d'));
    var m = el('div', 'th-m', f); el('p', 'th-n', m, txt(c, '.case-n')); el('p', 'th-c', m, txt(c, '.case-c'));
    var g = el('p', 'th-g', f);
    [].forEach.call(c.querySelectorAll('.case-tags li'), function (li) { el('span', '', g, li.textContent.trim()); });
    var a = el('a', 'th-go', f, work.getAttribute('data-view') || 'View case study');
    a.setAttribute('href', links[i]); a.setAttribute('tabindex', '-1'); el('span', '', a, '→');
    return f;
  }

  function mount() {
    on = true;
    pin = el('div', 'th-pin');
    index = el('div', 'th-index', pin);
    rail = el('div', 'th-rail', index); rail.setAttribute('aria-hidden', 'true');
    fill = el('span', 'th-fill', rail); knob = el('span', 'th-knob', rail);
    cases.forEach(function (c) { index.appendChild(c); });
    side = el('div', 'th-side', pin);
    stage = el('a', 'th-stage', side); stage.setAttribute('tabindex', '-1'); stage.setAttribute('aria-hidden', 'true');
    layers = []; dims = []; vids = []; cards = [];
    homes.forEach(function (h, i) {
      var L = el('div', 'th-layer', stage); L.style.zIndex = i + 1; L.appendChild(h.media);
      dims.push(el('div', 'th-dim', L)); layers.push(L);
      var v = h.media.querySelector('video'); vids.push(v);
      if (v) v.addEventListener('play', guard);
    });
    blade = el('div', 'th-blade', stage);
    facts = el('div', 'th-facts', side); facts.setAttribute('aria-hidden', 'true');
    cases.forEach(function (c, i) { cards.push(facts.appendChild(fact(c, i))); });
    work.appendChild(pin); work.classList.add('th');
    cases.forEach(function (c, i) {
      c.addEventListener('mouseenter', peekH); c.addEventListener('mouseleave', unpeek);
      c.addEventListener('focusin', peekH); c.addEventListener('focusout', unpeek);
      c._i = i;
    });
    act = -1; hov = -1; face = -1;
    if (!measure()) { unmount(); return; }
    render();
  }

  function unmount() {
    on = false;
    cases.forEach(function (c, i) {
      c.removeEventListener('mouseenter', peekH); c.removeEventListener('mouseleave', unpeek);
      c.removeEventListener('focusin', peekH); c.removeEventListener('focusout', unpeek);
      c.classList.remove('on', 'hv'); c.style.opacity = ''; c.style.transform = '';
      homes[i].box.appendChild(homes[i].media); work.appendChild(c);
      if (vids[i]) { vids[i].removeEventListener('play', guard); vids[i].style.removeProperty('--kb'); }
    });
    if (pin) pin.remove();
    work.classList.remove('th'); work.style.height = '';
  }

  // Lays the theatre out for this screen. Returns false when it cannot fit without cutting anything.
  function measure() {
    vh = innerHeight;
    var nav = document.querySelector('.hnav'); navH = nav ? nav.offsetHeight : 61;
    work.style.setProperty('--nav', navH + 'px');
    var pinH = vh - navH;
    work.style.height = Math.round(pinH + (INTRO + (N - 1) * SEG + HOLD) * vh) + 'px';
    stage.style.transform = 'none'; stage.style.borderRadius = '';
    pin.style.removeProperty('--sw'); index.style.removeProperty('--fh');
    // the film takes the side column; if the facts under it would not fit, the compact facts are tried first,
    // then the film gives up a little width (never more than 18%)
    var sideW = side.getBoundingClientRect().width, avail, w;
    function fit(padv) { avail = pinH - 2 * padv; return Math.min(sideW, Math.floor((avail - facts.offsetHeight - GAP) * 16 / 9)); }
    pin.classList.remove('tight'); w = fit(PADV);
    if (w < sideW - 8) {
      // the facts keep the film's width (edges line up), so they grow a little as it narrows: settle in a few passes
      pin.classList.add('tight'); w = sideW;
      for (var pass = 0; pass < 4; pass++) {
        var nw = fit(16); if (nw >= w && pass) break;
        w = Math.min(w, nw); pin.style.setProperty('--sw', w + 'px');
      }
    }
    var fh = w * 9 / 16;
    pin.style.setProperty('--sw', w + 'px');
    index.style.setProperty('--fh', Math.round(fh) + 'px');
    if (w < sideW * .82 || index.offsetHeight > avail || fh + GAP + facts.offsetHeight > avail + 1) return false;
    // where the knob stops for each row (centre of the row, relative to the rail)
    var ir = rail.getBoundingClientRect();
    rowsY = cases.map(function (c) { var r = c.getBoundingClientRect(); return r.top + r.height / 2 - ir.top; });
    rail._h = ir.height;
    // the intro starts from the film at full content width (or as wide as the screen height allows), centred
    var sr = stage.getBoundingClientRect(), pr = pin.getBoundingClientRect();
    var fullW = Math.min(pr.width, (pinH - 32) * 16 / 9), fullH = fullW * 9 / 16;
    geo.s0 = fullW / sr.width;
    geo.tx = pr.left + (pr.width - fullW) / 2 - sr.left;
    geo.ty = pr.top + (pinH - fullH) / 2 - sr.top;
    return true;
  }

  function guard(e) { var i = vids.indexOf(e.target); if (on && shown.indexOf(i) < 0) e.target.pause(); }
  function play(list) {
    shown = list;
    vids.forEach(function (v, i) {
      if (!v) return;
      if (list.indexOf(i) >= 0) {
        if (!v.src && v.getAttribute('data-src')) { v.src = v.getAttribute('data-src'); v.preload = 'auto'; }
        if (v.paused) { var p = v.play(); if (p && p.catch) p.catch(function () {}); }
      } else if (!v.paused) v.pause();
    });
  }

  function peekH(e) { peek(e.currentTarget._i); }
  function peek(i) {
    if (i === hov) return;
    layers.forEach(function (L) { L.classList.remove('pk', 'pko'); });
    hov = i; layers[i].classList.add('pk');
    cases.forEach(function (c, k) { c.classList.toggle('hv', k === i); });
    render();
  }
  function unpeek(e) {
    if (hov < 0) return;
    if (e && e.relatedTarget && e.currentTarget.contains(e.relatedTarget)) return;
    var L = layers[hov]; L.classList.remove('pk'); L.classList.add('pko');
    setTimeout(function () { L.classList.remove('pko'); }, 320);
    cases[hov].classList.remove('hv'); hov = -1; render();
  }

  function render() {
    ticking = false; if (!on) return;
    var r = work.getBoundingClientRect(), s = (navH - r.top) / vh;
    // 1 · intro: the film steps aside, the index and the facts come in behind it
    var q = ss(s / INTRO), inv = 1 - q, sc = 1 + (geo.s0 - 1) * inv;
    stage.style.transform = q >= 1 ? 'none' : 'translate(' + (geo.tx * inv).toFixed(1) + 'px,' + (geo.ty * inv).toFixed(1) + 'px) scale(' + sc.toFixed(4) + ')';
    stage.style.borderRadius = (12 / sc).toFixed(2) + 'px';
    cases.forEach(function (c, i) {
      var qi = ss((q - .3 - i * .06) / .45);
      c.style.opacity = qi >= 1 ? '' : qi.toFixed(3);
      c.style.transform = qi >= 1 ? '' : 'translateX(' + (-24 * (1 - qi)).toFixed(1) + 'px)';
    });
    var qf = ss((q - .55) / .45);
    rail.style.opacity = qf.toFixed(3); facts.style.opacity = qf.toFixed(3);
    facts.style.transform = qf >= 1 ? '' : 'translateY(' + (12 * (1 - qf)).toFixed(1) + 'px)';
    // 2 · chapters
    var u = s - INTRO, k = 0, local = 0, t = 0;
    if (u > 0) { k = Math.min(N - 1, Math.floor(u / SEG)); local = (u - k * SEG) / SEG; if (k < N - 1) t = cl((local - (1 - TR)) / TR); }
    var e = ss(t), a = e > .5 ? k + 1 : k;
    if (a !== act) { act = a; cases.forEach(function (c, i) { c.classList.toggle('on', i === a); }); }
    for (var j = 0; j < N; j++) {
      var L = layers[j], st = L.style, v = vids[j];
      if (j === k) {
        st.visibility = 'visible'; st.clipPath = 'none';
        st.transform = e > 0 ? 'scale(' + (1 - .05 * e).toFixed(4) + ')' : 'none';
        dims[j].style.opacity = (.45 * e).toFixed(3);
        if (v) v.style.setProperty('--kb', (1 + .035 * cl(u > 0 ? local / (1 - TR) : 0)).toFixed(4));
      } else if (j === k + 1 && t > 0) {
        st.visibility = 'visible'; st.transform = 'none';
        st.clipPath = 'inset(' + ((1 - e) * 100).toFixed(2) + '% 0 0 0)';
        dims[j].style.opacity = '0';
        if (v) v.style.setProperty('--kb', (1.08 - .08 * e).toFixed(4));
      } else {
        st.visibility = 'hidden'; st.clipPath = 'none'; st.transform = 'none';
      }
    }
    var bl = t > 0 && t < 1 && hov < 0;
    blade.style.opacity = bl ? Math.sin(Math.PI * t).toFixed(3) : '0';
    blade.style.top = ((1 - e) * 100).toFixed(2) + '%';
    // rail: fills to the active row; the knob rides between rows with the curtain
    var y = u <= 0 ? rowsY[0] * q : rowsY[k] + ((k < N - 1 ? rowsY[k + 1] : rowsY[k]) - rowsY[k]) * e;
    fill.style.setProperty('--f', (y / (rail._h || 1)).toFixed(4));
    knob.style.setProperty('--y', y.toFixed(1) + 'px');
    // what the stage and the facts show: the previewed row, else the chapter
    var cur = hov >= 0 ? hov : a;
    if (cur !== face) { face = cur; cards.forEach(function (f, i) { f.classList.toggle('on', i === cur); }); }
    stage.setAttribute('href', links[cur]);
    play(hov >= 0 ? [hov] : (t > 0 ? [k, k + 1] : [k]));
  }

  function onScroll() { if (on && !ticking) { ticking = true; requestAnimationFrame(render); } }
  function relayout() { if (on) { if (measure()) render(); else unmount(); } }
  function decide() {
    var want = wide.matches && !still.matches;
    if (want && !on) mount(); else if (!want && on) unmount(); else relayout();
  }
  var rt; addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(decide, 150); });
  addEventListener('scroll', onScroll, { passive: true });
  addEventListener('load', relayout);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(relayout);
  if (still.addEventListener) still.addEventListener('change', decide);
  decide();
})();
