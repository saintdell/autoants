/*! film.js · autoants film-sites engine · MIT · no dependencies
   Scroll-scrubbed frame films on a canvas, chapters, play button, one-flick scenes,
   progress meter, reduced-motion stills, before/after slider, honest count-ups.
   Markup contract and rules: ../README.md */
(function () {
  'use strict';
  var W = window, D = document;
  var RM = W.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var PHONE_Q = '(orientation: portrait) and (max-width: 900px)'; // same query as the poster <source>
  var CONC = 6, LEAN_BEHIND = 24, LEAN_AHEAD = 48;
  var clamp = function (v, a, b) { return v < a ? a : v > b ? b : v; };
  var ease = function (t) { return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
  var num = function (v, d) { v = parseFloat(v); return isNaN(v) ? d : v; };
  var NUM = /^(\D*)([\d,]*\.?\d+)(.*)$/;
  var films = [];

  function Film(el) {
    var q = function (s) { return el.querySelector(s); }, ds = el.dataset;
    this.el = el; this.src = ds.film;
    this.vh = num(ds.filmHeight, 400);
    this.fps = num(ds.filmFps, 20);
    this.smooth = clamp(num(ds.filmSmooth, .22), .05, 1);
    this.scene = ds.filmMode === 'scene';
    this.phoneQ = ds.filmPhoneQuery || PHONE_Q;
    // optional vertical anchor for the cover-fit frame (0 top, .5 centre, 1 bottom) on screens matching a query
    this.anchorQ = ds.filmAnchorQuery || ''; this.anchorY = clamp(num(ds.filmAnchorY, .5), 0, 1);
    this.sticky = q('.film__sticky') || el;
    this.canvas = q('canvas.film__canvas');
    this.play = q('.film__play');
    this.meter = q('.film__meter');
    this.meterLabel = q('.film__meter-label');
    this.nums = [].slice.call(el.querySelectorAll('[data-film-number]')).map(function (n) {
      var t = n.textContent, m = t.match(NUM) || ['', '', '0', ''], fr = (n.dataset.filmFrames || '').split(',');
      return { n: n, text: t, pre: m[1], post: m[3], a: num(n.dataset.filmNumber, 0), b: num(m[2].replace(/,/g, ''), 0),
        f0: num(fr[0], NaN), f1: num(fr[1], NaN) };
    });
    this.ch = [].slice.call(el.querySelectorAll('.film__chapter')).map(function (n) {
      var c = n.dataset;
      return { n: n, from: num(c.from, 0), to: num(c.to, 0), cin: num(c.in, .35), cout: num(c.out, .9), title: c.title || '' };
    });
    this.cur = -1; this.fpos = 0; this.drawn = -1; this.gen = 0; this.near = false;
    this.lastWheel = 0; this.lastAbs = 0; this.lastDir = 0; this.glideEnd = 0;
  }

  Film.prototype.init = function () {
    var self = this;
    return fetch(this.src).then(function (r) { return r.json(); }).then(function (m) {
      if (self.el.hasAttribute('data-film-off')) return;   // the page already fell back to its static layout
      self.m = m; self.base = new URL(self.src, location.href); self.count = m.count;
      if (RM || !self.canvas) return self.stills();
      self.live();
    }).catch(function (e) { console.warn('film: manifest failed', self.src, e); });
  };

  Film.prototype.url = function (i, set) {
    var m = this.m, s = m.sets[set || this.set];
    var f = m.file.replace(/%0(\d)d/, function (_, w) { return String(i + (m.start || 0)).padStart(+w, '0'); });
    return new URL(s.path + f, this.base).href;
  };

  Film.prototype.pickSet = function () {
    var s = this.m.sets, want = s.phone && W.matchMedia(this.phoneQ).matches ? 'phone' : (s.desktop ? 'desktop' : Object.keys(s)[0]);
    if (want === this.set) return;
    this.set = want; this.gen++; this.active = 0; this.drawn = -1;
    this.img = new Array(this.count); this.state = new Uint8Array(this.count); // 0 none, 1 loading, 2 ready, 3 failed
    this.lean = want === 'phone' || (navigator.deviceMemory || 8) <= 2;
    this.pump();
  };

  // ---- reduced motion / no canvas: one still per chapter, stacked (the same layout as no JS)
  Film.prototype.stills = function () {
    var self = this, set = this.m.sets.phone && W.matchMedia(this.phoneQ).matches ? 'phone' : 'desktop';
    this.el.classList.add('film--still');
    this.ch.forEach(function (c) {
      if (c.n.querySelector('.film__still')) return;
      var im = new Image();
      im.className = 'film__still'; im.alt = c.n.dataset.alt || ''; im.loading = 'lazy'; im.decoding = 'async';
      im.src = self.url(Math.round((c.from + c.to) / 2), set);
      c.n.insertBefore(im, c.n.firstChild);
    });
  };

  // ---- live film
  Film.prototype.live = function () {
    var self = this, el = this.el;
    el.classList.add('film--live');
    el.style.setProperty('--film-h', this.vh);
    this.ctx = this.canvas.getContext('2d', { alpha: false });
    this.pickSet();
    this.resize();
    if (this.play) { this.play.hidden = false; this.playLabel = this.play.textContent; this.play.addEventListener('click', function () { self.toggle(); }); }
    if (this.meter) this.meter.hidden = false;
    this.stops = this.makeStops();
    if ('IntersectionObserver' in W) {
      new IntersectionObserver(function (e) {
        self.near = e[e.length - 1].isIntersecting;
        if (self.near) { self.started = true; self.pump(); self.request(); } else self.released = false;
      }, { rootMargin: '250% 0px' }).observe(el);
    } else { this.near = this.started = true; this.pump(); }
    W.matchMedia(this.phoneQ).addEventListener('change', function () { self.pickSet(); self.request(true); });
    if (this.scene) this.bindScene();
    this.request(true);
    el.dispatchEvent(new CustomEvent('film:ready', { detail: { film: this } }));
  };

  Film.prototype.resize = function () {
    var c = this.canvas, dpr = Math.min(W.devicePixelRatio || 1, 2);
    this.stickyTop = this.sticky === this.el ? 0 : parseFloat(W.getComputedStyle(this.sticky).top) || 0;
    var w = Math.round(this.sticky.clientWidth * dpr), h = Math.round(this.sticky.clientHeight * dpr);
    if (c.width !== w || c.height !== h) { c.width = w; c.height = h; this.drawn = -1; }
  };

  // ---- loading in passes: poster, playhead, every 8th, 4th, 2nd, all (phones: detail only near the playhead)
  Film.prototype.next = function () {
    var st = this.state, n = this.count, cur = Math.max(this.cur, 0), p = this.m.poster || 0, i, k, s;
    if (!st[p]) return p;
    if (!st[cur]) return cur;
    var steps = [8, 4, 2, 1];
    for (k = 0; k < steps.length; k++) {
      s = steps[k];
      var lo = 0, hi = n - 1;
      if (this.lean && s < 8) { lo = Math.max(0, cur - 8); hi = Math.min(n - 1, cur + LEAN_AHEAD); }
      for (i = Math.ceil(lo / s) * s; i <= hi; i += s) if (!st[i]) return i;
    }
    if (!st[n - 1]) return n - 1;
    return -1;
  };

  Film.prototype.pump = function () {
    if (!this.started || !this.m) return;
    var i;
    while (this.active < CONC && (i = this.next()) >= 0) this.load(i);
  };

  Film.prototype.load = function (i) {
    var self = this, gen = this.gen, im = new Image();
    this.state[i] = 1; this.active++;
    im.decoding = 'async'; im.src = this.url(i);
    im.decode().then(function () {
      if (gen !== self.gen) return;
      self.img[i] = im; self.state[i] = 2;
      if (self.drawn < 0 || Math.abs(i - self.cur) < Math.abs(self.drawn - self.cur)) self.draw();
    }, function () { if (gen === self.gen) self.state[i] = 3; })
      .then(function () { if (gen === self.gen) { self.active--; self.pump(); } });
  };

  Film.prototype.drop = function () {
    var cur = this.cur, n = this.count, i;
    for (i = 0; i < n; i++) {
      if (this.state[i] === 2 && i % 8 && (i < cur - LEAN_BEHIND || i > cur + LEAN_AHEAD * 2)) { this.img[i] = null; this.state[i] = 0; }
    }
  };

  Film.prototype.draw = function () {
    var n = this.count, cur = clamp(this.cur, 0, n - 1), d, i = -1;
    for (d = 0; d < n && i < 0; d++) {
      if (this.state[cur - d] === 2) i = cur - d; else if (this.state[cur + d] === 2) i = cur + d;
    }
    if (i < 0 || i === this.drawn) return;
    var im = this.img[i], c = this.canvas, s = Math.max(c.width / im.naturalWidth, c.height / im.naturalHeight);
    var w = im.naturalWidth * s, h = im.naturalHeight * s;
    this.ctx.drawImage(im, (c.width - w) / 2, (c.height - h) * this.ay(), w, h);
    this.drawn = i;
    if (!this.shown) { this.shown = true; this.el.classList.add('film--drawn'); }
  };

  Film.prototype.ay = function () { return this.anchorQ && W.matchMedia(this.anchorQ).matches ? this.anchorY : .5; };

  // ---- scroll -> frame
  Film.prototype.geom = function () {
    // off: the sticky's own CSS top (a site with a sticky header pins the film under it); 0 by default
    var r = this.el.getBoundingClientRect(), len = Math.max(1, this.el.offsetHeight - this.sticky.offsetHeight), off = this.stickyTop || 0;
    return { top: r.top + W.scrollY - off, len: len, p: clamp((off - r.top) / len, 0, 1), y: W.scrollY };
  };

  Film.prototype.request = function (force) {
    var self = this;
    if (force) this.force = true;
    if (!this.raf) this.raf = requestAnimationFrame(function () { self.raf = 0; self.tick(); });
  };

  Film.prototype.tick = function () {
    if (!this.near && !this.force) return;
    var g = this.geom(), n = this.count, target = g.p * (n - 1);
    if (g.y < g.top - 4 || g.y > g.top + g.len + 4) this.released = false;
    var d = target - this.fpos;
    this.fpos = Math.abs(d) < .02 || this.force ? target : this.fpos + d * this.smooth;
    var f = Math.round(this.fpos);
    if (f !== this.cur || this.force) {
      this.cur = f; this.force = false;
      if (this.lean) this.drop();
      this.draw(); this.pump();
    }
    this.caption(this.fpos / Math.max(n - 1, 1));
    if (this.fpos !== target) this.request();
  };

  Film.prototype.caption = function (p) {
    var f = p * (this.count - 1), at = -1, el = this.el;
    this.ch.forEach(function (c, k) {
      var local = (f - c.from) / Math.max(c.to - c.from, 1);
      var on = local >= c.cin && (c.cout >= 1 ? local <= 1.001 : local < c.cout);
      if (on !== c.on) { c.on = on; c.n.classList.toggle('is-on', on); }
      if (f >= c.from - .5) at = k;
    });
    if (p === this.lastP && at === this.lastAt) return;
    this.lastP = p; this.lastAt = at;
    el.style.setProperty('--film-p', p.toFixed(4));
    if (this.meterLabel && this.ch.length) {
      var c = this.ch[Math.max(at, 0)];
      this.meterLabel.textContent = (Math.max(at, 0) + 1) + ' / ' + this.ch.length + (c.title ? ' · ' + c.title : '');
    }
    this.nums.forEach(function (x) {
      var q = isNaN(x.f0) ? p : clamp((f - x.f0) / Math.max(x.f1 - x.f0, 1), 0, 1);
      x.n.textContent = q >= .999 ? x.text : x.pre + Math.round(x.a + (x.b - x.a) * q).toLocaleString('en-US') + x.post;
    });
    el.dispatchEvent(new CustomEvent('film:frame', { detail: { frame: this.cur, progress: p, chapter: at } }));
  };

  // ---- play button: scrolls the page through the track, so position stays honest
  Film.prototype.toggle = function () { this.playing ? this.stop() : this.start(); };

  Film.prototype.start = function () {
    var self = this, g = this.geom(), n = this.count;
    var f = (g.y < g.top || g.p >= .999) ? 0 : g.p * (n - 1);
    this.playing = true; this.el.classList.add('film--playing');
    this.setPlay(this.play.dataset.labelPause || 'Pause', true);
    var last = performance.now();
    var stopper = function (e) { if (e.target === self.play || (self.play && self.play.contains(e.target))) return; self.stop(); };
    this.stopEvents = ['wheel', 'touchstart', 'keydown', 'pointerdown'];
    this.stopper = stopper;
    this.stopEvents.forEach(function (t) { W.addEventListener(t, stopper, { passive: true }); });
    var step = function (now) {
      if (!self.playing) return;
      var dt = Math.min(now - last, 100) / 1000; last = now;
      var need = Math.min(n - 1, Math.ceil(f + 1));
      if (self.state[need] >= 2) f = Math.min(n - 1, f + dt * self.fps); // wait for frames instead of skipping
      W.scrollTo({ top: g.top + (f / (n - 1)) * g.len, behavior: 'instant' });
      if (f >= n - 1) return self.stop(true);
      self.playRaf = requestAnimationFrame(step);
    };
    this.playRaf = requestAnimationFrame(step);
  };

  Film.prototype.stop = function (ended) {
    var self = this;
    this.playing = false; cancelAnimationFrame(this.playRaf);
    this.el.classList.remove('film--playing');
    if (this.stopEvents) this.stopEvents.forEach(function (t) { W.removeEventListener(t, self.stopper); });
    this.setPlay(ended ? (this.play.dataset.labelAgain || 'Watch again') : this.playLabel, false);
  };

  Film.prototype.setPlay = function (label, pressed) {
    this.play.textContent = label; this.play.setAttribute('aria-pressed', pressed ? 'true' : 'false');
  };

  // ---- one flick, one scene
  Film.prototype.makeStops = function () {
    var n = this.count - 1, s = [0];
    this.ch.forEach(function (c) {
      var rest = c.cout >= 1 ? Math.max(c.cin, .6) : (c.cin + c.cout) / 2;
      s.push(clamp((c.from + (c.to - c.from) * rest) / n, 0, 1));
    });
    s.push(1);
    return s.sort(function (a, b) { return a - b; }).filter(function (v, i, a) { return !i || v - a[i - 1] > .01; });
  };

  Film.prototype.engaged = function (dir) {
    if (this.released || this.playing || !this.near) return false;
    var g = this.geom();
    return dir > 0 ? (g.y >= g.top - 2 && g.y < g.top + g.len - 2) : (g.y > g.top + 2 && g.y <= g.top + g.len + 2);
  };

  Film.prototype.step = function (dir) {
    var p = this.geom().p, t = null, s = this.stops, i;
    if (dir > 0) { for (i = 0; i < s.length; i++) if (s[i] > p + .004) { t = s[i]; break; } }
    else { for (i = s.length - 1; i >= 0; i--) if (s[i] < p - .004) { t = s[i]; break; } }
    if (t !== null) this.glide(t);
  };

  Film.prototype.glide = function (p) {
    var self = this, g = this.geom(), y0 = g.y, y1 = g.top + p * g.len;
    var ms = clamp(520 + Math.abs(p - g.p) * this.count * 12, 650, 1300), t0 = performance.now();
    this.gliding = true;
    var step = function (now) {
      if (!self.gliding) return;
      var t = clamp((now - t0) / ms, 0, 1);
      W.scrollTo({ top: y0 + (y1 - y0) * ease(t), behavior: 'instant' });
      if (t < 1) self.glideRaf = requestAnimationFrame(step); else { self.gliding = false; self.glideEnd = performance.now(); }
    };
    this.glideRaf = requestAnimationFrame(step);
  };

  Film.prototype.cancelGlide = function () { this.gliding = false; cancelAnimationFrame(this.glideRaf); };

  Film.prototype.bindScene = function () {
    var self = this, ty = null, stepped = false;
    W.addEventListener('wheel', function (e) {
      if (e.ctrlKey) return;
      var dy = e.deltaY * (e.deltaMode === 1 ? 16 : e.deltaMode === 2 ? innerHeight : 1);
      if (Math.abs(dy) < 1) return;
      var now = e.timeStamp, dir = dy > 0 ? 1 : -1, abs = Math.abs(dy);
      var gap = now - self.lastWheel, surge = abs > self.lastAbs * 2.5 && abs > 30, turn = dir !== self.lastDir;
      self.lastWheel = now; self.lastAbs = abs; self.lastDir = dir;
      if (!self.engaged(dir)) return;
      e.preventDefault();
      if (self.gliding) return;
      // a new gesture = a quiet gap, a reversal, or a sudden surge once the glide has settled; momentum tails are none of these
      if (gap > 180 || turn || (surge && now - self.glideEnd > 120)) self.step(dir);
    }, { passive: false });
    D.addEventListener('keydown', function (e) {
      var t = e.target, k = e.key;
      if (t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName))) return;
      if (k === 'Escape') { if (self.engaged(1) || self.engaged(-1) || self.gliding) { self.cancelGlide(); self.released = true; } return; }
      var dir = (k === 'ArrowDown' || k === 'PageDown' || (k === ' ' && !e.shiftKey)) ? 1
        : (k === 'ArrowUp' || k === 'PageUp' || (k === ' ' && e.shiftKey)) ? -1 : 0;
      if (!dir || (t && t.tagName === 'BUTTON' && k === ' ') || !self.engaged(dir)) return;
      e.preventDefault();
      if (!self.gliding) self.step(dir);
    });
    W.addEventListener('touchstart', function (e) { ty = e.touches[0].clientY; stepped = false; }, { passive: true });
    W.addEventListener('touchmove', function (e) {
      if (ty === null) return;
      var dy = ty - e.touches[0].clientY, dir = dy > 0 ? 1 : -1;
      if (Math.abs(dy) < 6 || !self.engaged(dir)) return;
      e.preventDefault();
      if (!stepped && !self.gliding && Math.abs(dy) > 28) { stepped = true; self.step(dir); }
    }, { passive: false });
    W.addEventListener('touchend', function () { ty = null; }, { passive: true });
    W.addEventListener('pointerdown', function (e) { if (e.pointerType === 'mouse' && self.gliding) self.cancelGlide(); }, { passive: true });
  };

  // ---- before / after slider
  function BeforeAfter(el) {
    var self = this;
    this.el = el; this.h = el.querySelector('.ba__handle');
    if (this.h) {
      this.h.hidden = false;
      this.h.addEventListener('keydown', function (e) {
        var k = e.key, v = self.pos;
        if (k === 'ArrowLeft' || k === 'ArrowDown') v -= 5; else if (k === 'ArrowRight' || k === 'ArrowUp') v += 5;
        else if (k === 'Home') v = 0; else if (k === 'End') v = 100; else return;
        e.preventDefault(); self.stopSweep(); self.set(v);
      });
    }
    this.set(num(el.dataset.baStart, 50));
    var drag = null;
    el.addEventListener('pointerdown', function (e) {
      if (e.button) return;
      self.stopSweep();
      drag = { id: e.pointerId, x: e.clientX, y: e.clientY, on: e.pointerType === 'mouse' };
      if (drag.on) { el.setPointerCapture(e.pointerId); self.move(e); e.preventDefault(); }
    });
    el.addEventListener('pointermove', function (e) {
      if (!drag || e.pointerId !== drag.id) return;
      if (!drag.on) { // touch/pen: only a sideways start drags; a vertical start stays a page scroll (touch-action: pan-y)
        var dx = Math.abs(e.clientX - drag.x), dy = Math.abs(e.clientY - drag.y);
        if (dx > 6 && dx > dy) { drag.on = true; el.setPointerCapture(e.pointerId); } else if (dy > 6) { drag = null; return; } else return;
      }
      self.move(e);
    });
    var end = function (e) {
      if (drag && !drag.on && e.type === 'pointerup' && Math.abs(e.clientX - drag.x) < 6) self.move(e); // tap jumps
      drag = null;
    };
    el.addEventListener('pointerup', end); el.addEventListener('pointercancel', end);
    if ('baSweep' in el.dataset && !RM && 'IntersectionObserver' in W) {
      var io = new IntersectionObserver(function (en) {
        if (!en[0].isIntersecting) return;
        io.disconnect(); self.sweep();
      }, { threshold: .6 });
      io.observe(el);
    }
  }
  BeforeAfter.prototype.set = function (v) {
    this.pos = clamp(v, 0, 100);
    this.el.style.setProperty('--ba-pos', this.pos + '%');
    if (this.h) { this.h.setAttribute('aria-valuenow', Math.round(this.pos)); this.h.setAttribute('aria-valuetext', Math.round(this.pos) + '% before'); }
  };
  BeforeAfter.prototype.move = function (e) {
    var r = this.el.getBoundingClientRect();
    this.set((e.clientX - r.left) / r.width * 100);
  };
  BeforeAfter.prototype.sweep = function () { // one pass each way, then home to the start; ~1.8 s
    var self = this, s = this.pos, legs = [[s, 78], [78, 22], [22, s]], k = 0, t0 = performance.now(), ms = 600;
    this.sweeping = true;
    var step = function (now) {
      if (!self.sweeping) return;
      var t = clamp((now - t0) / ms, 0, 1), L = legs[k];
      self.set(L[0] + (L[1] - L[0]) * (.5 - Math.cos(Math.PI * t) / 2));
      if (t >= 1) { if (++k >= legs.length) { self.sweeping = false; return; } t0 = now; }
      requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  };
  BeforeAfter.prototype.stopSweep = function () { this.sweeping = false; };

  // ---- count-up: the HTML holds the real number; we animate from data-count-from and land on the exact text
  function countUp(el) {
    var text = el.textContent, m = text.match(NUM);
    if (!m || RM || !('IntersectionObserver' in W)) return;
    var to = parseFloat(m[2].replace(/,/g, '')), from = num(el.dataset.countFrom, 0);
    var dec = (m[2].split('.')[1] || '').length, comma = m[2].indexOf(',') > -1, ms = num(el.dataset.countMs, 900);
    var io = new IntersectionObserver(function (en) {
      if (!en[0].isIntersecting) return;
      io.disconnect();
      var t0 = performance.now();
      var step = function (now) {
        var t = clamp((now - t0) / ms, 0, 1), v = from + (to - from) * (1 - Math.pow(1 - t, 3));
        var s = comma ? v.toLocaleString('en-US', { minimumFractionDigits: dec, maximumFractionDigits: dec }) : v.toFixed(dec);
        el.textContent = t < 1 ? m[1] + s + m[3] : text;
        if (t < 1) requestAnimationFrame(step);
      };
      requestAnimationFrame(step);
    }, { threshold: .6 });
    io.observe(el);
  }

  // ---- wiring
  var bound = false;
  function onScroll() { films.forEach(function (f) { if (f.m && f.ctx) f.request(); }); }
  function onResize() { films.forEach(function (f) { if (f.m && f.ctx) { f.resize(); f.request(true); } }); }

  function init(root) {
    root = root || D;
    [].forEach.call(root.querySelectorAll('[data-film]'), function (el) {
      if (el._film) return;
      var f = el._film = new Film(el); films.push(f); f.init();
    });
    [].forEach.call(root.querySelectorAll('[data-ba]'), function (el) { if (!el._ba) el._ba = new BeforeAfter(el); });
    [].forEach.call(root.querySelectorAll('[data-count-from]'), function (el) { if (!el._cu) { el._cu = 1; countUp(el); } });
    if (!bound) {
      bound = true;
      W.addEventListener('scroll', onScroll, { passive: true });
      W.addEventListener('resize', onResize, { passive: true });
    }
  }

  W.FilmSites = { init: init, films: films, Film: Film, BeforeAfter: BeforeAfter, reducedMotion: RM };
  if (!(W.FilmSitesConfig && W.FilmSitesConfig.auto === false)) {
    if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', function () { init(); }); else init();
  }
})();
