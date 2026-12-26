/* v2 — mutação tipográfica, retrato em tiras, mapa de conexões, hora de São Paulo. */
(function () {
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var lang = /^\/en(\/|$)/.test(location.pathname) ? 'en' : 'pt';
  var MUT = ['"Mut Pixel"', '"Mut Didone"', '"Mut Slab"', '"Mut Outline"', '"Mut Fat"'];

  /* ================= Mutação tipográfica =================
     Cada letra passa por fontes de passagem e assenta na fonte original
     (Inter Display ou Sentient itálico, conforme o elemento). A largura de cada
     letra fica travada na largura final, então o texto não "pula". */
  function splitChars(el) {
    if (el.__split) return el.__split;
    var label = el.textContent.replace(/\s+/g, ' ').trim();
    // Lê o texto letra por letra junto com os elementos que envolvem cada letra
    // (ex.: o "ou" de "sou" dentro do itálico). Assim uma palavra que atravessa
    // estilos continua sendo uma palavra só e nunca quebra no meio da linha.
    var tokens = [];
    (function walk(node, chain) {
      Array.prototype.slice.call(node.childNodes).forEach(function (n) {
        if (n.nodeType === 3) {
          Array.from(n.textContent).forEach(function (ch) { tokens.push({ ch: ch, chain: chain }); });
        } else if (n.nodeType === 1 && !n.classList.contains('sr-only')) {
          if (n.tagName === 'BR') { tokens.push({ br: true }); return; }
          walk(n, chain.concat([n]));
        }
      });
    })(el, []);
    var chars = [], frag = document.createDocumentFragment(), word = null;
    tokens.forEach(function (t) {
      if (t.br || /[ \t\n\r\f]/.test(t.ch)) {
        word = null;
        frag.appendChild(t.br ? document.createElement('br') : document.createTextNode(' '));
        return;
      }
      if (!word) {
        word = document.createElement('span');
        word.className = 'mw';
        word.setAttribute('aria-hidden', 'true');
        frag.appendChild(word);
      }
      var c = document.createElement('span');
      c.className = 'mc';
      c.textContent = t.ch;
      chars.push(c);
      var node = c;
      for (var i = t.chain.length - 1; i >= 0; i--) {
        var w = t.chain[i].cloneNode(false);
        w.removeAttribute('id');
        w.removeAttribute('data-mutate');
        w.removeAttribute('data-mutate-hover');
        w.appendChild(node);
        node = w;
      }
      word.appendChild(node);
    });
    while (el.firstChild) el.removeChild(el.firstChild);
    var sr = document.createElement('span');
    sr.className = 'sr-only';
    sr.textContent = label;
    el.appendChild(sr);
    el.appendChild(frag);
    el.__split = chars;
    return chars;
  }
  function lockWidths(chars) {
    chars.forEach(function (c) { c.style.width = ''; });
    chars.forEach(function (c) { c.style.width = c.getBoundingClientRect().width + 'px'; });
  }
  function mutate(el, steps) {
    if (reduce || el.__running) return;
    var chars = splitChars(el);
    el.__running = true;
    lockWidths(chars);
    var n = chars.length, done = 0;
    chars.forEach(function (c, i) {
      var k = (steps || 7) + Math.floor(Math.random() * 3);
      var t0 = i * 22;
      for (var s = 0; s < k; s++) {
        (function (s) {
          setTimeout(function () {
            c.classList.add('is-mut');
            c.style.fontFamily = MUT[(Math.random() * MUT.length) | 0];
          }, t0 + s * 55);
        })(s);
      }
      setTimeout(function () {
        c.classList.remove('is-mut');
        c.style.fontFamily = '';
        if (++done === n) {
          el.__running = false;
          chars.forEach(function (ch) { ch.style.width = ''; });
        }
      }, t0 + k * 55);
    });
  }
  window.psMutate = mutate;
  window.psRelock = function () {};

  var mutEls = Array.prototype.slice.call(document.querySelectorAll('[data-mutate]'));
  var hoverEls = Array.prototype.slice.call(document.querySelectorAll('[data-mutate-hover]'));
  function setupMutation() {
    mutEls.concat(hoverEls).forEach(splitChars);
    if ('IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (es) {
        es.forEach(function (e) {
          if (e.isIntersecting) { mutate(e.target); io.unobserve(e.target); }
        });
      }, { threshold: 0.5 });
      mutEls.forEach(function (el) { io.observe(el); });
    }
    hoverEls.concat(mutEls).forEach(function (el) {
      var trigger = el.closest('a, button') || el;
      trigger.addEventListener('mouseenter', function () { mutate(el, 4); });
      trigger.addEventListener('focus', function () { mutate(el, 4); });
    });
    var rz;
    window.addEventListener('resize', function () {
      clearTimeout(rz);
      rz = setTimeout(function () {}, 150);
    });
  }
  // Mede só com as fontes finais carregadas; pré-carrega as de passagem
  (document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve()).then(function () {
    setupMutation();
    if (document.fonts && !reduce) MUT.forEach(function (f) { document.fonts.load('40px ' + f, 'Aa').catch(function () {}); });
  });

  /* ================= Retrato em tiras de papel rasgado ================= */
  function torn(x0, x1, seed) {
    // polígono de uma tira vertical com bordas laterais rasgadas
    var pts = [], rnd = mulberry(seed), steps = 14, i, y;
    for (i = 0; i <= steps; i++) { y = (i / steps) * 100; pts.push((x1 + (rnd() - 0.5) * 1.6).toFixed(2) + '% ' + y.toFixed(2) + '%'); }
    for (i = steps; i >= 0; i--) { y = (i / steps) * 100; pts.push((x0 + (rnd() - 0.5) * 1.6).toFixed(2) + '% ' + y.toFixed(2) + '%'); }
    return 'polygon(' + pts.join(',') + ')';
  }
  function mulberry(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; var t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  function smooth(a, b, x) { var t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); }

  var portraits = Array.prototype.slice.call(document.querySelectorAll('.ab-portrait[data-strips]')).map(function (fig) {
    var img = fig.querySelector('img'), n = parseInt(fig.getAttribute('data-strips'), 10) || 6, strips = [];
    for (var i = 0; i < n; i++) {
      var s = document.createElement('div');
      s.className = 'ab-strip';
      s.setAttribute('aria-hidden', 'true');
      var x0 = (i / n) * 100 - 0.6, x1 = ((i + 1) / n) * 100 + 0.6;
      s.style.clipPath = torn(x0, x1, 7 + i * 13);
      var im = document.createElement('img');
      im.src = img.currentSrc || img.src;
      im.alt = '';
      s.appendChild(im);
      fig.appendChild(s);
      var r = mulberry(31 + i)();
      strips.push({ el: s, dy: (i % 2 ? 1 : -1) * (60 + r * 110), rot: (r - 0.5) * 9 });
    }
    fig.classList.add('is-split');
    var fl = fig.querySelector('.ab-float');
    if (fl) {
      // borda rasgada irregular, como recorte de jornal
      var rr = mulberry(77), pts = [], k;
      for (k = 0; k <= 6; k++) pts.push((k * 16.66).toFixed(1) + '% ' + (rr() * 2.5).toFixed(1) + '%');
      for (k = 1; k <= 13; k++) pts.push((95 + rr() * 5).toFixed(1) + '% ' + (k * 7.14).toFixed(1) + '%');
      for (k = 6; k >= 0; k--) pts.push((k * 16.66).toFixed(1) + '% ' + (97.5 + rr() * 2.5).toFixed(1) + '%');
      for (k = 13; k >= 1; k--) pts.push((rr() * 5).toFixed(1) + '% ' + (k * 7.14).toFixed(1) + '%');
      fl.style.clipPath = 'polygon(' + pts.join(',') + ')';
    }
    return { fig: fig, strips: strips, float: fl };
  });
  function updatePortraits() {
    var vh = window.innerHeight;
    portraits.forEach(function (p) {
      var r = p.fig.getBoundingClientRect();
      var e = reduce ? 1 : smooth(vh * 0.98, vh * 0.2, r.top);  // monta enquanto sobe na tela
      p.strips.forEach(function (s) {
        s.el.style.translate = '0 ' + ((1 - e) * s.dy).toFixed(1) + 'px';
        s.el.style.rotate = ((1 - e) * s.rot).toFixed(2) + 'deg';
      });
      if (p.float) {
        // o senhor sobe com os balões enquanto a página rola
        var f = reduce ? 0.5 : Math.min(1, Math.max(0, (vh - r.top) / (vh + r.height)));
        p.float.style.translate = '0 ' + (90 - f * 150).toFixed(1) + 'px';
        p.float.style.rotate = (8 - f * 12).toFixed(2) + 'deg';
      }
    });
  }

  /* ================= Mapa de conexões ================= */
  var maps = Array.prototype.slice.call(document.querySelectorAll('.cx')).map(function (cx) {
    var svg = cx.querySelector('.cx-lines'), board = cx.querySelector('.cx-board');
    var cats = Array.prototype.slice.call(cx.querySelectorAll('.cx-cat'));
    var projs = Array.prototype.slice.call(cx.querySelectorAll('.cx-proj'));
    var links = [];
    projs.forEach(function (p, i) {
      // recorte rasgado e levemente torto para cada capa
      var cut = p.querySelector('.cx-cut'), rnd = mulberry(101 + i);
      var pts = [], k;
      for (k = 0; k <= 8; k++) pts.push((k * 12.5) + '% ' + (rnd() * 3).toFixed(1) + '%');
      for (k = 0; k <= 6; k++) pts.push((97 + rnd() * 3).toFixed(1) + '% ' + (k * 16.6) + '%');
      for (k = 8; k >= 0; k--) pts.push((k * 12.5) + '% ' + (97 + rnd() * 3).toFixed(1) + '%');
      for (k = 6; k >= 0; k--) pts.push((rnd() * 3).toFixed(1) + '% ' + (k * 16.6) + '%');
      cut.style.clipPath = 'polygon(' + pts.join(',') + ')';
      cut.style.rotate = ((rnd() - 0.5) * 8).toFixed(1) + 'deg';
      p.getAttribute('data-cats').split('|').forEach(function (c) {
        var cat = cats.filter(function (x) { return x.getAttribute('data-cat') === c; })[0];
        if (!cat) return;
        var path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
        path.setAttribute('pathLength', '1');
        svg.appendChild(path);
        links.push({ cat: cat, proj: p, path: path });
      });
    });
    function layout() {
      var b = board.getBoundingClientRect();
      svg.setAttribute('viewBox', '0 0 ' + b.width + ' ' + b.height);
      links.forEach(function (l) {
        var c = l.cat.getBoundingClientRect(), p = l.proj.querySelector('.cx-name').getBoundingClientRect();
        var x1 = c.left + c.width / 2 - b.left, y1 = c.bottom - b.top + 4;
        var x2 = p.left + p.width / 2 - b.left, y2 = p.top - b.top - 6;
        var my = (y1 + y2) / 2;
        l.path.setAttribute('d', 'M' + x1 + ',' + y1 + ' C' + x1 + ',' + my + ' ' + x2 + ',' + my + ' ' + x2 + ',' + y2);
      });
    }
    function activate(node) {
      var isCat = node && node.classList.contains('cx-cat');
      cx.classList.toggle('has-active', !!node);
      var onCats = [], onProjs = [];
      links.forEach(function (l) {
        var on = !!node && (isCat ? l.cat === node : l.proj === node);
        l.path.classList.toggle('is-on', on);
        if (on) { onCats.push(l.cat); onProjs.push(l.proj); }
      });
      cats.concat(projs).forEach(function (n) { n.classList.toggle('is-on', onCats.indexOf(n) > -1 || onProjs.indexOf(n) > -1); });
    }
    cats.concat(projs).forEach(function (n) {
      n.addEventListener('mouseenter', function () { activate(n); });
      n.addEventListener('focus', function () { activate(n); });
    });
    cats.forEach(function (c) {
      c.addEventListener('click', function () { activate(c.classList.contains('is-on') && cx.classList.contains('has-active') && !c.matches(':hover') ? null : c); });
    });
    board.addEventListener('mouseleave', function () { activate(null); });
    // linhas se desenham quando o mapa entra na tela
    if (!reduce && 'IntersectionObserver' in window) {
      links.forEach(function (l, i) {
        l.path.style.strokeDasharray = '1';
        l.path.style.strokeDashoffset = '1';
        l.path.style.transition = 'stroke-dashoffset 1.1s cubic-bezier(.2,.7,.2,1) ' + (i * 0.06) + 's, stroke 0.25s ease, stroke-width 0.25s ease, opacity 0.25s ease';
      });
      var io = new IntersectionObserver(function (es) {
        if (es[0].isIntersecting) { links.forEach(function (l) { l.path.style.strokeDashoffset = '0'; }); io.disconnect(); }
      }, { threshold: 0.35 });
      io.observe(board);
    }
    return { layout: layout };
  });
  function layoutMaps() { maps.forEach(function (m) { m.layout(); }); }
  window.addEventListener('resize', layoutMaps);
  (document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve()).then(layoutMaps);

  /* ================= Hora de São Paulo (e a de quem visita) ================= */
  document.querySelectorAll('[data-now]').forEach(function (el) {
    var t = el.querySelector('time'), b = el.querySelector('.ab-now-b');
    function fmt(tz) { return new Intl.DateTimeFormat(lang === 'en' ? 'en-GB' : 'pt-BR', { hour: '2-digit', minute: '2-digit', timeZone: tz }).format(new Date()); }
    function tick() {
      var sp = fmt('America/Sao_Paulo'), here = fmt(undefined);
      t.textContent = sp;
      b.textContent = sp === here
        ? (lang === 'en' ? 'same time as yours' : 'o mesmo horário que o seu')
        : (lang === 'en' ? 'and where you are, ' : 'e aí onde você está, ') + here;
    }
    tick();
    setInterval(tick, 20000);
  });

  /* ================= Laço de rolagem ================= */
  var last = -1;
  function frame() {
    var y = window.scrollY;
    if (y !== last) { last = y; updatePortraits(); }
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
  window.addEventListener('resize', function () { last = -1; });
})();

