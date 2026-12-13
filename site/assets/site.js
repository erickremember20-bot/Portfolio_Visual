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

  // image lightbox (case pages). On desktop, with the case motion layer on, the picture grows out of its place in
  // the page (its exact crop and rounded frame) into the lightbox, and flies back when it closes.
  var lb=document.querySelector('.lb');
  var zooms=[].slice.call(document.querySelectorAll('img[data-zoom]'));
  if(lb&&zooms.length){
    var big=lb.querySelector('img'),x=lb.querySelector('.lb-x'),last=null,EZ='cubic-bezier(.22,1,.36,1)';
    function canFly(){return root.classList.contains('cm')&&innerWidth>=1024&&!still&&!!big.animate}
    function frameOf(img){var a=img.parentElement;
      while(a&&a!==document.body){if(getComputedStyle(a).overflow!=='visible')break;a=a.parentElement}
      if(!a||a===document.body)a=img;
      var r=a.getBoundingClientRect(),k=a.offsetWidth?r.width/a.offsetWidth:1;
      return {r:r,rad:(parseFloat(getComputedStyle(a).borderTopLeftRadius)||0)*k}}
    function pose(img){ // transform and clip that lay the big picture exactly over the thumbnail as it is drawn
      var B=big.getBoundingClientRect(),f=frameOf(img),T=f.r,ir=img.getBoundingClientRect();
      var nw=img.naturalWidth||B.width,nh=img.naturalHeight||B.height,fit=getComputedStyle(img).objectFit;
      var sc=fit==='contain'?Math.min(ir.width/nw,ir.height/nh):fit==='cover'?Math.max(ir.width/nw,ir.height/nh):0;
      var F=sc?{x:ir.left+(ir.width-nw*sc)/2,y:ir.top+(ir.height-nh*sc)/2,w:nw*sc,h:nh*sc}:{x:ir.left,y:ir.top,w:ir.width,h:ir.height};
      var s=F.w/B.width,sy=F.h/B.height;
      var c=[Math.max(0,(T.top-F.y)/sy),Math.max(0,(F.x+F.w-T.right)/s),Math.max(0,(F.y+F.h-T.bottom)/sy),Math.max(0,(T.left-F.x)/s)];
      return {t:'translate('+(F.x-B.left)+'px,'+(F.y-B.top)+'px) scale('+s+','+sy+')',
        c:'inset('+c.map(function(v){return v.toFixed(2)+'px'}).join(' ')+' round '+(f.rad/s).toFixed(2)+'px)'}}
    var FULL='inset(0px 0px 0px 0px round 12px)';
    function stop(){[big,lb,x].forEach(function(el){el.getAnimations&&el.getAnimations().forEach(function(a){a.cancel()})});
      zooms.forEach(function(z){z.style.visibility=''})}
    function shut(){stop();lb.classList.remove('on','flip');document.body.classList.remove('lb-open');lb.hidden=true;big.removeAttribute('src');
      big.style.transformOrigin='';last&&last.focus({preventScroll:true})}
    function open(img){stop();last=img;big.src=img.currentSrc||img.src;big.alt=img.alt;lb.hidden=false;
      document.body.classList.add('lb-open');
      if(canFly()&&img.complete&&big.complete&&big.naturalWidth){
        lb.classList.add('flip','on');x.focus({preventScroll:true});
        var p=pose(img);img.style.visibility='hidden';big.style.transformOrigin='0 0';
        var a=big.animate([{transform:p.t,clipPath:p.c},{transform:'none',clipPath:FULL}],{duration:620,easing:EZ});
        lb.animate([{backgroundColor:'rgba(35,35,35,0)'},{backgroundColor:'rgba(35,35,35,.92)'}],{duration:460,easing:'ease-out'});
        x.animate([{opacity:0},{opacity:1}],{duration:260,delay:300,fill:'backwards'});
        a.onfinish=function(){img.style.visibility=''};
        return}
      requestAnimationFrame(function(){lb.classList.add('on');x.focus()});
      function center(){lb.scrollLeft=Math.max(0,(lb.scrollWidth-lb.clientWidth)/2)}big.complete?center():big.onload=center}
    function close(){
      if(lb.classList.contains('flip')&&last&&canFly()){var r=frameOf(last).r;
        if(r.bottom>0&&r.top<innerHeight&&r.width>0){stop();
          var p=pose(last);last.style.visibility='hidden';
          var a=big.animate([{transform:'none',clipPath:FULL},{transform:p.t,clipPath:p.c}],{duration:480,easing:EZ,fill:'forwards'});
          lb.animate([{backgroundColor:'rgba(35,35,35,.92)'},{backgroundColor:'rgba(35,35,35,0)'}],{duration:420,easing:'ease-in',fill:'forwards'});
          x.animate([{opacity:1},{opacity:0}],{duration:140,fill:'forwards'});
          a.onfinish=shut;return}}
      if(lb.classList.contains('flip')){shut();return}
      lb.classList.remove('on');document.body.classList.remove('lb-open');
      setTimeout(function(){lb.hidden=true;big.removeAttribute('src')},250);last&&last.focus()}
    zooms.forEach(function(img){img.setAttribute('tabindex','0');img.setAttribute('role','button');img.setAttribute('aria-haspopup','dialog');
      img.addEventListener('click',function(){open(img)});
      img.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();open(img)}})});
    lb.addEventListener('click',function(e){if(e.target!==big)close()});
    document.addEventListener('keydown',function(e){if(!lb.classList.contains('on'))return;if(e.key==='Escape')close();
      else if(e.key==='Tab'){e.preventDefault();x.focus()}});
  }

  // page to page: when a case film is clicked (Home theatre or chapters, or a project card on a case page), that film
  // takes the shared name so the browser grows it into the next page's cover; the head script names the cover there
  var lastA=null;
  document.addEventListener('click',function(e){lastA=e.target.closest?e.target.closest('a[href]'):null},true);
  var named=null;
  function unname(){if(named){named.style.viewTransitionName='';named=null}}
  addEventListener('pageswap',function(e){
    unname();
    if(!e.viewTransition||!e.activation||!e.activation.entry)return;
    var to=new URL(e.activation.entry.url),el=null;
    if(lastA&&to.origin===location.origin&&lastA.href.split('#')[0]===to.href.split('#')[0]&&/\.html$/.test(to.pathname)){
      var th=lastA.closest('.work')&&document.querySelector('.work.th .th-stage');
      if(th)el=th;
      else if(lastA.closest('.case'))el=lastA.closest('.case').querySelector('.case-media');
      else if(lastA.closest('section[id$="ver-mais"]')){var m=lastA.querySelector('[data-m="media"]');
        while(m&&m!==lastA&&getComputedStyle(m).overflow==='visible')m=m.parentElement;el=m!==lastA?m:null}
    }
    if(el&&!el.getBoundingClientRect().width)el=null;
    try{if(el)sessionStorage.setItem('vt-hero',to.pathname);else sessionStorage.removeItem('vt-hero')}catch(x){}
    if(el){named=el;el.style.viewTransitionName='case-hero'}
  });
  addEventListener('pageshow',function(e){if(e.persisted)unname()});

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
