/* TASTE test layer for v2.html: the hero entrance and the two dealt moments. */
(function () {
  var b = document.body, rm = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  // hero entrance, once on load
  function go() { b.classList.add('go'); }
  if (rm) go(); else if (document.fonts && document.fonts.ready) {
    var t = setTimeout(go, 600); document.fonts.ready.then(function () { clearTimeout(t); requestAnimationFrame(go); });
  } else requestAnimationFrame(go);
  if (rm) return;
  // word-highlight on the closing line
  var line = document.querySelector('.contact-t'), words = [];
  if (line) {
    var txt = line.textContent; line.setAttribute('aria-label', txt); line.textContent = '';
    txt.split(/(\s+)/).forEach(function (w) {
      if (/^\s+$/.test(w)) { line.appendChild(document.createTextNode(w)); return; }
      var s = document.createElement('span'); s.className = 'w'; s.setAttribute('aria-hidden', 'true'); s.textContent = w;
      line.appendChild(s); words.push(s);
    });
  }
  // v6 keeps two moments (the case theatre + this line), so its About photos stay in colour
  var photos = b.classList.contains('v6') ? [] : [].slice.call(document.querySelectorAll('.ph img'));
  var tick = false;
  function frame() {
    tick = false;
    var vh = innerHeight;
    if (line) { // lit from the moment the line enters the lower fifth to when it reaches 45% of the screen
      var r = line.getBoundingClientRect(), p = (vh * .9 - r.top) / (vh * .45);
      var n = Math.round(Math.max(0, Math.min(1, p)) * words.length);
      for (var i = 0; i < words.length; i++) words[i].classList.toggle('on', i < n);
    }
    photos.forEach(function (im) { // grey below the fold, full colour by the time it reaches 60% of the screen
      var r = im.getBoundingClientRect(), p = (vh - r.top) / (vh * .55);
      im.style.setProperty('--g', (1 - Math.max(0, Math.min(1, p))).toFixed(3));
    });
  }
  function on() { if (!tick) { tick = true; requestAnimationFrame(frame); } }
  addEventListener('scroll', on, { passive: true }); addEventListener('resize', on); frame();
})();