/* ======================= Fase 2 ======================= */
(function () {
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var lang = /^\/en(\/|$)/.test(location.pathname) ? 'en' : 'pt';
  var finePointer = window.matchMedia('(hover: hover) and (pointer: fine)').matches;

  /* ---------- Tom do menu e do logo: preto ou branco, pelo contraste com o fundo ----------
     Olha o que está atrás de cada parte (imagem, vídeo ou cor de fundo), mede a luminância
     e escolhe preto ou branco, o que tiver mais contraste. */
  var cache = {};
  function relLum(r, g, b) {
    function c(v) { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }
    return 0.2126 * c(r) + 0.7152 * c(g) + 0.0722 * c(b);
  }
  function pixelsOf(src, el) {
    var k = cache[src];
    if (k) return k.data ? k : null;
    if (!el.complete || !el.naturalWidth) return null;
    cache[src] = k = {};
    try {
      var w = 96, h = Math.max(1, Math.round(96 * el.naturalHeight / el.naturalWidth));
      var cv = document.createElement('canvas'); cv.width = w; cv.height = h;
      var cx = cv.getContext('2d', { willReadFrequently: true });
      cx.drawImage(el, 0, 0, w, h);
      k.w = w; k.h = h; k.data = cx.getImageData(0, 0, w, h).data;
    } catch (e) { k.data = null; return null; }
    return k;
  }
  var vcv = document.createElement('canvas'); vcv.width = 64; vcv.height = 36;
  function lumFromMedia(el, x, y, isVideo) {
    var r = el.getBoundingClientRect();
    var nw = isVideo ? el.videoWidth : el.naturalWidth, nh = isVideo ? el.videoHeight : el.naturalHeight;
    if (!nw || !nh || !r.width) return null;
    var cs = getComputedStyle(el), fit = cs.objectFit, pos = cs.objectPosition.split(' ');
    var px = parseFloat(pos[0]) / 100, py = parseFloat(pos[1] || '50%') / 100;
    if (isNaN(px)) px = 0.5; if (isNaN(py)) py = 0.5;
    var sc = fit === 'contain' ? Math.min(r.width / nw, r.height / nh) : Math.max(r.width / nw, r.height / nh);
    var dw = fit === 'fill' ? r.width : nw * sc, dh = fit === 'fill' ? r.height : nh * sc;
    var u = (x - r.left - (r.width - dw) * px) / dw, v = (y - r.top - (r.height - dh) * py) / dh;
    if (u < 0 || u > 1 || v < 0 || v > 1) return null;
    var d, w, h;
    if (isVideo) {
      if (el.readyState < 2) return null;
      try {
        var vx = vcv.getContext('2d', { willReadFrequently: true });
        vx.drawImage(el, 0, 0, 64, 36); d = vx.getImageData(0, 0, 64, 36).data; w = 64; h = 36;
      } catch (e) { return null; }
    } else {
      var k = pixelsOf(el.currentSrc || el.src, el); if (!k) return null;
      d = k.data; w = k.w; h = k.h;
    }
    var i = (Math.min(h - 1, Math.floor(v * h)) * w + Math.min(w - 1, Math.floor(u * w))) * 4;
    if (d[i + 3] < 128) return null;
    var L = relLum(d[i], d[i + 1], d[i + 2]);
    var f = cs.filter.match(/brightness\(([\d.]+)\)/);       // o GIF da entrada escurece
    return f ? L * Math.pow(parseFloat(f[1]), 2.2) : L;
  }
  function lumAt(x, y, self) {
    var els = document.elementsFromPoint(x, y);
    for (var i = 0; i < els.length; i++) {
      var el = els[i];
      if (el === self || self.contains(el) || el.closest('.sn, .site-cursor, .pl-float, .cutw')) continue;
      var L = null;
      if (el.tagName === 'IMG') L = lumFromMedia(el, x, y, false);
      else if (el.tagName === 'VIDEO') L = lumFromMedia(el, x, y, true);
      else if (el.tagName === 'IFRAME') return 0.02;
      if (L !== null) return L;
      if (el.tagName === 'IMG' || el.tagName === 'VIDEO') continue;
      var bg = getComputedStyle(el).backgroundColor.match(/[\d.]+/g);
      if (bg && (bg.length < 4 || parseFloat(bg[3]) > 0.5)) return relLum(+bg[0], +bg[1], +bg[2]);
    }
    return 0;
  }
  // as imagens de capa ficam sob camadas sem cor; elementsFromPoint as encontra porque
  // estão no fluxo. Para cada parte, mede alguns pontos e tira a média.
  function toneOf(el) {
    var r = el.getBoundingClientRect();
    if (!r.width || r.bottom < 0 || r.top > innerHeight) return null;
    var s = 0, n = 0;
    [0.2, 0.5, 0.8].forEach(function (fx) {
      [0.3, 0.7].forEach(function (fy) { s += lumAt(r.left + r.width * fx, r.top + r.height * fy, el); n++; });
    });
    return s / n;
  }
  var toneEls = Array.prototype.slice.call(document.querySelectorAll('.sn-logo, .sn-links, .sn-lang, [data-tone-solo]'));
  function applyTone() {
    toneEls.forEach(function (el) {
      var L = toneOf(el);
      if (L === null) return;
      var cur = el.getAttribute('data-on');
      // ponto de virada pelo contraste (~0.18), com folga para não piscar
      var on = cur === 'light' ? (L > 0.15 ? 'light' : 'dark') : (L > 0.21 ? 'light' : 'dark');
      if (on !== cur) el.setAttribute('data-on', on);
    });
  }
  var lastTone = 0, toneQueued = false;
  function queueTone() {
    if (toneQueued) return;
    toneQueued = true;
    requestAnimationFrame(function () {
      toneQueued = false;
      var now = performance.now();
      if (now - lastTone < 90) { setTimeout(queueTone, 90); return; }
      lastTone = now;
      applyTone();
    });
  }
  window.addEventListener('scroll', queueTone, { passive: true });
  window.addEventListener('resize', queueTone);
  window.addEventListener('load', queueTone);
  document.addEventListener('mousemove', function (e) { if (e.target.closest && e.target.closest('.sf-poster')) queueTone(); }, { passive: true });
  setInterval(queueTone, 700);   // vídeos e GIFs mudam sem rolagem
  queueTone();
  window.psTone = applyTone;

  /* ---------- Cursor "ver" sobre os trabalhos ---------- */
  var cur = null;
  if (finePointer) {
    document.addEventListener('mousemove', function (e) {
      cur = cur || document.querySelector('.site-cursor');
      if (!cur) return;
      var on = !!(e.target.closest && e.target.closest('.pcard, .pnext-go, .pl-row, .cx-proj'));
      if (on) cur.setAttribute('data-label', lang === 'en' ? 'view' : 'ver');
      cur.classList.toggle('is-view', on);
    }, { passive: true });
  }

  /* ---------- Página de projetos: grade ou lista ---------- */
  var pv = document.querySelector('.pv');
  if (pv) {
    var btns = Array.prototype.slice.call(pv.querySelectorAll('.pv-b'));
    function setView(v, save) {
      document.body.setAttribute('data-view', v);
      btns.forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-view') === v)); });
      if (save) { try { localStorage.setItem('ps-view', v); } catch (e) {} }
      if (v === 'list') {
        document.querySelectorAll('.pl [data-mutate-hover]').forEach(function (el) { if (window.psRelock) window.psRelock(el); });
        if (!reduce && window.psMutate) document.querySelectorAll('.pl-t .tmix').forEach(function (el, i) { setTimeout(function () { window.psMutate(el, 5); }, i * 70); });
      }
      if (window.lenis && window.lenis.resize) window.lenis.resize();
      queueTone();
    }
    var saved = null; try { saved = localStorage.getItem('ps-view'); } catch (e) {}
    setView(saved === 'list' ? 'list' : 'grid', false);
    btns.forEach(function (b) { b.addEventListener('click', function () { setView(b.getAttribute('data-view'), true); }); });

    var fl = document.querySelector('.pl-float'), flImg = fl && fl.querySelector('img');
    if (fl && finePointer) {
      var mx = 0, my = 0, fx = 0, fy = 0, active = false, rot = 0;
      function tornClip() {
        var p = [], k;
        for (k = 0; k <= 10; k++) p.push(k * 10 + '% ' + (Math.random() * 4).toFixed(1) + '%');
        for (k = 1; k <= 7; k++) p.push((96 + Math.random() * 4).toFixed(1) + '% ' + (k * 12.5) + '%');
        for (k = 10; k >= 0; k--) p.push(k * 10 + '% ' + (96 + Math.random() * 4).toFixed(1) + '%');
        for (k = 7; k >= 1; k--) p.push((Math.random() * 4).toFixed(1) + '% ' + (k * 12.5) + '%');
        return 'polygon(' + p.join(',') + ')';
      }
      document.querySelectorAll('.pl-row').forEach(function (row) {
        row.addEventListener('mouseenter', function () {
          flImg.src = row.getAttribute('data-cover');
          fl.style.clipPath = tornClip();
          rot = (Math.random() - 0.5) * 10;
          fl.classList.add('is-on'); active = true;
        });
      });
      document.querySelector('.pl').addEventListener('mouseleave', function () { fl.classList.remove('is-on'); active = false; });
      document.addEventListener('mousemove', function (e) { mx = e.clientX; my = e.clientY; }, { passive: true });
      (function loop() {
        var k = reduce ? 1 : 0.16;
        fx += (mx - fx) * k; fy += (my - fy) * k;
        if (active || fl.classList.contains('is-on')) {
          var w = fl.offsetWidth, h = fl.offsetHeight;
          fl.style.transform = 'translate(' + (fx + 28).toFixed(1) + 'px,' + (fy - h / 2).toFixed(1) + 'px) rotate(' + (rot + (mx - fx) * 0.04).toFixed(2) + 'deg)';
          if (fx + 28 + w > innerWidth) fl.style.transform = 'translate(' + (fx - w - 28).toFixed(1) + 'px,' + (fy - h / 2).toFixed(1) + 'px) rotate(' + rot.toFixed(2) + 'deg)';
        }
        requestAnimationFrame(loop);
      })();
    }
  }

  /* ---------- Rodapé: palavras da frase recortadas sobre o pôster ---------- */
  document.querySelectorAll('[data-cutwords]').forEach(function (poster) {
    var words = poster.getAttribute('data-cutwords').split('|'), idx = 0, lx = -999, ly = -999, alive = [];
    var kinds = ['cutw--a', 'cutw--b', 'cutw--a', 'cutw--c', 'cutw--b'];
    function torn() {
      var p = [], k, j = function () { return (Math.random() * 7).toFixed(1); };
      for (k = 0; k <= 6; k++) p.push((k * 16.66).toFixed(1) + '% ' + j() + '%');
      p.push((100 - Math.random() * 3).toFixed(1) + '% 50%');
      for (k = 6; k >= 0; k--) p.push((k * 16.66).toFixed(1) + '% ' + (100 - j()) + '%');
      p.push((Math.random() * 3).toFixed(1) + '% 50%');
      return 'polygon(' + p.join(',') + ')';
    }
    function spawn(x, y) {
      var r = poster.getBoundingClientRect();
      var w = document.createElement('span');
      w.className = 'cutw ' + kinds[idx % kinds.length];
      w.setAttribute('aria-hidden', 'true');
      w.textContent = words[idx % words.length];
      idx++;
      w.style.left = (x - r.left) + 'px';
      w.style.top = (y - r.top) + 'px';
      w.style.rotate = ((Math.random() - 0.5) * 14).toFixed(1) + 'deg';
      w.style.clipPath = torn();
      poster.appendChild(w);
      if (window.psMutate && !reduce) window.psMutate(w, 5);
      alive.push(w);
      if (alive.length > 12) kill(alive.shift());
      setTimeout(function () { kill(w); }, 1700);
    }
    function kill(w) {
      if (!w.parentNode || w.classList.contains('is-out')) return;
      w.classList.add('is-out');
      setTimeout(function () { if (w.parentNode) w.parentNode.removeChild(w); }, 520);
      var i = alive.indexOf(w); if (i > -1) alive.splice(i, 1);
    }
    poster.addEventListener('mousemove', function (e) {
      if (Math.hypot(e.clientX - lx, e.clientY - ly) < 120) return;
      lx = e.clientX; ly = e.clientY;
      spawn(e.clientX, e.clientY);
    });
    poster.addEventListener('click', function (e) { spawn(e.clientX, e.clientY); });
  });
})();

