/* v7, the official Home since Dec 2026 (plan: build/v2/PLANO-v7.md). Two parts.
   1 · The case theatre of v6 (same rules; forked from the former v6.js, now removed) plus a still thumbnail in each index row, with the progress
       of the film on stage under the active one, and pointer-guided scroll: a row under the pointer is previewed at once
       (as in v6) and the page then glides to that chapter on a critically damped spring, so the knob rides the rail as if
       the visitor had scrolled. Wheel, touch, keys or a click take over at once. From the last case, the next scroll
       leaves the theatre. Rows entered only because the page scrolled under a still pointer do nothing.
   2 · The screening room (Playground): a 5:4 screen with ambient light taken from the film, credits like a title card,
       a reel of the five pieces (tabs) that runs on its own: when a piece has had its time, the next comes on (Pause stops
       it). Changing piece is a cut to black and a slow push-in. Mounted on wide screens when screen + reel fit the height;
       otherwise the stacked screenings stay. */
(function () {
  var work = document.querySelector('.work'); if (!work) return;
  var cases = [].slice.call(work.querySelectorAll('.case')), N = cases.length; if (!N) return;
  var wide = matchMedia('(min-width:1024px) and (min-height:620px)'), still = matchMedia('(prefers-reduced-motion: reduce)');
  var INTRO = .55, SEG = .72, TR = .42, HOLD = .42;          // in screens of scroll
  var PADV = 28, GAP = 24;                                    // pin breathing room, film to facts
  var SPRING = 9, DWELL = 90;                                 // glide stiffness (1/s), pointer dwell before gliding (ms)
  var homes = cases.map(function (c) { return { media: c.querySelector('.case-media'), box: c.querySelector('.case-a') }; });
  var links = cases.map(function (c) { var a = c.querySelector('.case-link'); return a ? a.getAttribute('href') : '#'; });
  var on = false, pin, index, rail, fill, knob, side, stage, facts, blade, layers = [], dims = [], vids = [], cards = [];
  var thumbs = [], bars = [];
  var vh = innerHeight, navH = 61, geo = { s0: 1, tx: 0, ty: 0 }, rowsY = [], hov = -1, act = -1, face = -1, ticking = false, shown = [];
  var sp = null, aimT = 0, real = false, px = -1, py = -1, mute = -1, inView = false, barRaf = 0;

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
    layers = []; dims = []; vids = []; cards = []; thumbs = []; bars = [];
    homes.forEach(function (h, i) {
      var L = el('div', 'th-layer', stage); L.style.zIndex = i + 1; L.appendChild(h.media);
      dims.push(el('div', 'th-dim', L)); layers.push(L);
      var v = h.media.querySelector('video'); vids.push(v);
      if (v) v.addEventListener('play', guard);
      // the still thumbnail (approved cover frame) and the progress line of the film on stage
      var src = cases[i].getAttribute('data-thumb'), t = null;
      if (src) {
        t = el('span', 'th-thumb'); t.setAttribute('aria-hidden', 'true');
        var im = el('img', '', el('span', 'th-tf', t)); im.alt = ''; im.width = 256; im.height = 144; im.decoding = 'async'; im.src = src;
        bars[i] = el('i', '', el('span', 'th-bar', t));
        h.box.insertBefore(t, h.box.firstChild);
      }
      thumbs.push(t);
    });
    blade = el('div', 'th-blade', stage);
    facts = el('div', 'th-facts', side); facts.setAttribute('aria-hidden', 'true');
    cases.forEach(function (c, i) { cards.push(facts.appendChild(fact(c, i))); });
    work.appendChild(pin); work.classList.add('th'); if (thumbs.some(Boolean)) work.classList.add('thv');
    cases.forEach(function (c, i) {
      c.addEventListener('pointermove', rowMove); c.addEventListener('mouseleave', rowLeave);
      c.addEventListener('focusin', rowFocus); c.addEventListener('focusout', unpeek);
      c._i = i;
    });
    act = -1; hov = -1; face = -1;
    if (!measure()) { unmount(); return; }
    render();
  }

  function unmount() {
    on = false; halt();
    cases.forEach(function (c, i) {
      c.removeEventListener('pointermove', rowMove); c.removeEventListener('mouseleave', rowLeave);
      c.removeEventListener('focusin', rowFocus); c.removeEventListener('focusout', unpeek);
      c.classList.remove('on', 'hv'); c.style.opacity = ''; c.style.transform = '';
      if (thumbs[i]) thumbs[i].remove();
      homes[i].box.appendChild(homes[i].media); work.appendChild(c);
      if (vids[i]) { vids[i].removeEventListener('play', guard); vids[i].style.removeProperty('--kb'); }
    });
    thumbs = []; bars = [];
    if (pin) pin.remove();
    work.classList.remove('th', 'thv'); work.style.height = '';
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

  // ---- pointer, focus and the glide
  // a row counts as entered only when the mouse itself moved (the page scrolling under a still pointer does not count)
  addEventListener('pointermove', function (e) {
    real = e.pointerType === 'mouse' && (e.clientX !== px || e.clientY !== py);
    px = e.clientX; py = e.clientY;
  }, { capture: true, passive: true });
  function rowMove(e) {
    if (!real) return;
    var i = e.currentTarget._i;
    if (i === mute || i === hov) return;
    peek(i); aim(i);
  }
  function rowLeave(e) { var i = e.currentTarget._i; if (mute === i) mute = -1; unpeek(e); }
  function rowFocus(e) { var i = e.currentTarget._i; peek(i); halt(); seek(i); }
  function aim(i) { clearTimeout(aimT); aimT = setTimeout(function () { if (hov === i) seek(i); }, DWELL); }

  function sEnd() { return INTRO + (N - 1) * SEG + HOLD; }
  function sNow() { return (navH - work.getBoundingClientRect().top) / vh; }
  // the resting point of a chapter: the end of its still stretch (a scroll down starts the next curtain); the last one
  // rests at the very end of the theatre, so the next scroll leaves it
  function chapterY(i) {
    var u = i < N - 1 ? i * SEG + (1 - TR) * SEG - .05 : (N - 1) * SEG + HOLD - .03;
    return work.getBoundingClientRect().top + scrollY - navH + (INTRO + u) * vh;
  }
  function seek(i) {
    if (!on) return;
    var s = sNow();
    if (document.activeElement !== cases[i].querySelector('.case-link') && (s < .12 || s > sEnd())) return;  // pointer: only while engaged
    var to = Math.max(0, Math.min(chapterY(i), document.documentElement.scrollHeight - innerHeight));
    if (Math.abs(to - scrollY) < 2) return;
    if (!sp) { sp = { y: scrollY, v: 0, to: to, t: performance.now() }; requestAnimationFrame(step); } else sp.to = to;
  }
  // critically damped spring, solved exactly per frame (stable for any frame time, retargets without a jolt)
  function step(now) {
    if (!sp) return;
    var dt = Math.min(.05, Math.max(0, (now - sp.t) / 1000)); sp.t = now;
    var x0 = sp.y - sp.to, c = sp.v + SPRING * x0, e = Math.exp(-SPRING * dt);
    sp.y = sp.to + (x0 + c * dt) * e; sp.v = (sp.v - SPRING * c * dt) * e;
    var done = Math.abs(sp.y - sp.to) < .5 && Math.abs(sp.v) < 6;
    if (done) sp.y = sp.to;
    window.scrollTo({ top: sp.y, left: 0, behavior: 'instant' });
    if (done) { sp = null; return; }
    requestAnimationFrame(step);
  }
  function halt() { sp = null; clearTimeout(aimT); }
  // the visitor takes over: stop gliding, and let the scroll drive the stage again
  function takeover() {
    if (!on) return;
    halt();
    if (hov >= 0) { mute = hov; unpeek(); }
  }
  addEventListener('wheel', takeover, { passive: true });
  addEventListener('touchstart', takeover, { passive: true });
  addEventListener('pointerdown', function (e) { if (on && sp && !(e.target.closest && e.target.closest('.th-index'))) halt(); }, true);
  addEventListener('keydown', function (e) {
    if (/^(ArrowUp|ArrowDown|PageUp|PageDown|Home|End| |Spacebar)$/.test(e.key)) takeover();
  }, true);

  function peek(i) {
    if (i === hov) return;
    layers.forEach(function (L) { L.classList.remove('pk', 'pko'); });
    hov = i; layers[i].classList.add('pk');
    cases.forEach(function (c, k) { c.classList.toggle('hv', k === i); });
    render();
  }
  function unpeek(e) {
    if (hov < 0) return;
    if (e && e.relatedTarget && e.currentTarget && e.currentTarget.contains && e.currentTarget.contains(e.relatedTarget)) return;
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
    if (cur !== face) {
      face = cur; cards.forEach(function (f, i) { f.classList.toggle('on', i === cur); });
      cases.forEach(function (c, i) { c.classList.toggle('lit', i === cur); });
    }
    stage.setAttribute('href', links[cur]);
    play(hov >= 0 ? [hov] : (t > 0 ? [k, k + 1] : [k]));
    if (!barRaf && inView) barRaf = requestAnimationFrame(tickBars);
  }

  // the progress line under the thumbnail of the film on stage
  function tickBars() {
    barRaf = 0; if (!on || !inView) return;
    for (var i = 0; i < N; i++) {
      var b = bars[i]; if (!b) continue;
      var v = vids[i], p = i === face && v && v.duration ? v.currentTime / v.duration : 0;
      var val = 'scaleX(' + p.toFixed(4) + ')';
      if (b._v !== val) { b._v = val; b.style.transform = val; }
    }
    barRaf = requestAnimationFrame(tickBars);
  }
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (es) { inView = es[0].isIntersecting; if (inView && on && !barRaf) barRaf = requestAnimationFrame(tickBars); }).observe(work);
  } else inView = true;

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

