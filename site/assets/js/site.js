/* Comportamentos que antes vinham do runtime do Framer. */
(function () {
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* Barra de navegação: some ao rolar para baixo, volta ao rolar para cima */
  var navs = document.querySelectorAll('[data-scroll-nav]');
  if (navs.length) {
    var lastY = window.scrollY, hidden = false;
    navs.forEach(function (n) {
      n.style.transition = reduce ? 'none' : 'opacity .4s ease, transform .4s ease';
    });
    window.addEventListener('scroll', function () {
      var y = window.scrollY;
      var shouldHide = y > lastY && y > 50;
      if (Math.abs(y - lastY) < 4) return;
      if (shouldHide !== hidden) {
        hidden = shouldHide;
        navs.forEach(function (n) {
          n.style.opacity = hidden ? '0' : '1';
          n.style.transform = hidden ? 'translateY(-150px)' : 'none';
          n.style.pointerEvents = hidden ? 'none' : '';
        });
      }
      lastY = y;
    }, { passive: true });
  }

  /* Cursor personalizado (só em dispositivos com mouse) */
  var cur = null;
  if (document.body.hasAttribute('data-cursor') && window.matchMedia('(hover: hover) and (pointer: fine)').matches) {
    cur = document.createElement('div');
    cur.className = 'site-cursor';
    cur.setAttribute('aria-hidden', 'true');
    cur.style.cssText = 'position:fixed;top:0;left:0;z-index:13;pointer-events:none;width:29px;height:29px;border-radius:50%;' +
      'background:rgba(80,185,199,.8);opacity:0;transform:translate(-50%,-50%)';
    document.body.appendChild(cur);
    cur.style.transition = 'opacity .25s ease';
    document.addEventListener('mousemove', function (e) {
      cur.style.transform = 'translate(-50%, -50%) translateX(' + e.clientX + 'px) translateY(' + e.clientY + 'px)';
      cur.style.opacity = '1';
    });
    document.documentElement.addEventListener('mouseleave', function () { cur.style.opacity = '0'; });
  }

  /* Seletor de idioma: português <-> english */
  document.querySelectorAll('[data-lang-picker]').forEach(function (sel) {
    sel.addEventListener('change', function () {
      var p = location.pathname;
      var isEn = p === '/en' || p.indexOf('/en/') === 0;
      var wantEn = sel.value !== 'default';
      if (wantEn === isEn) return;
      location.href = wantEn ? '/en' + (p === '/' ? '/' : p) : (p.replace(/^\/en/, '') || '/');
    });
  });

  /* Busca da página de projetos */
  var keywords = {
    'vidya': 'vidya studio social media branding yoga',
    'cabeceo': 'cabeceo tipografia typography tango',
    'somos': 'somos boutique flats branding identidade',
    'só-meu': 'só meu so meu embalagem packaging branding nestlé chocolate',
    'cambará': 'cambará cambara identidade ux branding',
    'japao': 'japão japao japan coreia korea fotografia photography filmmaking'
  };
  var search = document.querySelector('input[type="text"]:not(form input)');
  if (search) {
    var cards = Array.prototype.filter.call(document.querySelectorAll('a[href*="/projects/"]'), function (a) {
      return /\/projects\/[^/]+\/?$/.test(decodeURIComponent(a.getAttribute('href')));
    });
    search.addEventListener('input', function () {
      var q = search.value.trim().toLowerCase();
      cards.forEach(function (a) {
        var slug = decodeURIComponent(a.getAttribute('href')).replace(/\/$/, '').split('/').pop();
        var hay = (keywords[slug] || slug) + ' ' + a.textContent.toLowerCase();
        var box = a.parentElement && a.parentElement.children.length === 1 ? a.parentElement : a;
        box.style.display = !q || hay.indexOf(q) > -1 ? '' : 'none';
      });
    });
  }

  /* Vídeos locais: garantir que tocam (iOS exige muted + playsinline) */
  document.querySelectorAll('video[autoplay]').forEach(function (v) {
    v.muted = true;
    v.setAttribute('playsinline', '');
    var p = v.play();
    if (p && p.catch) p.catch(function () {});
  });
})();