/* Faixa "meu trabalho": de vez em quando uma palavra muta enquanto passa */
(function () {
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var band = document.querySelector('.wb');
  if (!band) return;
  var words = Array.prototype.slice.call(band.querySelectorAll('.wb-w'));
  setInterval(function () {
    var r = band.getBoundingClientRect();
    if (r.bottom < 0 || r.top > innerHeight || !window.psMutate) return;
    var vis = words.filter(function (w) { var b = w.getBoundingClientRect(); return b.left > r.left + 220 && b.right < r.right; });
    if (vis.length) window.psMutate(vis[(Math.random() * vis.length) | 0], 6);
  }, 1600);
})();

/* Menu "projetos": rola até os trabalhos na home */
(function () {
  function target(a) {
    var u = new URL(a.href, location.href);
    if (!u.hash || u.pathname !== location.pathname) return null;
    return document.querySelector(u.hash);
  }
  function go(el, smooth) {
    var y = el.getBoundingClientRect().top + window.scrollY - 40;
    if (window.lenis && smooth) window.lenis.scrollTo(y, { duration: 1.4 });
    else window.scrollTo(0, y);
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href*="#"]');
    if (!a || e.metaKey || e.ctrlKey || e.shiftKey) return;
    var el = target(a);
    if (!el) return;
    e.preventDefault();
    history.replaceState(null, '', a.getAttribute('href'));
    go(el, true);
  });
  // chegando de outra página com /#projects
  if (location.hash) {
    var el = document.querySelector(location.hash);
    if (el) window.addEventListener('load', function () { setTimeout(function () { go(el, false); }, 60); });
  }
})();

