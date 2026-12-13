/* v5: the nav marks the section on screen (scrollspy for Work / Playground / About). */
(function () {
  var links = [].slice.call(document.querySelectorAll('.hnav-l[href^="#"]'));
  var secs = links.map(function (a) { return document.querySelector(a.getAttribute('href')); });
  function upd() {
    var y = innerHeight * .35, cur = -1;
    secs.forEach(function (s, i) { if (s && s.getBoundingClientRect().top <= y) cur = i; });
    links.forEach(function (a, i) { if (i === cur) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
  }
  addEventListener('scroll', upd, { passive: true }); upd();
})();
