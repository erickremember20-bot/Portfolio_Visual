/* v4: the work index. On wide screens each case's film moves into one sticky preview pane; the row under the
   pointer, keyboard focus or (while scrolling) the screen's reading line is the one that plays. */
(function () {
  if (!matchMedia('(min-width:1024px)').matches) return;
  var work = document.querySelector('.work'); if (!work) return;
  var cases = [].slice.call(work.querySelectorAll('.case')); if (!cases.length) return;
  var pv = document.createElement('div'); pv.className = 'pv'; pv.setAttribute('aria-hidden', 'true');
  var media = cases.map(function (c) { var m = c.querySelector('.case-media'); pv.appendChild(m); return m; });
  work.appendChild(pv); document.body.classList.add('idx');
  var cur = -1, pinned = false;
  function set(i) {
    if (i === cur) return; cur = i;
    cases.forEach(function (c, k) { c.classList.toggle('on', k === i); });
    media.forEach(function (m, k) {
      m.classList.toggle('on', k === i);
      var v = m.querySelector('video'); if (!v) return;
      if (k === i) { if (!v.src && v.dataset.src) v.src = v.dataset.src; var p = v.play(); if (p && p.catch) p.catch(function () {}); }
      else v.pause();
    });
  }
  cases.forEach(function (c, k) {
    c.addEventListener('mouseenter', function () { pinned = true; set(k); });
    c.addEventListener('focusin', function () { pinned = true; set(k); });
  });
  work.addEventListener('mouseleave', function () { pinned = false; });
  function onScroll() {
    if (pinned) return;
    var y = innerHeight * .45, best = 0;
    cases.forEach(function (c, k) { if (c.getBoundingClientRect().top < y) best = k; });
    set(best);
  }
  addEventListener('scroll', onScroll, { passive: true }); set(0); onScroll();
})();