/* Tradução das artes: card que segue o mouse (computador) ou abre no toque (celular) */
(function () {
  var zones = Array.prototype.slice.call(document.querySelectorAll('.tz'));
  var card = document.querySelector('.tr-card');
  if (!zones.length || !card) return;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var fine = window.matchMedia('(hover: hover) and (pointer: fine)').matches;
  var cur = null, mx = 0, my = 0, cx = 0, cy = 0, raf = 0, used = false;

  function fill(z) {
    card.innerHTML = z.querySelector('template').innerHTML;
    if (!reduce && window.psMutate) {
      // a chamada e o título entram passando pelas fontes da mutação; o texto corrido só aparece
      card.querySelectorAll('.tc-k, .tc-t, .tc-en, .tc-c').forEach(function (el, i) {
        setTimeout(function () { window.psMutate(el, 5); }, i * 40);
      });
    }
  }
  function place(x, y, snap) {
    var w = card.offsetWidth, h = card.offsetHeight, g = 22;
    var vw = document.documentElement.clientWidth, vh = document.documentElement.clientHeight;
    // o card sempre pende para o meio da página: peças da metade direita abrem o card
    // à esquerda do mouse; as da metade esquerda, à direita. Em imagens largas, vale o lado do mouse.
    var zr = cur ? cur.getBoundingClientRect() : null;
    var ref = zr && zr.width < vw * 0.6 ? zr.left + zr.width / 2 : x;
    var tx = ref > vw / 2 ? x - w - g : x + g;
    var ty = y + g;
    tx = Math.min(Math.max(12, tx), vw - w - 12);
    if (ty + h > vh - 12) ty = Math.max(12, vh - h - 12);
    if (snap) { cx = tx; cy = ty; }
    return [tx, ty];
  }
  function loop() {
    var t = place(mx, my, false), k = reduce ? 1 : 0.18;
    cx += (t[0] - cx) * k; cy += (t[1] - cy) * k;
    card.style.transform = 'translate(' + cx.toFixed(1) + 'px,' + cy.toFixed(1) + 'px)';
    raf = cur ? requestAnimationFrame(loop) : 0;
  }
  function open(z, x, y) {
    if (cur !== z) fill(z);
    cur = z;
    mx = x; my = y;
    var t = place(x, y, true);
    card.style.transform = 'translate(' + t[0] + 'px,' + t[1] + 'px)';
    card.classList.add('is-on');
    if (fine && !raf) raf = requestAnimationFrame(loop);
  }
  function close() { cur = null; card.classList.remove('is-on'); }

  zones.forEach(function (z) {
    if (fine) {
      z.addEventListener('mouseenter', function (e) { open(z, e.clientX, e.clientY); });
      z.addEventListener('mousemove', function (e) { mx = e.clientX; my = e.clientY; });
      z.addEventListener('mouseleave', close);
      z.addEventListener('focus', function () { var r = z.getBoundingClientRect(); open(z, r.left + r.width / 2, r.top + 40); });
      z.addEventListener('blur', close);
    } else {
      z.addEventListener('click', function (e) {
        e.preventDefault(); e.stopPropagation();
        if (cur === z) { close(); return; }
        open(z, Math.min(e.clientX, innerWidth - 40) - 40, e.clientY - 20);
      });
    }
  });
  if (!fine) {
    document.addEventListener('click', function () { if (cur) close(); });
    window.addEventListener('scroll', function () { if (cur) close(); }, { passive: true });
  }

})();

/* aviso de tradução: corpo um pouco menor que o da descrição ao lado */
(function () {
  var notes = document.querySelectorAll('.tr-note');
  if (!notes.length) return;
  function size() {
    notes.forEach(function (n) {
      var d = n.parentElement.querySelector('p:not(.tr-note)');
      if (d) n.style.fontSize = (parseFloat(getComputedStyle(d).fontSize) * 0.94).toFixed(2) + 'px';
    });
  }
  size();
  window.addEventListener('resize', size);
})();
