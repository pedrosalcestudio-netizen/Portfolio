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

  /* Cursor: a bolinha substitui a seta (só com mouse) */
  if (document.body.hasAttribute('data-cursor') && window.matchMedia('(hover: hover) and (pointer: fine)').matches) {
    var cur = document.createElement('div');
    cur.className = 'site-cursor';
    cur.setAttribute('aria-hidden', 'true');
    document.body.appendChild(cur);
    document.documentElement.classList.add('has-dot');
    var LINK = 'a, button, [role="button"], select, label, summary';
    var TEXT = 'input, textarea, [contenteditable], label:has(input), label:has(textarea), .framer-form-input-wrapper';
    document.addEventListener('mousemove', function (e) {
      cur.style.transform = 'translate(' + e.clientX + 'px,' + e.clientY + 'px)';
      cur.classList.add('is-on');
      var t = e.target;
      var isText = !!(t.closest && t.closest(TEXT));
      cur.classList.toggle('is-text', isText);
      cur.classList.toggle('is-link', !isText && !!(t.closest && t.closest(LINK)));
    }, { passive: true });
    document.addEventListener('mousedown', function () { cur.classList.add('is-down'); });
    document.addEventListener('mouseup', function () { cur.classList.remove('is-down'); });
    document.documentElement.addEventListener('mouseleave', function () { cur.classList.remove('is-on'); });
    window.addEventListener('blur', function () { cur.classList.remove('is-on'); });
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
    var cards = Array.prototype.slice.call(document.querySelectorAll('a.pcard'));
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

  /* ---------- Formulário de contato: abre o e-mail já preenchido ---------- */
  document.querySelectorAll('form[data-contact-file]').forEach(function (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      fetch(form.getAttribute('data-contact-file'), { cache: 'no-store' })
        .then(function (r) { return r.text(); })
        .then(function (to) { openMail(form, to.trim()); });
    });
  });
  function openMail(form, to) {
    (function () {
      var en = /^\/en(\/|$)/.test(location.pathname);
      var get = function (n) { var el = form.querySelector('[name="' + n + '"]'); return el ? el.value.trim() : ''; };
      var name = get('Name'), email = get('Email');
      var msgEl = form.querySelector('textarea[name="Message"]');
      var msg = msgEl ? msgEl.value.trim() : '';
      var subject = (en ? 'Contact from portfolio' : 'Contato pelo portfólio') + (name ? ' — ' + name : '');
      var body = (msg ? msg + '\n\n— ' : '') + (en ? 'Name: ' : 'Nome: ') + name + '\nE-mail: ' + email + '\n';
      location.href = 'mailto:' + to +
        '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(body);
    })();
  }

  /* ---------- Rodapé: e-mail (lido de contato.txt) e voltar ao topo ---------- */
  document.querySelectorAll('a.sf-mail[data-contact-file]').forEach(function (a) {
    fetch(a.getAttribute('data-contact-file')).then(function (r) { return r.ok ? r.text() : ''; }).then(function (to) {
      to = (to || '').trim();
      if (to.indexOf('@') > 0) { a.href = 'mailto:' + to; a.textContent = to; }
    }).catch(function () {});
  });

  /* ---------- Rolagem suave (Lenis) ---------- */
  var lenis = null;
  if (!reduce && window.Lenis) {
    lenis = new window.Lenis({ autoRaf: false, anchors: true });
    window.lenis = lenis;
    document.documentElement.classList.add('lenis');
  }

  /* ---------- Parallax: translateY = scroll x fator (medido no original) ---------- */
  var para = Array.prototype.map.call(document.querySelectorAll('[data-speed]'), function (el) {
    return { el: el, k: parseFloat(el.getAttribute('data-speed')) || 0 };
  });
  /* Entrada da home: tela parada, GIF desfoca, logo aparece no centro */
  var intro = document.querySelector('.intro-pin');
  var introOn = intro && document.documentElement.classList.contains('fx');
  var introGif = intro && intro.querySelector('.intro-gif');
  var introLogo = intro && intro.querySelector('.intro-logo');
  function introDistance() { return introOn ? Math.max(1, intro.offsetHeight - window.innerHeight) : 0; }
  function smooth(a, b, x) { var t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); }
  function updateIntro(y) {
    if (!introOn) return;
    var p = Math.min(1, Math.max(0, y / introDistance()));
    if (introGif) {
      introGif.style.filter = 'blur(' + (p * 26).toFixed(1) + 'px) brightness(' + (1 - 0.3 * p).toFixed(3) + ')';
      introGif.style.scale = (1 + 0.08 * p).toFixed(4);
    }
    var snLogo = document.querySelector('.sn-logo');
    if (snLogo) snLogo.classList.toggle('is-on', p >= 0.98);
    if (introLogo) {
      var q = smooth(0.12, 0.9, p);
      introLogo.style.opacity = q.toFixed(3);
      introLogo.style.filter = 'blur(' + ((1 - q) * 14).toFixed(1) + 'px)';
      introLogo.style.scale = (0.94 + 0.06 * q).toFixed(4);
    }
  }

  var lastPara = -1;
  function updateParallax() {
    var y = window.scrollY;
    if (y === lastPara) return;
    lastPara = y;
    updateIntro(y);
    if (reduce || !para.length) return;
    var start = introDistance();
    for (var i = 0; i < para.length; i++) {
      // o topo da home só começa o parallax depois que a entrada termina
      var from = (introOn && intro.contains(para[i].el)) ? start : 0;
      para[i].el.style.translate = '0 ' + (Math.max(0, y - from) * para[i].k).toFixed(2) + 'px';
    }
  }
  window.addEventListener('resize', function () { lastPara = -1; });

  document.querySelectorAll('.sf-totop').forEach(function (a) {
    a.addEventListener('click', function (e) {
      e.preventDefault();
      if (lenis) lenis.scrollTo(0); else window.scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' });
    });
  });

  function frame(t) {
    if (lenis) lenis.raf(t);
    updateParallax();
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);

  /* ---------- Animações de entrada ---------- */
  if (document.documentElement.classList.contains('fx')) {
    // Ao carregar: tudo que é "up" ou "zoom"
    requestAnimationFrame(function () {
      requestAnimationFrame(function () {
        document.querySelectorAll('[data-fx="up"], [data-fx="zoom"]').forEach(function (el) {
          el.classList.add('fx-in');
        });
      });
    });
    // Ao entrar na tela: "reveal"
    var reveals = document.querySelectorAll('[data-fx="reveal"]');
    if ('IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          if (en.isIntersecting) { en.target.classList.add('fx-in'); io.unobserve(en.target); }
        });
      }, { rootMargin: '0px 0px -8% 0px' });
      reveals.forEach(function (el) { io.observe(el); });
    } else {
      reveals.forEach(function (el) { el.classList.add('fx-in'); });
    }
  }

  /* Vídeos locais: garantir que tocam (iOS exige muted + playsinline) */
  document.querySelectorAll('video[autoplay]').forEach(function (v) {
    v.muted = true;
    v.setAttribute('playsinline', '');
    var p = v.play();
    if (p && p.catch) p.catch(function () {});
  });
})();
