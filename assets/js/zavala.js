/* ZAVALA · interacciones
   Sin cookies ni rastreo. Única dependencia: Lenis (MIT) para el scroll suave.
   Las animaciones respetan "reducir movimiento" del sistema. */
(function () {
  'use strict';
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var fine = window.matchMedia('(hover: hover) and (pointer: fine)').matches;
  var clamp = function (v, a, b) { return Math.max(a, Math.min(b, v)); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  /* El navegador mueve con CSS lo que depende del scroll (sin retraso en celular) */
  var cssScroll = !!(window.CSS && CSS.supports && CSS.supports('animation-timeline: scroll()') && CSS.supports('animation-range: 0 40svh'));
  /* En celular la barra del navegador cambia la altura al hacer scroll: solo recalculamos si cambia el ancho */
  var onWidthResize = function (fn) {
    var w = window.innerWidth;
    window.addEventListener('resize', function () { if (window.innerWidth !== w) { w = window.innerWidth; fn(); } });
  };

  /* ------------------------------------------------------------------ */
  /* Scroll suave                                                        */
  /* ------------------------------------------------------------------ */
  var lenis = null;
  if (!reduce && window.Lenis) {
    lenis = new window.Lenis({ lerp: 0.1, smoothWheel: true, anchors: { offset: 0 }, autoRaf: true });
  }
  var stopScroll = function () { if (lenis) lenis.stop(); };
  var startScroll = function () { if (lenis) lenis.start(); };

  /* Funciones que corren con cada scroll (una vez por cuadro) */
  var onScrollFns = [];
  var scrollQueued = false;
  function runScroll() { scrollQueued = false; var y = window.scrollY; onScrollFns.forEach(function (f) { f(y); }); }
  window.addEventListener('scroll', function () { if (!scrollQueued) { scrollQueued = true; requestAnimationFrame(runScroll); } }, { passive: true });

  /* ------------------------------------------------------------------ */
  /* Header: se esconde al bajar, aparece al subir                       */
  /* ------------------------------------------------------------------ */
  var hdr = document.querySelector('[data-hdr]');
  var lastY = window.scrollY;
  onScrollFns.push(function (y) {
    if (!hdr) return;
    hdr.classList.toggle('is-scrolled', y > 60);
    if (Math.abs(y - lastY) > 6) {
      hdr.classList.toggle('is-hidden', y > lastY && y > window.innerHeight * 0.5 && !document.body.classList.contains('menu-open'));
      lastY = y;
    }
  });

  /* ------------------------------------------------------------------ */
  /* Menú a pantalla completa                                            */
  /* ------------------------------------------------------------------ */
  var menu = document.getElementById('menu');
  var opener = document.querySelector('[data-menu-open]');
  if (menu && opener && menu.showModal) {
    var closeTimer = null;
    var openMenu = function () {
      clearTimeout(closeTimer);
      if (!menu.open) menu.showModal();
      document.body.classList.add('menu-open');
      stopScroll();
      requestAnimationFrame(function () { requestAnimationFrame(function () { menu.classList.add('is-open'); }); });
    };
    var closeMenu = function (then) {
      menu.classList.remove('is-open');
      document.body.classList.remove('menu-open');
      closeTimer = setTimeout(function () { menu.close(); startScroll(); opener.focus({ preventScroll: true }); if (then) then(); }, reduce ? 0 : 650);
    };
    opener.addEventListener('click', openMenu);
    menu.querySelector('[data-menu-close]').addEventListener('click', function () { closeMenu(); });
    menu.addEventListener('cancel', function (ev) { ev.preventDefault(); closeMenu(); });
    $$('a', menu).forEach(function (a) {
      a.addEventListener('click', function (ev) {
        var href = a.getAttribute('href') || '';
        var hash = href.indexOf('#') > -1 ? href.slice(href.indexOf('#')) : '';
        if (hash && a.pathname === location.pathname) {
          ev.preventDefault();
          closeMenu(function () {
            var target = document.querySelector(hash);
            if (target) { if (lenis) lenis.scrollTo(target); else target.scrollIntoView(); }
          });
        }
      });
    });
  }

  /* ------------------------------------------------------------------ */
  /* Texto que aparece: letra por letra o renglón por renglón            */
  /* data-reveal="chars|lines", data-reveal-trigger="load", data-reveal-delay */
  /* ------------------------------------------------------------------ */
  function splitWords(el, mode) {
    var walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT, null);
    var nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    var ci = 0;
    nodes.forEach(function (node) {
      var parts = node.nodeValue.split(/(\s+)/);
      var frag = document.createDocumentFragment();
      parts.forEach(function (part) {
        if (!part) return;
        if (/^\s+$/.test(part)) { frag.appendChild(document.createTextNode(' ')); return; }
        var w = document.createElement('span');
        w.className = 'rw';
        if (mode === 'chars') {
          Array.from(part).forEach(function (ch) {
            var c = document.createElement('span');
            c.className = 'rc';
            c.textContent = ch;
            c.style.setProperty('--dl', '0s');
            c.setAttribute('data-ci', ci++);
            w.appendChild(c);
          });
        } else {
          var i = document.createElement('span');
          i.className = 'ri';
          i.textContent = part;
          w.appendChild(i);
        }
        frag.appendChild(w);
      });
      node.parentNode.replaceChild(frag, node);
    });
  }
  function setLineDelays(el) {
    var delay = parseFloat(el.getAttribute('data-reveal-delay')) || 0;
    var line = -1, lastTop = null;
    $$('.rw', el).forEach(function (w) {
      var top = Math.round(w.getBoundingClientRect().top);
      if (lastTop === null || Math.abs(top - lastTop) > 4) { line++; lastTop = top; }
      w.firstChild.style.setProperty('--dl', (delay + line * 0.08).toFixed(2) + 's');
    });
  }
  var revealEls = $$('[data-reveal]');
  if (reduce) {
    revealEls.forEach(function (el) { el.classList.add('is-split', 'is-revealed'); });
  } else {
    revealEls.forEach(function (el) {
      var mode = el.getAttribute('data-reveal') === 'chars' ? 'chars' : 'lines';
      if (mode === 'chars') el.setAttribute('aria-label', el.textContent.replace(/\s+/g, ' ').trim());
      splitWords(el, mode);
      if (mode === 'chars') {
        var delay = parseFloat(el.getAttribute('data-reveal-delay')) || 0;
        $$('.rw', el).forEach(function (w) { w.setAttribute('aria-hidden', 'true'); });
        $$('.rc', el).forEach(function (c) { c.style.setProperty('--dl', (delay + c.getAttribute('data-ci') * 0.02).toFixed(3) + 's'); });
        el.style.setProperty('--rd', '120%');
        el.style.setProperty('--rt', '.95s');
      } else {
        el.style.setProperty('--rd', '125%');
        el.style.setProperty('--rt', '.75s');
      }
      el.classList.add('is-split');
    });
    var fontsReady = (document.fonts && document.fonts.ready) ? document.fonts.ready : Promise.resolve();
    var timeout = new Promise(function (r) { setTimeout(r, 1200); });
    Promise.race([fontsReady, timeout]).then(function () {
      revealEls.forEach(function (el) { if (el.getAttribute('data-reveal') !== 'chars') setLineDelays(el); });
      var play = function (el) { requestAnimationFrame(function () { requestAnimationFrame(function () { el.classList.add('is-revealed'); }); }); };
      var later = [];
      revealEls.forEach(function (el) { if (el.getAttribute('data-reveal-trigger') === 'load') play(el); else later.push(el); });
      if ('IntersectionObserver' in window) {
        var rio = new IntersectionObserver(function (entries) {
          entries.forEach(function (en) { if (en.isIntersecting) { play(en.target); rio.unobserve(en.target); } });
        }, { rootMargin: '0px 0px -9% 0px' });
        later.forEach(function (el) { rio.observe(el); });
      } else later.forEach(play);
    });
  }

  /* Bloques que aparecen al hacer scroll */
  var items = $$('.reveal');
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('is-in'); io.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.06 });
    items.forEach(function (el) { io.observe(el); });
  } else {
    items.forEach(function (el) { el.classList.add('is-in'); });
  }

  /* ------------------------------------------------------------------ */
  /* Hero de la pieza: el título cae detrás de la bolsa, que sube y gira */
  /* ------------------------------------------------------------------ */
  var ph = document.querySelector('[data-ph]');
  if (ph) {
    var stage = ph.querySelector('[data-ph-stage]');
    var title = ph.querySelector('[data-ph-title]');
    var meta = ph.querySelector('[data-ph-meta]');
    var bag = ph.querySelector('[data-ph-bag]');
    var mobileMq = window.matchMedia('(max-width: 1024px)');
    var fitHero = function () {
      stage.style.removeProperty('--ph-fit');
      stage.style.removeProperty('--ph-rest-y');
      stage.style.removeProperty('--ph-meta-top');
      var mobile = mobileMq.matches;
      var hdrH = hdr ? hdr.offsetHeight : 80;
      var safeTop = hdrH + 10 + (mobile ? meta.offsetHeight + 16 : 0);
      var limit = bag.offsetTop - 22;
      var fit = 1;
      // ancho: que ninguna palabra se salga
      if (title.scrollWidth > title.clientWidth + 1) { fit = (title.clientWidth / title.scrollWidth) * 0.98; stage.style.setProperty('--ph-fit', fit); }
      // alto: que el título quepa arriba de la bolsa
      var h = title.offsetHeight;
      if (h > limit - safeTop) { fit *= (limit - safeTop) / h; stage.style.setProperty('--ph-fit', fit); }
      var s = title.offsetHeight;
      var restY = clamp((safeTop + limit) / 2, safeTop + s / 2, Math.max(safeTop + s / 2, limit - s / 2));
      stage.style.setProperty('--ph-rest-y', restY + 'px');
      // el título cae hasta quedar detrás de la bolsa (que sube)
      var rise = parseFloat(getComputedStyle(ph).getPropertyValue('--ph-rise')) * window.innerHeight / 100 || 0;
      var target = bag.offsetTop + bag.offsetHeight * (mobile ? 0.5 : 0.58) + rise;
      stage.style.setProperty('--ph-fall', (target - restY) + 'px');
      if (mobile) {
        stage.style.setProperty('--ph-meta-top', Math.max(hdrH + 4, restY - s / 2 - 16 - meta.offsetHeight) + 'px');
        stage.style.setProperty('--ph-meta-shift', '0px'); // «Pieza 02 de 12» se va con la página
        return;
      }
      stage.style.setProperty('--ph-meta-shift', Math.max(0, target + s / 2 + 50 - meta.offsetTop) + 'px');
    };
    var setProgress = function (y) {
      var p = reduce ? 0 : clamp(y / (window.innerHeight * 0.4), 0, 1);
      stage.style.setProperty('--ph', p.toFixed(4));
    };
    fitHero();
    if (!cssScroll) {
      setProgress(window.scrollY);
      onScrollFns.push(setProgress);
    }
    onWidthResize(function () { fitHero(); if (!cssScroll) setProgress(window.scrollY); });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(fitHero);
  }

  /* Botón fijo de WhatsApp: aparece después del hero y se esconde en el pie */
  var fab = document.querySelector('[data-fab]');
  var ftr = document.querySelector('.ftr');
  if (fab) {
    onScrollFns.push(function (y) {
      var nearEnd = ftr && ftr.getBoundingClientRect().top < window.innerHeight - 40;
      fab.classList.toggle('is-on', y > window.innerHeight * 0.7 && !nearEnd);
    });
  }
  runScroll();

  /* ------------------------------------------------------------------ */
  /* Etiqueta que sigue al cursor ("Arrastra", "Ver pieza")              */
  /* ------------------------------------------------------------------ */
  if (fine && !reduce) {
    var cur = document.createElement('div');
    cur.className = 'cursor';
    cur.setAttribute('aria-hidden', 'true');
    cur.innerHTML = '<span class="cursor__pill"><span class="cursor__dia"></span><span class="cursor__txt"></span></span>';
    document.body.appendChild(cur);
    var txt = cur.querySelector('.cursor__txt');
    var mx = -100, my = -100, cx = -100, cy = -100, running = false, active = false;
    var loop = function () {
      cx += (mx - cx) * 0.18; cy += (my - cy) * 0.18;
      cur.style.transform = 'translate3d(' + cx.toFixed(1) + 'px,' + cy.toFixed(1) + 'px,0)';
      if (active || Math.abs(mx - cx) > 0.5 || Math.abs(my - cy) > 0.5) requestAnimationFrame(loop); else running = false;
    };
    var showCursor = function (t) {
      txt.textContent = t; cur.classList.add('is-on');
      if (!active) { cx = mx; cy = my; }
      active = true;
      if (!running) { running = true; requestAnimationFrame(loop); }
    };
    var hideCursor = function () { active = false; cur.classList.remove('is-on'); };
    window.addEventListener('pointermove', function (ev) {
      if (ev.pointerType !== 'mouse') return;
      mx = ev.clientX; my = ev.clientY;
      if (!running) { running = true; requestAnimationFrame(loop); }
    }, { passive: true });
    document.addEventListener('pointerover', function (ev) {
      if (ev.pointerType !== 'mouse') return;
      var el = ev.target.closest && ev.target.closest('[data-cursor]');
      if (el) showCursor(el.getAttribute('data-cursor')); else if (active) hideCursor();
    });
    document.addEventListener('pointerleave', hideCursor);
  }

  /* ------------------------------------------------------------------ */
  /* Tarjetas: al pasar el cursor caen los colores de la paleta          */
  /* ------------------------------------------------------------------ */
  if (fine && !reduce) {
    $$('.pc[data-dots]').forEach(function (card) {
      var box = card.querySelector('.pc__phys');
      var colors = card.getAttribute('data-dots').split(',');
      var balls = [], raf = 0, last = 0, floor = true;
      var step = function (t) {
        var dt = Math.min(0.033, (t - last) / 1000 || 0.016); last = t;
        var W = box.clientWidth, H = box.clientHeight, g = 2600 * (W / 360);
        var alive = 0, i, j;
        balls.forEach(function (b) {
          b.vy += g * dt; b.x += b.vx * dt; b.y += b.vy * dt; b.a += b.va * dt;
          if (b.x < b.r) { b.x = b.r; b.vx *= -0.5; }
          if (b.x > W - b.r) { b.x = W - b.r; b.vx *= -0.5; }
          if (floor && b.y > H - b.r) { b.y = H - b.r; b.vy *= -0.32; b.vx *= 0.9; b.va *= 0.9; }
        });
        for (i = 0; i < balls.length; i++) {
          for (j = i + 1; j < balls.length; j++) {
            var a = balls[i], c = balls[j];
            var dx = c.x - a.x, dy = c.y - a.y, d = Math.sqrt(dx * dx + dy * dy) || 0.01, min = a.r + c.r;
            if (d < min) {
              var nx = dx / d, ny = dy / d, push = (min - d) / 2;
              a.x -= nx * push; a.y -= ny * push; c.x += nx * push; c.y += ny * push;
              var rv = (c.vx - a.vx) * nx + (c.vy - a.vy) * ny;
              if (rv < 0) { var imp = -rv * 0.6; a.vx -= nx * imp; a.vy -= ny * imp; c.vx += nx * imp; c.vy += ny * imp; }
            }
          }
        }
        balls.forEach(function (b) {
          b.el.style.transform = 'translate3d(' + (b.x - b.r).toFixed(1) + 'px,' + (b.y - b.r).toFixed(1) + 'px,0) rotate(' + b.a.toFixed(1) + 'deg)';
          if (b.y - b.r < H + 10) alive++;
        });
        if (!floor && !alive) { balls.forEach(function (b) { b.el.remove(); }); balls = []; raf = 0; return; }
        raf = requestAnimationFrame(step);
      };
      card.addEventListener('pointerenter', function (ev) {
        if (ev.pointerType !== 'mouse') return;
        floor = true;
        balls.forEach(function (b) { b.el.remove(); });
        balls = [];
        var W = box.clientWidth;
        for (var k = 0; k < 9; k++) {
          var r = W * (0.1 + Math.random() * 0.075);
          var el = document.createElement('i');
          el.style.width = el.style.height = (r * 2).toFixed(1) + 'px';
          el.style.setProperty('--c', colors[k % colors.length]);
          el.style.transform = 'translate3d(0,-200%,0)';
          box.appendChild(el);
          balls.push({ el: el, r: r, x: r + Math.random() * (W - 2 * r), y: -r - k * W * 0.16 - Math.random() * 30,
                       vx: (Math.random() - 0.5) * 120, vy: 0, a: 0, va: (Math.random() - 0.5) * 90 });
        }
        if (!raf) { last = performance.now(); raf = requestAnimationFrame(step); }
      });
      card.addEventListener('pointerleave', function () { floor = false; });
    });
  }

  /* ------------------------------------------------------------------ */
  /* Foto ampliada                                                       */
  /* ------------------------------------------------------------------ */
  var lightbox = (function () {
    if (!window.HTMLDialogElement) return null;
    var dlg = document.createElement('dialog');
    dlg.className = 'lb';
    dlg.setAttribute('aria-label', 'Foto ampliada');
    dlg.innerHTML = '<button class="lb__close" type="button">Cerrar</button><img alt="">';
    document.body.appendChild(dlg);
    var im = dlg.querySelector('img');
    dlg.querySelector('button').addEventListener('click', function () { dlg.close(); });
    dlg.addEventListener('click', function (e) { if (e.target === dlg || e.target === im) dlg.close(); });
    dlg.addEventListener('close', startScroll);
    return function (src, alt) { im.src = src; im.alt = alt || ''; dlg.showModal(); stopScroll(); };
  })();

  /* ------------------------------------------------------------------ */
  /* Carrusel de fotos infinito: se arrastra con inercia y parallax      */
  /* ------------------------------------------------------------------ */
  $$('[data-ps]').forEach(function (ps) {
    var track = ps.querySelector('[data-ps-track]');
    var originals = $$('.ps__slide', track);
    if (!originals.length) return;
    ps.classList.add('is-ready');
    track.setAttribute('data-lenis-prevent-horizontal', '');
    var slides = originals.slice();
    var w = 0, stepW = 1, centerX = 0, x = 0, target = 0, raf = 0, last = 0, momentum = 0;
    var dragging = false, startX = 0, startT = 0, moved = 0, samples = [];
    var measure = function () {
      w = originals[0].offsetWidth;
      var gap = parseFloat(getComputedStyle(ps).getPropertyValue('--ps-gap')) || 24;
      stepW = w + gap;
      centerX = track.clientWidth / 2;
      // copias para que nunca se vea un hueco
      while (slides.length * stepW < track.clientWidth * 2 + stepW * 2) {
        originals.forEach(function (o) {
          var c = o.cloneNode(true);
          c.setAttribute('aria-hidden', 'true');
          $$('video', c).forEach(function (v) { v.removeAttribute('aria-label'); });
          track.appendChild(c);
          slides.push(c);
        });
      }
    };
    var render = function () {
      var total = slides.length * stepW, bleed = w * 0.14;
      for (var i = 0; i < slides.length; i++) {
        var pos = ((i * stepW + x) % total + total) % total;
        if (pos > total / 2) pos -= total;
        slides[i].style.transform = 'translate3d(' + (centerX - w / 2 + pos).toFixed(2) + 'px,0,0)';
        var off = clamp(-pos / (centerX || 1), -1.5, 1.5) * bleed * 0.6;
        slides[i].firstElementChild.style.transform = 'translate3d(calc(-50% + ' + off.toFixed(2) + 'px),0,0)';
      }
    };
    var snap = function () { momentum = 0; target = Math.round(target / stepW) * stepW; kick(); };
    var tick = function (t) {
      var dt = Math.min(0.05, (t - last) / 1000 || 0.016); last = t;
      if (!dragging && Math.abs(momentum) > 0.4) {
        target += momentum * dt * 60; momentum *= Math.pow(0.93, dt * 60);
        if (Math.abs(momentum) <= 0.4) snap();
      }
      x += (target - x) * (1 - Math.pow(1 - 0.085, dt * 60));
      render();
      if (dragging || Math.abs(target - x) > 0.2 || Math.abs(momentum) > 0.4) raf = requestAnimationFrame(tick);
      else { x = target; render(); raf = 0; }
    };
    var kick = function () { if (!raf) { last = performance.now(); raf = requestAnimationFrame(tick); } };
    var centerSlide = function () {
      var best = null, bd = Infinity, tr = track.getBoundingClientRect();
      slides.forEach(function (s) {
        var r = s.getBoundingClientRect(), d = Math.abs(r.left + r.width / 2 - (tr.left + tr.width / 2));
        if (d < bd) { bd = d; best = s; }
      });
      return best;
    };
    var openSlide = function (s) { if (s && s.getAttribute('data-full') && lightbox) { lightbox(s.getAttribute('data-full'), s.getAttribute('data-alt')); return true; } return false; };
    measure(); render();
    onWidthResize(function () { var idx = Math.round(target / stepW); measure(); target = x = idx * stepW; render(); });

    track.addEventListener('pointerdown', function (ev) {
      if (ev.button !== 0) return;
      dragging = true; moved = 0; momentum = 0; startX = ev.clientX; startT = target; samples = [{ x: ev.clientX, t: performance.now() }];
      track.setPointerCapture(ev.pointerId);
      ps.classList.add('is-dragging');
      kick();
    });
    track.addEventListener('pointermove', function (ev) {
      if (!dragging) return;
      var dx = ev.clientX - startX;
      moved = Math.max(moved, Math.abs(dx));
      target = startT + dx;
      samples.push({ x: ev.clientX, t: performance.now() });
      if (samples.length > 6) samples.shift();
    });
    var end = function (ev) {
      if (!dragging) return;
      dragging = false;
      ps.classList.remove('is-dragging');
      if (moved < 6 && ev && ev.type === 'pointerup') {
        var hit = document.elementFromPoint(ev.clientX, ev.clientY);
        openSlide(hit && hit.closest('.ps__slide'));
        snap();
        return;
      }
      var a = samples[0], b = samples[samples.length - 1];
      var v = (b.t > a.t && performance.now() - b.t < 80) ? (b.x - a.x) / (b.t - a.t) : 0;
      momentum = clamp(v * 16, -90, 90);
      if (Math.abs(momentum) <= 0.4) snap(); else kick();
    };
    track.addEventListener('pointerup', end);
    track.addEventListener('pointercancel', end);
    track.addEventListener('wheel', function (ev) {
      if (Math.abs(ev.deltaX) <= Math.abs(ev.deltaY)) return;
      ev.preventDefault();
      momentum = 0;
      target -= ev.deltaX;
      clearTimeout(track._snapT);
      track._snapT = setTimeout(snap, 140);
      kick();
    }, { passive: false });
    track.addEventListener('keydown', function (ev) {
      if (ev.key === 'ArrowRight') { ev.preventDefault(); momentum = 0; target = Math.round(target / stepW) * stepW - stepW; kick(); }
      else if (ev.key === 'ArrowLeft') { ev.preventDefault(); momentum = 0; target = Math.round(target / stepW) * stepW + stepW; kick(); }
      else if ((ev.key === 'Enter' || ev.key === ' ') && openSlide(centerSlide())) ev.preventDefault();
    });
  });

  /* ------------------------------------------------------------------ */
  /* Carrusel de "otras piezas": arrastre con el mouse e inercia         */
  /* ------------------------------------------------------------------ */
  $$('[data-drag-track]').forEach(function (tr) {
    tr.setAttribute('data-lenis-prevent-horizontal', '');
    var down = false, dragging = false, sx = 0, sy = 0, sl = 0, samples = [], v = 0, raf = 0, blockClick = false;
    tr.addEventListener('pointerdown', function (ev) {
      if (ev.pointerType !== 'mouse' || ev.button !== 0) return;
      ev.preventDefault(); // evita arrastrar la imagen o el enlace
      down = true; dragging = false; sx = ev.clientX; sy = ev.clientY; sl = tr.scrollLeft; samples = [{ x: ev.clientX, t: performance.now() }];
      cancelAnimationFrame(raf);
    });
    window.addEventListener('pointermove', function (ev) {
      if (!down) return;
      var dx = ev.clientX - sx, dy = ev.clientY - sy;
      if (!dragging) {
        if (Math.abs(dx) < 8 || Math.abs(dx) < Math.abs(dy)) return;
        dragging = true; tr.classList.add('is-drag'); sx = ev.clientX; sl = tr.scrollLeft; dx = 0;
      }
      tr.scrollLeft = sl - dx;
      samples.push({ x: ev.clientX, t: performance.now() });
      if (samples.length > 6) samples.shift();
    });
    window.addEventListener('pointerup', function () {
      if (!down) return;
      down = false;
      if (!dragging) return;
      blockClick = true; setTimeout(function () { blockClick = false; }, 0);
      var a = samples[0], b = samples[samples.length - 1];
      v = (b.t > a.t && performance.now() - b.t < 80) ? (b.x - a.x) / (b.t - a.t) * 18 : 0;
      var glide = function () {
        if (Math.abs(v) > 0.5) { tr.scrollLeft -= v; v *= 0.92; raf = requestAnimationFrame(glide); return; }
        var pad = parseFloat(getComputedStyle(tr).scrollPaddingLeft) || 0, best = tr.scrollLeft, bd = Infinity;
        $$('.pc', tr).forEach(function (c) { var d = Math.abs(c.offsetLeft - pad - tr.scrollLeft); if (d < bd) { bd = d; best = c.offsetLeft - pad; } });
        tr.scrollTo({ left: best, behavior: 'smooth' });
        setTimeout(function () { tr.classList.remove('is-drag'); }, 500);
      };
      glide();
    });
    tr.addEventListener('click', function (ev) { if (blockClick || tr.classList.contains('is-drag')) { ev.preventDefault(); ev.stopPropagation(); } }, true);
  });

  /* ------------------------------------------------------------------ */
  /* Saludo: si alguien se apuntó a las novedades, su nombre se guarda   */
  /* SOLO en su navegador (no se manda a ningún lado) para saludarle y   */
  /* ponerlo en el mensaje de WhatsApp. «¿No eres…?» lo borra.           */
  /* ------------------------------------------------------------------ */
  var NOMBRE_KEY = 'zv-nombre';
  var primerNombre = function (t) {
    var w = String(t || '').trim().split(/\s+/)[0] || '';
    w = w.replace(/[<>"'`]/g, '').slice(0, 30);
    return w ? w.charAt(0).toUpperCase() + w.slice(1) : '';
  };
  var leerNombre = function () { try { return primerNombre(localStorage.getItem(NOMBRE_KEY)); } catch (e) { return ''; } };
  var guardarNombre = function (n) { try { if (n) localStorage.setItem(NOMBRE_KEY, n); else localStorage.removeItem(NOMBRE_KEY); } catch (e) {} };

  /* Mensajes de WhatsApp: «Hola ZAVALA, soy Ana. Me interesa…» */
  var waLinks = $$('a[href^="https://wa.me/"]');
  waLinks.forEach(function (a) { a.setAttribute('data-wa', a.getAttribute('href')); });
  var nombreEnWhatsApp = function (n) {
    waLinks.forEach(function (a) {
      var orig = a.getAttribute('data-wa'), q = orig.indexOf('?text=');
      if (!n || q < 0) { a.setAttribute('href', orig); return; }
      var t = decodeURIComponent(orig.slice(q + 6)), pre = 'Hola ZAVALA, ';
      if (t.indexOf(pre) === 0) {
        var resto = t.slice(pre.length);
        t = pre + 'soy ' + n + '. ' + resto.charAt(0).toUpperCase() + resto.slice(1);
      }
      a.setAttribute('href', orig.slice(0, q) + '?text=' + encodeURIComponent(t));
    });
  };

  /* Pie de página: en vez del formulario, «Ya estás en la lista» */
  var nlForm = document.querySelector('[data-nl]');
  var nlLead = nlForm && nlForm.querySelector('.nl__lead');
  var nlLeadOrig = nlLead ? nlLead.textContent : '';
  var nlHi = null;
  var pieConNombre = function (n, nuevo) {
    if (!nlForm) return;
    if (!nlHi) {
      nlHi = document.createElement('div');
      nlHi.className = 'nl__hi';
      nlHi.innerHTML = '<p class="nl__hi-ok">Ya estás en la lista ✓</p><button type="button" class="nl__forget"></button>';
      nlForm.querySelector('.nl__form').appendChild(nlHi);
      nlHi.querySelector('button').addEventListener('click', olvidar);
    }
    nlForm.classList.toggle('is-known', !!n);
    if (n) {
      nlLead.textContent = (nuevo ? '¡Listo, ' + n + '!' : 'Hola de nuevo, ' + n + '.') + ' Te avisaremos cuando haya piezas nuevas o vuelva un diseño.';
      nlHi.querySelector('button').textContent = '¿No eres ' + n + '?';
    } else {
      nlLead.textContent = nlLeadOrig;
    }
  };

  /* Saludo discreto, una vez por visita */
  var toast = null;
  var saludar = function (n) {
    if (!n) return;
    try { if (sessionStorage.getItem('zv-hola')) return; sessionStorage.setItem('zv-hola', '1'); } catch (e) {}
    if (toast) toast.remove();
    toast = document.createElement('div');
    toast.className = 'hola';
    toast.setAttribute('role', 'status');
    toast.innerHTML = '<span class="hola__t"></span><button type="button" class="hola__x" aria-label="Cerrar">×</button>';
    toast.querySelector('.hola__t').textContent = 'Hola de nuevo, ' + n;
    document.body.appendChild(toast);
    var t = toast;
    var cerrar = function () { t.classList.remove('is-in'); setTimeout(function () { t.remove(); }, 600); };
    t.querySelector('.hola__x').addEventListener('click', cerrar);
    requestAnimationFrame(function () { requestAnimationFrame(function () { t.classList.add('is-in'); }); });
    setTimeout(cerrar, 5200);
  };

  var olvidar = function () {
    guardarNombre('');
    nombreEnWhatsApp('');
    pieConNombre('');
    if (toast) toast.remove();
    var f = nlForm && nlForm.querySelector('input[name="nombre"]');
    if (f) f.focus();
  };

  var conocido = leerNombre();
  if (conocido) {
    nombreEnWhatsApp(conocido);
    pieConNombre(conocido);
    setTimeout(function () { saludar(conocido); }, 1400);
  }
  var _guardar = guardarNombre;
  guardarNombre = function (n, nuevo) { _guardar(n); nombreEnWhatsApp(n); pieConNombre(n, nuevo); };

  /* ------------------------------------------------------------------ */
  /* Formulario de novedades: envía nombre y correo a Google Sheets      */
  /* ------------------------------------------------------------------ */
  $$('[data-nl]').forEach(function (form) {
    var btn = form.querySelector('button[type="submit"]');
    var msg = form.querySelector('.nl__msg');
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      if (!form.checkValidity()) { form.reportValidity(); return; }
      var data = new URLSearchParams(new FormData(form));
      if (data.get('empresa')) { form.reset(); msg.textContent = '¡Gracias! Ya estás en la lista.'; return; }
      data.append('pagina', location.pathname);
      btn.disabled = true;
      msg.textContent = 'Enviando…';
      var nombre = primerNombre(data.get('nombre'));
      fetch(form.action, { method: 'POST', mode: 'no-cors', body: data })
        .then(function () {
          form.reset(); msg.textContent = '¡Gracias! Ya estás en la lista. Te avisaremos de las piezas nuevas.';
          try { sessionStorage.setItem('zv-hola', '1'); } catch (e) {} // en esta visita ya no hace falta saludar
          setTimeout(function () { guardarNombre(nombre, true); }, 2200); // deja leer el «¡Gracias!»
          if (window.umami && umami.track) umami.track('Suscripción a novedades'); // solo cuenta, sin datos
        })
        .catch(function () { msg.textContent = 'No se pudo enviar. Intenta de nuevo o escríbenos por WhatsApp.'; })
        .then(function () { btn.disabled = false; });
    });
  });

  /* ------------------------------------------------------------------ */
  /* Videos: solo se reproducen cuando están a la vista                  */
  /* ------------------------------------------------------------------ */
  var vids = $$('video[data-autoplay]');
  if (reduce) {
    vids.forEach(function (v) { v.removeAttribute('autoplay'); v.pause(); v.setAttribute('controls', ''); });
  } else if ('IntersectionObserver' in window) {
    var vo = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        var v = en.target;
        if (en.isIntersecting) { if (v.preload === 'none') v.preload = 'auto'; var p = v.play(); if (p && p.catch) p.catch(function () {}); }
        else v.pause();
      });
    }, { threshold: 0.2 });
    vids.forEach(function (v) { vo.observe(v); });
  }

  /* ------------------------------------------------------------------ */
  /* Parallax suave (fotos del inicio)                                   */
  /* ------------------------------------------------------------------ */
  var par = $$('[data-parallax]');
  par.forEach(function (el) { el.style.setProperty('--pk', parseFloat(el.getAttribute('data-parallax')) || 0); });
  if (par.length && !reduce && !cssScroll) {
    var off = par.map(function () { return 0; });
    var upd = function () {
      var vh = window.innerHeight, rects = par.map(function (el) { return el.getBoundingClientRect(); });
      par.forEach(function (el, i) {
        var r = rects[i], top = r.top - off[i]; // posición sin el desplazamiento que ya le pusimos
        if (r.bottom < -200 || top > vh + 200) return;
        var k = parseFloat(el.getAttribute('data-parallax')) || 0;
        off[i] = (top + r.height / 2 - vh / 2) * k;
        el.style.transform = 'translate3d(0,' + off[i].toFixed(1) + 'px,0)';
      });
    };
    onScrollFns.push(upd);
    window.addEventListener('resize', upd);
    upd();
  }
})();
