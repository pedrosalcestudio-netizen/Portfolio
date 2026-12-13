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
    var chars = [];
    (function walk(node) {
      Array.prototype.slice.call(node.childNodes).forEach(function (n) {
        if (n.nodeType === 3) {
          var frag = document.createDocumentFragment();
          n.textContent.split(/(\s+)/).forEach(function (part) {
            if (!part) return;
            if (/^\s+$/.test(part)) { frag.appendChild(document.createTextNode(part)); return; }
            var w = document.createElement('span');
            w.className = 'mw';
            w.setAttribute('aria-hidden', 'true');
            Array.from(part).forEach(function (ch) {
              var c = document.createElement('span');
              c.className = 'mc';
              c.textContent = ch;
              w.appendChild(c);
              chars.push(c);
            });
            frag.appendChild(w);
          });
          n.parentNode.replaceChild(frag, n);
        } else if (n.nodeType === 1 && !n.classList.contains('sr-only')) {
          walk(n);
        }
      });
    })(el);
    var sr = document.createElement('span');
    sr.className = 'sr-only';
    sr.textContent = label;
    el.insertBefore(sr, el.firstChild);
    el.__split = chars;
    lockWidths(chars);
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
        if (++done === n) el.__running = false;
      }, t0 + k * 55);
    });
  }
  window.psMutate = mutate;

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
      rz = setTimeout(function () { mutEls.concat(hoverEls).forEach(function (el) { if (el.__split) lockWidths(el.__split); }); }, 150);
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
    return { fig: fig, strips: strips };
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
