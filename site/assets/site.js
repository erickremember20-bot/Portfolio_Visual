(function(){
  window.__rv=1;
  var root=document.documentElement;
  function fit(){var w=window.innerWidth;root.style.setProperty('--z',w>=1024&&w<1400?(w/1400).toFixed(4):1)}
  fit();window.addEventListener('resize',fit);

  // back to top
  var top=document.querySelector('.totop');
  function onScroll(){top&&top.classList.toggle('on',window.scrollY>600)}
  window.addEventListener('scroll',onScroll,{passive:true});onScroll();
  top&&top.addEventListener('click',function(){window.scrollTo({top:0,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'})});

  // copy e-mail
  var toast=document.querySelector('.toast'),tid;
  function say(){if(!toast)return;toast.classList.add('on');clearTimeout(tid);tid=setTimeout(function(){toast.classList.remove('on')},2200)}
  document.querySelectorAll('[data-copy]').forEach(function(b){b.addEventListener('click',function(){
    var v=b.getAttribute('data-copy');
    if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(v).then(say,function(){location.href='mailto:'+v})}
    else{var t=document.createElement('textarea');t.value=v;t.setAttribute('readonly','');t.style.position='fixed';t.style.opacity='0';document.body.appendChild(t);t.select();
      try{document.execCommand('copy');say()}catch(e){location.href='mailto:'+v}document.body.removeChild(t)}
  })});

  // videos: load when near the viewport, pause when away
  var still=matchMedia('(prefers-reduced-motion: reduce)').matches;
  var vids=[].slice.call(document.querySelectorAll('video[data-src]'));
  if('IntersectionObserver' in window){
    var io=new IntersectionObserver(function(es){es.forEach(function(e){var v=e.target;
      if(e.isIntersecting){if(!v.src){v.src=v.getAttribute('data-src');v.preload='auto'}if(!still){var p=v.play();p&&p.catch&&p.catch(function(){})}}
      else if(v.src){v.pause()}})},{rootMargin:'300px 0px'});
    vids.forEach(function(v){io.observe(v)});
  }else{vids.forEach(function(v){v.src=v.getAttribute('data-src');if(still)v.removeAttribute('autoplay')})}

  // scroll reveal (Home): 14px rise, 480ms, 60ms stagger for items entering together, once
  var rv=[].slice.call(document.querySelectorAll('.reveal'));
  if(rv.length){
    if(still||!('IntersectionObserver' in window)){rv.forEach(function(el){el.classList.add('in')})}
    else{var ro=new IntersectionObserver(function(es){var n=0;es.forEach(function(e){if(!e.isIntersecting)return;var el=e.target;
        el.style.setProperty('--rd',Math.min(n++,4)*60+'ms');el.classList.add('in');ro.unobserve(el)})},{rootMargin:'0px 0px -6% 0px',threshold:0.06});
      rv.forEach(function(el){ro.observe(el)})}
  }

  // image lightbox (case pages)
  var lb=document.querySelector('.lb');
  var zooms=[].slice.call(document.querySelectorAll('img[data-zoom]'));
  if(lb&&zooms.length){
    var big=lb.querySelector('img'),x=lb.querySelector('.lb-x'),last=null;
    function open(img){last=img;big.src=img.currentSrc||img.src;big.alt=img.alt;lb.hidden=false;
      document.body.classList.add('lb-open');
      requestAnimationFrame(function(){lb.classList.add('on');x.focus()});
      function center(){lb.scrollLeft=Math.max(0,(lb.scrollWidth-lb.clientWidth)/2)}big.complete?center():big.onload=center}
    function close(){lb.classList.remove('on');document.body.classList.remove('lb-open');
      setTimeout(function(){lb.hidden=true;big.removeAttribute('src')},250);last&&last.focus()}
    zooms.forEach(function(img){img.setAttribute('tabindex','0');img.setAttribute('role','button');img.setAttribute('aria-haspopup','dialog');
      img.addEventListener('click',function(){open(img)});
      img.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();open(img)}})});
    lb.addEventListener('click',function(e){if(e.target!==big)close()});
    document.addEventListener('keydown',function(e){if(!lb.classList.contains('on'))return;if(e.key==='Escape')close();
      else if(e.key==='Tab'){e.preventDefault();x.focus()}});
  }

  // current section in the menus (desktop row and mobile strip)
  var links=[].slice.call(document.querySelectorAll('.menu-link,.mnav-link,.hnav-l[href^="#"]'));
  if(links.length&&'IntersectionObserver' in window){
    var byId={};links.forEach(function(a){var id=a.getAttribute('href').slice(1);(byId[id]=byId[id]||[]).push(a)});
    var so=new IntersectionObserver(function(es){es.forEach(function(e){if(!e.isIntersecting)return;
      var mob=e.target.id.indexOf('m-')===0;
      links.forEach(function(a){if((a.classList.contains('mnav-link'))===mob)a.removeAttribute('aria-current')});
      (byId[e.target.id]||[]).forEach(function(a){a.setAttribute('aria-current','true');
        if(mob){var row=a.parentNode;row.scrollTo({left:a.offsetLeft-row.clientWidth/2+a.clientWidth/2,behavior:'smooth'})}})})},{rootMargin:'-45% 0px -50% 0px'});
    Object.keys(byId).forEach(function(id){var s=document.getElementById(id);s&&so.observe(s)});
  }

  // reading progress (mobile case strip) and compact bar (mobile Home)
  var prog=document.querySelector('.mnav-progress'),mbar=document.querySelector('.mbar'),mhead=document.querySelector('.view-m header');
  var rprog=document.querySelector('.rprog'),hnav=document.querySelector('.hnav'),work=document.getElementById('work');
  function onScroll2(){
    var hh=document.documentElement.scrollHeight-innerHeight,pp=hh>0?Math.min(1,scrollY/hh):0;
    if(prog)prog.style.setProperty('--p',pp);
    if(rprog)rprog.style.setProperty('--p',pp);
    if(hnav){hnav.classList.toggle('on',scrollY>8);
      if(work&&scrollY<work.offsetTop-innerHeight*.5)hnav.querySelectorAll('[aria-current]').forEach(function(a){if(a.classList.contains('hnav-l'))a.removeAttribute('aria-current')})}
    if(mbar&&mhead){mbar.classList.toggle('on',scrollY>mhead.offsetTop+mhead.offsetHeight)}
  }
  window.addEventListener('scroll',onScroll2,{passive:true});onScroll2();

  // GA4 events: contact intent and engagement (page_path on all; case on case pages)
  var CASE=document.body.getAttribute('data-case')||'';
  function track(n){if(typeof gtag!=='function')return;var p={page_path:location.pathname};if(CASE)p.case=CASE;gtag('event',n,p)}
  document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a,button');if(!a)return;
    var h=a.getAttribute('href')||'';
    if(h.indexOf('linkedin.com')>-1)track('click_linkedin');
    else if(a.hasAttribute('data-copy')||h.indexOf('mailto:')===0)track('click_contato');
    else if(h.indexOf('drive.google.com')>-1||/\.pdf($|[?#])/.test(h))track('download_curriculo');
  },true);
  if(CASE){
    // the cover video is the first video of each layout (desktop / mobile); count its first play once
    var played=false;
    document.querySelectorAll('.view').forEach(function(view){var v=view.querySelector('video');
      v&&v.addEventListener('play',function(){if(!played){played=true;track('video_capa_play')}})});
    var marks={50:false,90:false};
    function depth(){var h=document.documentElement.scrollHeight-innerHeight;if(h<=0)return;var r=scrollY/h*100;
      [50,90].forEach(function(m){if(!marks[m]&&r>=m){marks[m]=true;track('scroll_'+m)}})}
    window.addEventListener('scroll',depth,{passive:true});
  }
})();