(function () {
  var sec = document.querySelector('.pg7'); if (!sec) return;
  var list = sec.querySelector('.pg-list'), pcs = [].slice.call(sec.querySelectorAll('.pc')), N = pcs.length; if (!N) return;
  var wide = matchMedia('(min-width:1024px)'), still = matchMedia('(prefers-reduced-motion: reduce)');
  var PAD = 32, SGAP = 16, TGAP = 12, BAR = 10, MINW = 480, MINP = 300, INTENT = 220;
  // the reel runs on its own (Erick, Dec 2026: "uma esteira", like Netflix's trailers): when the film on the screen ends,
  // the next piece comes on. The films are 6-7 s loops, so each piece stays at least SHOW seconds (whole passes of
  // its film, 2 for every current piece) to give the credits time to be read; Pause stops the reel (WCAG 2.2.2)
  var SHOW = 10;
  var homes = pcs.map(function (p) { return { media: p.querySelector('.pc-media'), cr: p.querySelector('.pc-cr') }; });
  var on = false, room, left, scr, amb, ctx, screen, reel, panel, pp, layers = [], vids = [], tabs = [], bars = [], creds = [];
  var cur = -1, pass = 0, paused = false, inView = false, raf = 0, ambT = 0, hoverT = 0, offT = 0, io = null;
  var ICON_PAUSE = '<svg viewBox="0 0 12 12" width="12" height="12" aria-hidden="true"><rect x="1.5" y="1" width="3" height="10" rx=".6" fill="currentColor"/><rect x="7.5" y="1" width="3" height="10" rx=".6" fill="currentColor"/></svg>';
  var ICON_PLAY = '<svg viewBox="0 0 12 12" width="12" height="12" aria-hidden="true"><path d="M2.5 1.2v9.6c0 .5.5.8.9.5l7.6-4.8a.6.6 0 0 0 0-1L3.4.7c-.4-.3-.9 0-.9.5z" fill="currentColor"/></svg>';

  function el(tag, cls, parent) { var e = document.createElement(tag); if (cls) e.className = cls; if (parent) parent.appendChild(e); return e; }

  function mount() {
    on = true; paused = still.matches;
    room = el('div', 'pg-room');
    left = el('div', 'pg-left', room);
    scr = el('div', 'pg-scr', left);
    amb = el('canvas', 'pg-amb', scr); amb.width = 40; amb.height = 32; amb.setAttribute('aria-hidden', 'true');
    ctx = amb.getContext('2d');
    screen = el('div', 'pg-screen', scr); screen.setAttribute('aria-hidden', 'true');
    reel = el('div', 'pg-reel', left); reel.setAttribute('role', 'tablist');
    reel.setAttribute('aria-label', sec.getAttribute('data-list') || 'Choose a piece');
    panel = el('div', 'pg-panel', room); panel.id = 'pg-panel'; panel.setAttribute('role', 'tabpanel');
    var stack = el('div', 'pg-creds', panel);
    pp = el('button', 'pg-pp', panel); pp.type = 'button';
    layers = []; vids = []; tabs = []; bars = []; creds = [];
    homes.forEach(function (h, i) {
      var L = el('div', 'pg-layer', screen); L.appendChild(h.media); layers.push(L);
      var v = h.media.querySelector('video'); vids.push(v);
      if (v) { v.loop = false; v.addEventListener('play', guard); v.addEventListener('ended', ended); }
      stack.appendChild(h.cr); creds.push(h.cr);
      var t = el('button', 'pg-tab', reel); t.type = 'button'; t.id = 'pg-tab-' + (i + 1);
      t.setAttribute('role', 'tab'); t.setAttribute('aria-controls', 'pg-panel');
      t.setAttribute('aria-label', h.cr.querySelector('.pc-t').textContent.trim());
      var f = el('span', 'pg-tf', t), im = el('img', '', f);
      im.alt = ''; im.width = 480; im.height = 384; im.decoding = 'async'; im.src = pcs[i].getAttribute('data-still');
      bars.push(el('i', '', el('span', 'pg-bar', t)));
      t._i = i; tabs.push(t);
      t.addEventListener('click', pickEv);
      t.addEventListener('pointerenter', intent); t.addEventListener('pointerleave', noIntent);
    });
    reel.addEventListener('keydown', keys);
    pp.addEventListener('click', toggle);
    list.parentNode.insertBefore(room, list); list.hidden = true;
    sec.classList.add('room', 'cut');
    cur = -1; pick(0);
    io = 'IntersectionObserver' in window ? new IntersectionObserver(function (es) { inView = es[0].isIntersecting; sync(); }, { threshold: .2 }) : null;
    if (io) io.observe(scr); else inView = true;
    if (!measure()) { unmount(); return; }
    requestAnimationFrame(function () { requestAnimationFrame(function () { sec.classList.remove('cut'); }); });
    sync();
  }

  function unmount() {
    on = false; if (io) io.disconnect(); io = null; cancelAnimationFrame(raf); raf = 0; clearTimeout(hoverT);
    homes.forEach(function (h, i) {
      pcs[i].insertBefore(h.media, pcs[i].firstChild); pcs[i].appendChild(h.cr);
      h.cr.classList.remove('on');
      var v = vids[i];
      if (v) {
        v.removeEventListener('play', guard); v.removeEventListener('ended', ended); v.loop = true;
        if (v.ended) { try { v.currentTime = 0; } catch (e) { /* not seekable */ } var p = v.play(); if (p && p.catch) p.catch(function () {}); }
      }
    });
    if (room) room.remove();
    list.hidden = false; sec.classList.remove('room', 'cut');
  }

  // screen + reel must fit the height of the screen (with breathing room); the screen gives up width before the room gives up
  function measure() {
    room.style.removeProperty('--sw');
    var nav = document.querySelector('.hnav'), navH = nav ? nav.offsetHeight : 61;
    var cw = room.clientWidth, gap = parseFloat(getComputedStyle(room).columnGap) || 64;
    var col8 = (cw - 11 * 24) / 12 * 8 + 7 * 24;
    var avail = innerHeight - navH - 2 * PAD;
    // height of the left column = W * 4/5 (screen) + SGAP + ((W - 4 * TGAP) / 5) * 4/5 (reel) + BAR
    var W = Math.floor((avail - SGAP - BAR + .64 * TGAP) / .96);
    W = Math.min(W, col8, cw - gap - MINP);
    if (W < MINW) return false;
    room.style.setProperty('--sw', W + 'px');
    return panel.scrollHeight <= left.offsetHeight + 2;
  }

  function load(v) { if (v && !v.src && v.getAttribute('data-src')) { v.src = v.getAttribute('data-src'); v.preload = 'auto'; } }
  function guard(e) { var k = vids.indexOf(e.target); if (on && (k !== cur || paused || !inView)) e.target.pause(); }
  function sync() {
    if (!on) return;
    vids.forEach(function (v, k) {
      if (!v) return;
      if (k === cur && inView) {
        load(v);
        if (!paused) { var p = v.play(); if (p && p.catch) p.catch(function () {}); } else if (!v.paused) v.pause();
      } else if (!v.paused) v.pause();
    });
    pp.innerHTML = (paused ? ICON_PLAY : ICON_PAUSE) + '<span>' + (paused ? sec.getAttribute('data-play') : sec.getAttribute('data-pause')) + '</span>';
    if (inView && !raf) raf = requestAnimationFrame(loop);
  }

  function pick(i) {
    if (i === cur) return;
    var prev = cur; cur = i; pass = 0;
    tabs.forEach(function (t, k) { var s = k === i; t.setAttribute('aria-selected', s ? 'true' : 'false'); t.tabIndex = s ? 0 : -1; t.classList.toggle('on', s); });
    panel.setAttribute('aria-labelledby', tabs[i].id);
    creds.forEach(function (c, k) { c.classList.toggle('on', k === i); });
    // a cut to black: the outgoing film goes out, the incoming one comes up from black with a slow push-in
    clearTimeout(offT);
    layers.forEach(function (L, k) { L.classList.remove('off'); L.classList.toggle('on', k === i); if (k === prev) L.classList.add('off'); });
    offT = setTimeout(function () { layers.forEach(function (L) { L.classList.remove('off'); }); }, 400);
    var v = vids[i]; if (v && v.readyState > 0) { try { v.currentTime = 0; } catch (e) { /* not seekable yet */ } }
    bars.forEach(function (b) { b._v = ''; b.style.transform = 'scaleX(0)'; });
    paint(true);
    sync();
  }
  // the film ended: another pass of the same film until it has had SHOW seconds, then the next piece (from the last,
  // back to the first). A keyboard user moving through the reel holds it (WAI carousel pattern): the film loops
  function passes(v) { return v && v.duration ? Math.max(1, Math.ceil((SHOW - .25) / v.duration)) : 1; }
  function held() {
    var a = document.activeElement;
    if (tabs.indexOf(a) < 0) return false;
    try { return a.matches(':focus-visible'); } catch (e) { return true; }
  }
  function ended(e) {
    var v = e.target;
    if (!on || vids.indexOf(v) !== cur || paused || !inView) return;
    pass++;
    if (pass < passes(v) || held()) {
      pass = Math.min(pass, passes(v) - 1);
      try { v.currentTime = 0; } catch (x) { /* not seekable */ }
      var p = v.play(); if (p && p.catch) p.catch(function () {});
      return;
    }
    pick((cur + 1) % N);
  }
  function pickEv(e) { clearTimeout(hoverT); pick(e.currentTarget._i); }
  // the pointer resting on a poster for a moment chooses it (intent, not a sweep)
  function intent(e) {
    if (e.pointerType !== 'mouse') return;
    var i = e.currentTarget._i; clearTimeout(hoverT);
    hoverT = setTimeout(function () { pick(i); }, INTENT);
  }
  function noIntent() { clearTimeout(hoverT); }
  function keys(e) {
    var k = tabs.indexOf(document.activeElement); if (k < 0) return;
    var n = e.key === 'ArrowRight' ? k + 1 : e.key === 'ArrowLeft' ? k - 1 : e.key === 'Home' ? 0 : e.key === 'End' ? N - 1 : null;
    if (n === null) return;
    e.preventDefault(); n = (n + N) % N; tabs[n].focus(); pick(n);
  }
  function toggle() { paused = !paused; sync(); }

  // ambient light: the film's own colours, a few times a second, smoothed in time (the canvas keeps part of the last
  // frame), scaled up and blurred behind the screen; still (the poster's colours) when paused or with reduced motion
  function paint(fromStill) {
    if (!ctx) return;
    var im = tabs[cur] && tabs[cur].querySelector('img');
    if (fromStill && im && im.complete && im.naturalWidth) {
      ctx.globalAlpha = (paused || still.matches) ? 1 : .35; ctx.drawImage(im, 0, 0, 40, 32);
    } else if (fromStill && im) im.addEventListener('load', function () { paint(true); }, { once: true });
  }
  function loop(now) {
    raf = 0; if (!on || !inView) return;
    var v = vids[cur];
    if (!paused && !still.matches && v && v.readyState >= 2 && now - ambT > 80) {
      ambT = now; ctx.globalAlpha = .2; ctx.drawImage(v, 0, 0, 40, 32);
    }
    for (var k = 0; k < N; k++) {
      // the poster's line fills over the piece's whole time on screen, so it shows when the next one comes on
      var b = bars[k], p = k === cur && v && v.duration ? Math.min(1, (pass * v.duration + v.currentTime) / (passes(v) * v.duration)) : 0;
      var val = 'scaleX(' + p.toFixed(4) + ')';
      if (b._v !== val) { b._v = val; b.style.transform = val; }
    }
    raf = requestAnimationFrame(loop);
  }

  // the nav takes the room's colours while the dark section is under it (all widths, room mounted or not)
  var nav = document.querySelector('.hnav'), dk = false, dkT = false;
  function dark() {
    dkT = false; if (!nav) return;
    var r = sec.getBoundingClientRect(), line = nav.offsetHeight / 2, d = r.top <= line && r.bottom >= line;
    if (d !== dk) { dk = d; document.body.classList.toggle('dk', d); }
  }
  addEventListener('scroll', function () { if (!dkT) { dkT = true; requestAnimationFrame(dark); } }, { passive: true });
  addEventListener('resize', dark); dark();

  function decide() {
    var want = wide.matches;
    if (want && !on) mount(); else if (!want && on) unmount(); else if (on && !measure()) unmount();
  }
  var rt; addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(decide, 150); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { if (on && !measure()) unmount(); });
  if (still.addEventListener) still.addEventListener('change', function () { if (on) { paused = still.matches; sync(); paint(true); } });
  decide();
})();
