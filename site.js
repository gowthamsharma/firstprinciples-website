/* First Principles: diagrams draw themselves when seen; five small hands-on widgets. No libraries. */
(function () {
  document.documentElement.classList.add("js");
  var still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---- header shadow once the page scrolls ---- */
  var top = document.querySelector(".top");
  /* CME-style: see-through over the page top, hides while you read down, comes back when you scroll up */
  if (top) {
    var lastY = window.scrollY, ticking = false;
    var menuOpen = function () { var n = document.getElementById("mainnav"); return (n && (n.classList.contains("open") || n.querySelector(".mi.on, .fp-nav-group[open]"))) || top.matches(":hover"); };
    var onScroll = function () {
      var y = Math.max(window.scrollY, 0), h = top.offsetHeight;
      top.classList.toggle("scrolled", y > 8);
      top.classList.toggle("at-top", y < 8);
      if (y < h * 1.5 || menuOpen()) top.classList.remove("hide");
      else if (y > lastY + 4) top.classList.add("hide");
      else if (y < lastY - 4) top.classList.remove("hide");
      lastY = y; ticking = false;
    };
    window.addEventListener("scroll", function () { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
    top.addEventListener("focusin", function () { top.classList.remove("hide"); });
    onScroll();
  }

  /* ---- share rail on articles ---- */
  var art = document.querySelector("article.post");
  if (art) {
    var u = encodeURIComponent(location.href.split("#")[0]), t = encodeURIComponent(document.title);
    var ic = {
      li: '<svg viewBox="0 0 24 24"><path d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM3 9.5h4V21H3zM9.5 9.5h3.8v1.6h.1c.5-1 1.8-2 3.8-2 4 0 4.8 2.6 4.8 6V21h-4v-5.2c0-1.2 0-2.8-1.7-2.8s-2 1.3-2 2.7V21h-4z"/></svg>',
      x: '<svg viewBox="0 0 24 24"><path d="M17.8 3h3.1l-6.8 7.7L22 21h-6.3l-4.9-6.4L5.2 21H2.1l7.3-8.3L1.8 3h6.4l4.4 5.8zm-1.1 16.2h1.7L7.3 4.7H5.5z"/></svg>',
      fb: '<svg viewBox="0 0 24 24"><path d="M14 8.5V6.8c0-.8.5-1 .9-1h2.4V2.1L14 2c-3.7 0-4.5 2.7-4.5 4.5v2H7.4V12h2.1v10H14V12h2.9l.4-3.5z"/></svg>',
      wa: '<svg viewBox="0 0 24 24"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2c-1.5 0-3-.4-4.3-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6.5-.1 1.5-.6 1.7-1.2s.2-1.1.2-1.2-.2-.2-.5-.3z"/></svg>',
      em: '<svg viewBox="0 0 24 24"><path d="M3 5h18a1 1 0 0 1 1 1v12a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1zm9 7.2L4 7.3V17h16V7.3z"/></svg>',
      cp: '<svg viewBox="0 0 24 24"><path d="M10.6 13.4a1 1 0 0 1 0-1.4l3.5-3.5a3 3 0 1 1 4.2 4.2l-2.1 2.1-1.4-1.4 2.1-2.1a1 1 0 1 0-1.4-1.4L12 13.4a1 1 0 0 1-1.4 0zm2.8-2.8a1 1 0 0 1 0 1.4l-3.5 3.5a3 3 0 1 1-4.2-4.2l2.1-2.1 1.4 1.4-2.1 2.1a1 1 0 1 0 1.4 1.4L12 10.6a1 1 0 0 1 1.4 0z"/></svg>'
    };
    var links = [
      ["li", "Share on LinkedIn", "https://www.linkedin.com/sharing/share-offsite/?url=" + u],
      ["x", "Share on X", "https://twitter.com/intent/tweet?url=" + u + "&text=" + t],
      ["fb", "Share on Facebook", "https://www.facebook.com/sharer/sharer.php?u=" + u],
      ["wa", "Share on WhatsApp", "https://wa.me/?text=" + t + "%20" + u],
      ["em", "Share by email", "mailto:?subject=" + t + "&body=" + u]
    ];
    var rail = document.createElement("div"); rail.className = "share"; rail.setAttribute("aria-label", "Share this article");
    links.forEach(function (l) {
      var a = document.createElement("a"); a.href = l[2]; a.title = l[1]; a.setAttribute("aria-label", l[1]); a.innerHTML = ic[l[0]];
      if (l[0] !== "em") { a.target = "_blank"; a.rel = "noopener"; }
      rail.appendChild(a);
    });
    var cb = document.createElement("button"); cb.type = "button"; cb.title = "Copy link"; cb.setAttribute("aria-label", "Copy link"); cb.innerHTML = ic.cp;
    var ok = document.createElement("span"); ok.className = "ok"; ok.textContent = "Link copied";
    cb.addEventListener("click", function () {
      var done = function () { rail.classList.add("copied"); setTimeout(function () { rail.classList.remove("copied"); }, 1600); };
      try { navigator.clipboard.writeText(location.href.split("#")[0]).then(done, done); } catch (e) { done(); }
    });
    rail.appendChild(cb); rail.appendChild(ok); document.body.classList.add("has-share");
    var shareInline = window.matchMedia("(max-width: 1200px)");
    var placeShare = function () { (shareInline.matches ? art : document.body).appendChild(rail); };
    placeShare();
    if (shareInline.addEventListener) shareInline.addEventListener("change", placeShare);
    var foot = document.querySelector("footer");
    if (foot && "IntersectionObserver" in window) new IntersectionObserver(function (es) { rail.classList.toggle("away", es[0].isIntersecting); }).observe(foot);
  }

  /* ---- hero video: loops quietly; still for reduced motion ---- */
  var hv = document.querySelector(".hero video");
  if (hv) {
    if (still) { hv.removeAttribute("autoplay"); hv.pause(); }
  }

  /* ---- featured tabs ---- */
  var tabs = document.querySelectorAll('.feature [role="tab"]');
  tabs.forEach(function (t, i) {
    t.addEventListener("click", function () {
      tabs.forEach(function (u, j) { var on = u === t; u.setAttribute("aria-selected", on); var pn = document.getElementById(u.getAttribute("aria-controls")); pn.hidden = !on; pn.classList.toggle("in", on); });
    });
    t.addEventListener("keydown", function (e) { var k = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0; if (k) { var n = tabs[(i + k + tabs.length) % tabs.length]; n.focus(); n.click(); } });
  });

  /* ---- diagrams: loop while on screen (draw, live effects, reset); click to pause or resume ---- */
  var NSV = "http://www.w3.org/2000/svg";
  var figs = document.querySelectorAll(".fx");
  function lastT(f) { var m = 0; f.querySelectorAll("[style*='--t']").forEach(function (e) { var v = parseFloat(e.style.getPropertyValue("--t")) || 0; if (v > m) m = v; }); return m; }
  function npts(p) { return ((p.getAttribute("d") || "").match(/L/g) || []).length; }
  function build(f) {
    if (f._live) return f._live;
    var layer = document.createElementNS(NSV, "g"); layer.setAttribute("class", "live"); f.appendChild(layer);
    var curves = [], arrows = [];
    f.querySelectorAll("path.d").forEach(function (p) { if (p.closest(".live")) return; var n = npts(p); if (n >= 25) curves.push(p); else if (n >= 1 && n <= 4 && !p.getAttribute("stroke-dasharray")) arrows.push(p); });
    curves.sort(function (a, b) { return b.getTotalLength() - a.getTotalLength(); });
    var tr = curves.slice(0, 3).map(function (p, i) {
      var g = document.createElementNS(NSV, "g"), c = p.getAttribute("stroke");
      var halo = document.createElementNS(NSV, "circle"); halo.setAttribute("r", 9); halo.setAttribute("fill", c); halo.setAttribute("fill-opacity", ".2");
      var dot = document.createElementNS(NSV, "circle"); dot.setAttribute("r", 3.6); dot.setAttribute("fill", "#fff");
      g.appendChild(halo); g.appendChild(dot); layer.appendChild(g);
      /* sample the path once, so each frame is a cheap interpolation */
      var L = p.getTotalLength(), N = Math.max(60, Math.min(400, Math.round(L / 3))), xs = new Float32Array(N + 1), ys = new Float32Array(N + 1);
      for (var k = 0; k <= N; k++) { var q = p.getPointAtLength(L * k / N); xs[k] = q.x; ys[k] = q.y; }
      return { g: g, xs: xs, ys: ys, N: N, off: i * 0.37, sp: (6500 + i * 1100) * Math.max(0.8, Math.min(1.6, L / 600)), shown: false };
    });
    arrows.slice(0, 14).forEach(function (p, i) {
      var q = p.cloneNode(); q.setAttribute("class", "flow"); q.setAttribute("stroke", "#fff"); q.setAttribute("stroke-opacity", ".85");
      q.setAttribute("stroke-width", Math.max(2, +p.getAttribute("stroke-width") + 0.6)); q.style.animationDelay = (-i * 0.37) + "s"; layer.appendChild(q);
    });
    f._live = { tr: tr, t0: 0 }; return f._live;
  }
  function ease(u) { return u < .5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2; }
  var running = new Set(), raf = 0;
  function tick(now) {
    running.forEach(function (f) {
      var L = f._live; if (!L.t0) L.t0 = now;
      L.tr.forEach(function (t) {
        var u = ((now - L.t0) / t.sp + t.off) % 1, x = ease(u) * t.N, k = Math.floor(x), r = x - k, k2 = Math.min(k + 1, t.N);
        t.g.setAttribute("transform", "translate(" + (t.xs[k] + (t.xs[k2] - t.xs[k]) * r).toFixed(2) + "," + (t.ys[k] + (t.ys[k2] - t.ys[k]) * r).toFixed(2) + ")");
        var edge = Math.min(1, u / .13, (1-u) / .13); t.g.style.opacity = (edge*edge*(3-2*edge)).toFixed(3);
      });
    });
    raf = running.size && !document.hidden ? requestAnimationFrame(tick) : 0;
  }
  function kick() { if (!raf && running.size && !document.hidden) raf = requestAnimationFrame(tick); }
  document.addEventListener("visibilitychange", kick);
  function goLive(f) { if (still) return; build(f); f.classList.add("live"); running.add(f); kick(); }
  function stopLive(f) { running.delete(f); f.classList.remove("live"); }
  /* loop: draw, hold (with live effects), reset, draw again. Click a diagram to pause or resume it. */
  function clearT(f) { clearTimeout(f._tm); clearTimeout(f._tm2); clearTimeout(f._tm3); }
  function cycle(f) {
    clearT(f);
    if(f._paused || f._vis === false) return;
    f.classList.remove("motion-fade");
    f.classList.add("on");
    // Keep the entire educational diagram readable; no destructive reset loops.
    // Avoid the expensive SVG path sampling and continuous decorative motion on articles.
    if(!art) f._tm = setTimeout(function(){if(!f._paused && f._vis !== false) goLive(f);},900);
  }
  function setPaused(f, p) {
    f._paused = p;
    var host = f.closest(".stage") || f.parentNode;
    host.classList.toggle("paused", p);
    host.setAttribute("aria-pressed", p ? "true" : "false");
    if (p) { clearT(f); running.delete(f); f.classList.remove("motion-fade"); f.classList.add("frozen"); }
    else { f.classList.remove("frozen"); cycle(f); }
  }
  figs.forEach(function (f) {
    if (still) return;
    var host = f.closest(".stage") || f.parentNode;
    host.classList.add("loopable");
    host.setAttribute("role", "button"); host.setAttribute("tabindex", "0");
    host.setAttribute("aria-label", "Animated diagram. Press to pause or play."); host.setAttribute("aria-pressed", "false");
    var toggle = function (e) { if (e.target.closest("a, button, input, select, textarea")) return; setPaused(f, !f._paused); };
    host.addEventListener("click", toggle);
    host.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); setPaused(f, !f._paused); } });
  });
  if (!("IntersectionObserver" in window) || still) { figs.forEach(function (f) { f.classList.add("on"); }); }
  else {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        var f = e.target, was = f._vis; f._vis = e.isIntersecting;
        if (e.isIntersecting) { if (was !== true && !f._paused) cycle(f); }
        else { clearT(f); f.classList.remove("motion-fade"); stopLive(f); }
      });
    }, { threshold: 0.25 });
    figs.forEach(function (f) { f.classList.add("on"); io.observe(f); });
  }

  /* ---- helpers for widgets ---- */
  var NS = "http://www.w3.org/2000/svg", C = { blue: "#7AAED6", teal: "#78C2AE", yellow: "#E5C86E", ink: "#E9EDF2", dim: "#8D98A5", rule: "#3A4757", red: "#E07F73" };
  function el(n, a, txt) { var e = document.createElementNS(NS, n); for (var k in a) e.setAttribute(k, a[k]); if (txt != null) e.textContent = txt; return e; }
  function svg(w, h) { return el("svg", { viewBox: "0 0 " + w + " " + h, class: "wsvg", role: "img" }); }
  function T(s, x, y, o) { o = o || {}; return el("text", { x: x, y: y, fill: o.fill || C.dim, "font-size": o.size || 13, "text-anchor": o.anchor || "start", "font-style": o.italic ? "italic" : "normal", "font-family": "Public Sans, Segoe UI, Arial, sans-serif" }, s); }
  function axes(g, x0, y0, x1, y1, xl, yl) {
    g.appendChild(el("path", { d: "M" + x0 + "," + y1 + " L" + x0 + "," + y0 + " L" + x1 + "," + y0, fill: "none", stroke: C.rule }));
    if (xl) g.appendChild(T(xl, x1, y0 + 22, { anchor: "end", italic: true }));
    if (yl) g.appendChild(T(yl, x0 + 6, y1 - 6, { italic: true }));
  }
  function fmt(v, d) { return v.toLocaleString("en-US", { minimumFractionDigits: d || 0, maximumFractionDigits: d || 0 }); }
  function seg(box, names, onpick) {
    var s = document.createElement("div"); s.className = "seg"; s.setAttribute("role", "group");
    names.forEach(function (n, i) {
      var b = document.createElement("button"); b.type = "button"; b.textContent = n; b.setAttribute("aria-pressed", i === 0 ? "true" : "false");
      b.addEventListener("click", function () { s.querySelectorAll("button").forEach(function (x) { x.setAttribute("aria-pressed", "false"); }); b.setAttribute("aria-pressed", "true"); onpick(i); });
      s.appendChild(b);
    });
    box.appendChild(s); return s;
  }
  function slider(box, label, min, max, step, val, oninput) {
    var l = document.createElement("label"); l.textContent = label;
    var r = document.createElement("input"); r.type = "range"; r.min = min; r.max = max; r.step = step; r.value = val;
    r.addEventListener("input", function () { oninput(+r.value); }); l.appendChild(r); box.appendChild(l); return r;
  }
  function frame(w) { var c = document.createElement("div"); c.className = "controls"; var out = document.createElement("p"); out.className = "out"; out.setAttribute("aria-live", "polite"); w.appendChild(c); return { c: c, out: out }; }

  var W = {
    /* price elasticity along a straight demand line Q = 100 - P */
    elasticity: function (w) {
      var f = frame(w), s = svg(640, 300); w.appendChild(s); w.appendChild(f.out);
      var x0 = 50, y0 = 270, x1 = 620, y1 = 20, X = function (q) { return x0 + q / 100 * (x1 - x0); }, Y = function (p) { return y0 - p / 100 * (y0 - y1); };
      function draw(P) {
        s.innerHTML = ""; var g = el("g", {}); s.appendChild(g); axes(g, x0, y0, x1, y1, "quantity", "price");
        var Q = 100 - P, E = P / Q;
        g.appendChild(el("rect", { x: x0, y: Y(P), width: X(Q) - x0, height: y0 - Y(P), fill: C.teal, "fill-opacity": 0.28 }));
        g.appendChild(el("line", { x1: X(0), y1: Y(100), x2: X(100), y2: Y(0), stroke: C.blue, "stroke-width": 2.4 }));
        g.appendChild(el("circle", { cx: X(50), cy: Y(50), r: 3, fill: C.dim }));
        g.appendChild(T("unit elastic", X(50) + 8, Y(50) - 6, { italic: true }));
        g.appendChild(el("circle", { cx: X(Q), cy: Y(P), r: 6, fill: C.ink }));
        g.appendChild(T("revenue = " + fmt(P * Q), x0 + 10, y0 - 10, { fill: C.ink }));
        g.appendChild(T("elastic", X(12), Y(80), { italic: true })); g.appendChild(T("inelastic", X(80), Y(14), { italic: true }));
        var verdict = E > 1.02 ? "elastic, so a small price cut would raise revenue" : E < 0.98 ? "inelastic, so a small price rise would raise revenue" : "unit elastic, so revenue is at its maximum";
        f.out.innerHTML = "Price " + P + ", quantity " + Q + ": elasticity |E| = P/Q = <b>" + fmt(E, 2) + "</b>, " + verdict + ".";
      }
      slider(f.c, "Price", 5, 95, 1, 70, draw); draw(70);
    },
    /* three depreciation methods for the same asset */
    depreciation: function (w) {
      var f = frame(w), s = svg(640, 300); w.appendChild(s); w.appendChild(f.out);
      var cost = 10000, salv = 1000, n = 5, units = [3000, 2500, 2000, 1500, 1000];
      function sched(m) {
        var e = [], bv = cost;
        for (var t = 0; t < n; t++) {
          var d = m === 0 ? (cost - salv) / n : m === 1 ? Math.min(bv * 2 / n, bv - salv) : (cost - salv) * units[t] / 10000;
          if (m === 1 && t === n - 1) d = bv - salv;
          e.push(d); bv -= d;
        }
        return e;
      }
      function draw(m) {
        s.innerHTML = ""; var g = el("g", {}); s.appendChild(g);
        var x0 = 50, y0 = 260, x1 = 620, y1 = 20; axes(g, x0, y0, x1, y1, "year", "amount");
        var e = sched(m), bv = cost, step = (x1 - x0) / n, Y = function (v) { return y0 - v / cost * (y0 - y1); }, pts = [[x0, Y(cost)]];
        e.forEach(function (d, t) {
          var x = x0 + (t + 0.5) * step;
          g.appendChild(el("rect", { x: x - step * 0.22, y: Y(d), width: step * 0.44, height: y0 - Y(d), fill: C.blue, "fill-opacity": 0.75 }));
          g.appendChild(T(fmt(d), x, Y(d) - 6, { anchor: "middle", fill: C.ink, size: 12 }));
          g.appendChild(T(String(t + 1), x, y0 + 18, { anchor: "middle" }));
          bv -= d; pts.push([x0 + (t + 1) * step, Y(bv)]);
        });
        g.appendChild(el("polyline", { points: pts.map(function (p) { return p.join(","); }).join(" "), fill: "none", stroke: C.yellow, "stroke-width": 2 }));
        g.appendChild(T("book value", pts[1][0] + 6, pts[1][1] - 8, { fill: C.yellow, italic: true }));
        g.appendChild(el("line", { x1: x0, x2: x1, y1: Y(salv), y2: Y(salv), stroke: C.dim, "stroke-dasharray": "4 4" }));
        g.appendChild(T("salvage 1,000", x1, Y(salv) - 6, { anchor: "end", italic: true }));
        var names = ["Straight-line spreads the cost evenly", "Double-declining charges 40% of the remaining book value, so early years carry more", "Units-of-production follows how hard the machine is used"];
        f.out.innerHTML = names[m] + ". Year-1 expense: <b>" + fmt(e[0]) + "</b>. Total over five years is always 9,000: only the timing changes.";
      }
      seg(f.c, ["Straight-line", "Double-declining", "Units of production"], draw); draw(0);
    },
    /* FIFO, LIFO, weighted average with rising purchase prices */
    inventory: function (w) {
      var f = frame(w), s = svg(640, 200); w.appendChild(s); w.appendChild(f.out);
      var lots = [[100, 10], [100, 12], [100, 14]], sold = 200, rev = 200 * 20;
      function calc(m) {
        if (m === 2) { var avg = 12; return { cogs: sold * avg, ei: 100 * avg, used: null }; }
        var order = m === 0 ? [0, 1, 2] : [2, 1, 0], left = sold, cogs = 0, used = [0, 0, 0];
        order.forEach(function (i) { var u = Math.min(left, lots[i][0]); used[i] = u; cogs += u * lots[i][1]; left -= u; });
        return { cogs: cogs, ei: 3600 - cogs, used: used };
      }
      function draw(m) {
        s.innerHTML = ""; var g = el("g", {}); s.appendChild(g);
        var r = calc(m);
        lots.forEach(function (l, i) {
          var x = 40 + i * 120, sold = r.used ? r.used[i] === 100 : null;
          g.appendChild(el("rect", { x: x, y: 40, width: 100, height: 120, fill: m === 2 ? C.blue : (sold ? C.blue : C.teal), "fill-opacity": m === 2 ? 0.45 : 0.75 }));
          g.appendChild(T("100 units", x + 50, 95, { anchor: "middle", fill: "#000", size: 14 }));
          g.appendChild(T("at " + l[1], x + 50, 115, { anchor: "middle", fill: "#000", size: 14 }));
          g.appendChild(T(["bought first", "bought second", "bought last"][i], x + 50, 180, { anchor: "middle", italic: true }));
        });
        g.appendChild(T("Blue = sold (cost of sales)", 40, 26, { fill: C.blue })); g.appendChild(T("Teal = still on the shelf", 230, 26, { fill: C.teal }));
        var bx = 440, sc = 120 / 3600;
        [["Cost of sales", r.cogs, C.blue], ["Ending inventory", r.ei, C.teal], ["Gross profit", rev - r.cogs, C.yellow]].forEach(function (b, i) {
          var y = 60 + i * 60;
          g.appendChild(T(b[0], bx, y - 8, { fill: C.ink, size: 13 }));
          g.appendChild(el("rect", { x: bx, y: y, width: b[1] * sc * 1.2, height: 18, fill: b[2], "fill-opacity": 0.8 }));
          g.appendChild(T(fmt(b[1]), bx + b[1] * sc * 1.2 + 8, y + 14, { fill: C.ink }));
        });
        var msg = ["FIFO sends the oldest, cheapest units to cost of sales: lower expense, higher profit, and an inventory figure close to today's prices",
                   "LIFO sends the newest, dearest units to cost of sales: higher expense, lower profit and tax, and stale old costs left on the balance sheet (US GAAP only, not allowed under IFRS)",
                   "Weighted average uses one blended cost of 12 for every unit, so it sits between the two"];
        f.out.innerHTML = msg[m] + ". Revenue is 4,000 in every case.";
      }
      seg(f.c, ["FIFO", "LIFO", "Weighted average"], draw); draw(0);
    },
    /* effective-interest amortisation of a bond issued at a discount or premium */
    bond: function (w) {
      var f = frame(w), s = svg(640, 300); w.appendChild(s); w.appendChild(f.out);
      var face = 1000, c = 50, n = 5;
      function draw(r) {
        r = r / 100; s.innerHTML = ""; var g = el("g", {}); s.appendChild(g);
        var price = 0; for (var t = 1; t <= n; t++) price += c / Math.pow(1 + r, t); price += face / Math.pow(1 + r, n);
        var x0 = 50, y0 = 260, x1 = 620, y1 = 30, lo = 850, hi = 1100, X = function (t) { return x0 + t / n * (x1 - x0); }, Y = function (v) { return y0 - (v - lo) / (hi - lo) * (y0 - y1); };
        axes(g, x0, y0, x1, y1, "year", "carrying amount");
        g.appendChild(el("line", { x1: x0, x2: x1, y1: Y(face), y2: Y(face), stroke: C.dim, "stroke-dasharray": "4 4" }));
        g.appendChild(T("face value 1,000", x1, Y(face) - 6, { anchor: "end", italic: true }));
        var cv = price, pts = [[X(0), Y(cv)]], ie1 = cv * r;
        for (t = 1; t <= n; t++) { cv = cv + cv * r - c; pts.push([X(t), Y(cv)]); }
        g.appendChild(el("polyline", { points: pts.map(function (p) { return p.join(","); }).join(" "), fill: "none", stroke: C.blue, "stroke-width": 2.6 }));
        pts.forEach(function (p, i) { g.appendChild(el("circle", { cx: p[0], cy: p[1], r: i === 0 ? 6 : 3.5, fill: i === 0 ? C.ink : C.blue })); g.appendChild(T(String(i), p[0], y0 + 18, { anchor: "middle" })); });
        var kind = Math.abs(price - face) < 0.5 ? "at par" : price < face ? "at a discount" : "at a premium";
        f.out.innerHTML = "Market rate " + fmt(r * 100, 1) + "% vs 5% coupon: issued " + kind + " for <b>" + fmt(price, 1) + "</b>. Year-1 interest expense = " + fmt(r * 100, 1) + "% × " + fmt(price, 1) + " = " + fmt(ie1, 1) + ", cash coupon 50, so the carrying amount moves by " + fmt(ie1 - c, 1) + " towards 1,000.";
      }
      slider(f.c, "Market rate at issue", 2, 9, 0.5, 7, draw); draw(7);
    },
    /* the money multiplier as rounds of re-lending */
    multiplier: function (w) {
      var f = frame(w), s = svg(640, 260); w.appendChild(s); w.appendChild(f.out);
      function draw(rr) {
        rr = rr / 100; s.innerHTML = ""; var g = el("g", {}); s.appendChild(g);
        var x0 = 40, y0 = 230, x1 = 620, y1 = 20, rounds = 15, step = (x1 - x0) / rounds; axes(g, x0, y0, x1, y1, "round of lending", "new deposits");
        var d = 1000, tot = 0;
        for (var i = 0; i < rounds; i++) { var h = d / 1000 * (y0 - y1); g.appendChild(el("rect", { x: x0 + i * step + step * 0.15, y: y0 - h, width: step * 0.7, height: h, fill: i === 0 ? C.yellow : C.blue, "fill-opacity": 0.8 })); tot += d; d *= (1 - rr); }
        f.out.innerHTML = "Reserve requirement " + fmt(rr * 100) + "%: each bank keeps " + fmt(rr * 100) + "% and lends the rest, which is deposited again. Money multiplier 1/" + fmt(rr, 2) + " = <b>" + fmt(1 / rr, 1) + "</b>, so 1,000 of new reserves can support up to " + fmt(1000 / rr) + " of deposits.";
      }
      slider(f.c, "Reserve requirement (%)", 5, 50, 1, 10, draw); draw(10);
    }
  };
  document.querySelectorAll("[data-widget]").forEach(function (w) { var k = w.getAttribute("data-widget"); if (W[k]) W[k](w); });
})();

/* ---- header menu: burger on small screens, tap-to-open sections, Escape closes ---- */
(function () {
  var burger = document.querySelector(".burger"), nav = document.getElementById("mainnav");
  if (!burger || !nav) return;
  burger.addEventListener("click", function () { var open = !nav.classList.contains("open"); nav.classList.toggle("open", open); burger.setAttribute("aria-expanded", open ? "true" : "false"); });
  nav.querySelectorAll(".mx").forEach(function (b) {
    b.addEventListener("click", function () {
      var m = b.parentNode.querySelector(".mega"), open = !m.classList.contains("open");
      m.classList.toggle("open", open); b.setAttribute("aria-expanded", open ? "true" : "false");
    });
  });
  /* desktop: click a section to open its panel (CME style); it stays open until Escape, a click elsewhere, or a second click */
  var wide = window.matchMedia("(min-width: 961px)");
  var items = nav.querySelectorAll(".mi.has");
  var closeAll = function (except) { items.forEach(function (mi) { if (mi !== except) { mi.classList.remove("on"); var l = mi.querySelector(".ml"); if (l) l.setAttribute("aria-expanded", "false"); } }); };
  items.forEach(function (mi) {
    var l = mi.querySelector(".ml"); if (!l) return;
    l.setAttribute("aria-haspopup", "true"); l.setAttribute("aria-expanded", "false");
    l.addEventListener("click", function (e) {
      if (!wide.matches) return;
      e.preventDefault();
      var open = !mi.classList.contains("on");
      closeAll(mi); mi.classList.toggle("on", open); l.setAttribute("aria-expanded", open ? "true" : "false");
      var t = document.querySelector(".top"); if (t) t.classList.remove("hide");
    });
  });
  document.addEventListener("click", function (e) { if (!e.target.closest || !e.target.closest(".top nav .mi.has")) closeAll(); });
  wide.addEventListener && wide.addEventListener("change", function () { closeAll(); });
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape") return;
    var was = nav.querySelector(".mi.on > .ml"); closeAll(); if (was) was.focus();
    if (document.activeElement && nav.contains(document.activeElement)) document.activeElement.blur();
    nav.classList.remove("open"); burger.setAttribute("aria-expanded", "false");
  });
})();

/* ---- "Are you ready for Level I?" self-check ---- */
(function () {
  var box = document.querySelector('[data-widget="readiness"]');
  if (!box) return;
  var C = { b: "#1565C0", s: "#3DBEF0", y: "#F2C200", g: "#0FA968", r: "#D64545", t: "#5B6B7A", l: "#DCE3EA" };
  function svg(w, h, body) { return '<svg viewBox="0 0 ' + w + " " + h + '" class="rd-vis" aria-hidden="true">' + body + "</svg>"; }
  var V = {
    normal: (function () {
      var p = "", sh = "";
      for (var i = 0; i <= 100; i++) { var x = -3 + i * 0.06, y = Math.exp(-x * x / 2); p += (i ? "L" : "M") + (10 + i * 2.2).toFixed(1) + "," + (100 - y * 80).toFixed(1); }
      for (var j = 33; j <= 67; j++) { var xx = -3 + j * 0.06, yy = Math.exp(-xx * xx / 2); sh += (j === 33 ? "M" + (10 + j * 2.2) + ",100 L" : "L") + (10 + j * 2.2).toFixed(1) + "," + (100 - yy * 80).toFixed(1); }
      sh += " L" + (10 + 67 * 2.2) + ",100 Z";
      return svg(240, 120, '<path d="' + sh + '" fill="' + C.s + '" opacity=".35"/><path d="' + p + '" fill="none" stroke="' + C.b + '" stroke-width="2.5"/><line x1="10" x2="230" y1="100" y2="100" stroke="' + C.t + '"/>' +
        '<text x="82" y="114" font-size="10" fill="' + C.t + '">−1σ</text><text x="116" y="114" font-size="10" fill="' + C.t + '">μ</text><text x="150" y="114" font-size="10" fill="' + C.t + '">+1σ</text><text x="120" y="70" font-size="13" text-anchor="middle" fill="' + C.b + '" font-weight="700">?</text>');
    })(),
    grow: svg(240, 120, [0, 1, 2, 3, 4, 5].map(function (k) { var h = 50 * Math.pow(1.05, k) * 1.25; return '<rect x="' + (20 + k * 36) + '" y="' + (106 - h) + '" width="24" height="' + h + '" fill="' + (k === 5 ? C.y : C.s) + '"/><text x="' + (32 + k * 36) + '" y="118" font-size="10" text-anchor="middle" fill="' + C.t + '">' + k + "</text>"; }).join("")),
    pv: svg(240, 120, '<line x1="30" x2="210" y1="70" y2="70" stroke="' + C.t + '" stroke-width="2"/><circle cx="30" cy="70" r="5" fill="' + C.b + '"/><circle cx="210" cy="70" r="5" fill="' + C.b + '"/><text x="30" y="98" text-anchor="middle" font-size="11" fill="' + C.t + '">today</text><text x="210" y="98" text-anchor="middle" font-size="11" fill="' + C.t + '">1 year</text><text x="210" y="56" text-anchor="middle" font-size="13" fill="#102742" font-weight="700">1,100</text><text x="30" y="56" text-anchor="middle" font-size="13" fill="' + C.b + '" font-weight="700">?</text><path d="M195,40 Q120,10 45,40" fill="none" stroke="' + C.b + '" stroke-width="1.5" marker-end="url(#ah)"/><defs><marker id="ah" markerWidth="8" markerHeight="8" refX="4" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 Z" fill="' + C.b + '"/></marker></defs><text x="120" y="22" text-anchor="middle" font-size="10" fill="' + C.t + '">discount at 10%</text>'),
    spread: svg(240, 120, (function () {
      var a = [112, 116, 120, 121, 124, 128, 118], b = [60, 85, 102, 130, 150, 172, 190], o = '<text x="8" y="40" font-size="12" fill="#102742" font-weight="700">A</text><text x="8" y="90" font-size="12" fill="#102742" font-weight="700">B</text><line x1="24" x2="232" y1="36" y2="36" stroke="' + C.l + '"/><line x1="24" x2="232" y1="86" y2="86" stroke="' + C.l + '"/>';
      a.forEach(function (x) { o += '<circle cx="' + x + '" cy="36" r="5" fill="' + C.s + '"/>'; }); b.forEach(function (x) { o += '<circle cx="' + x + '" cy="86" r="5" fill="' + C.b + '"/>'; }); return o; })()),
    bs: svg(240, 120, '<rect x="30" y="20" width="80" height="80" fill="' + C.s + '" opacity=".4"/><text x="70" y="64" text-anchor="middle" font-size="12" fill="#102742">Assets</text><rect x="130" y="20" width="80" height="44" fill="' + C.y + '" opacity=".5"/><text x="170" y="46" text-anchor="middle" font-size="12" fill="#102742">Liabilities</text><rect x="130" y="64" width="80" height="36" fill="' + C.g + '" opacity=".35"/><text x="170" y="86" text-anchor="middle" font-size="12" fill="#102742">Equity</text><text x="120" y="114" text-anchor="middle" font-size="11" fill="' + C.t + '">always equal</text>'),
    credit: svg(240, 120, '<rect x="20" y="40" width="60" height="40" rx="4" fill="none" stroke="' + C.b + '" stroke-width="2"/><text x="50" y="65" text-anchor="middle" font-size="11" fill="#102742">goods</text><line x1="84" x2="150" y1="60" y2="60" stroke="' + C.t + '" stroke-width="2" marker-end="url(#ah2)"/><defs><marker id="ah2" markerWidth="8" markerHeight="8" refX="4" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 Z" fill="' + C.t + '"/></marker></defs><text x="117" y="50" text-anchor="middle" font-size="10" fill="' + C.t + '">sold for 100</text><text x="195" y="56" text-anchor="middle" font-size="11" fill="#102742">customer</text><text x="195" y="72" text-anchor="middle" font-size="10" fill="' + C.t + '">pays in 60 days</text>'),
    sd: svg(240, 120, '<line x1="30" x2="30" y1="10" y2="104" stroke="' + C.t + '"/><line x1="30" x2="225" y1="104" y2="104" stroke="' + C.t + '"/><path d="M40,20 L200,96" stroke="' + C.b + '" stroke-width="2.5"/><path d="M40,96 L200,20" stroke="' + C.y + '" stroke-width="2.5"/><path d="M80,20 L225,88" stroke="' + C.b + '" stroke-width="2.5" stroke-dasharray="5 4"/><text x="206" y="22" font-size="11" fill="#8a6d00">S</text><text x="190" y="110" font-size="11" fill="' + C.b + '">D</text><text x="226" y="84" font-size="11" fill="' + C.b + '">D′</text><text x="18" y="16" font-size="10" fill="' + C.t + '">P</text><text x="218" y="118" font-size="10" fill="' + C.t + '">Q</text>'),
    infl: svg(240, 120, '<rect x="50" y="34" width="50" height="70" fill="' + C.b + '"/><text x="75" y="28" text-anchor="middle" font-size="12" fill="#102742" font-weight="700">6%</text><text x="75" y="118" text-anchor="middle" font-size="10" fill="' + C.t + '">interest</text><rect x="140" y="57" width="50" height="47" fill="' + C.r + '" opacity=".75"/><text x="165" y="51" text-anchor="middle" font-size="12" fill="#102742" font-weight="700">4%</text><text x="165" y="118" text-anchor="middle" font-size="10" fill="' + C.t + '">inflation</text>'),
    bond: svg(240, 120, '<line x1="40" x2="200" y1="62" y2="42" stroke="#102742" stroke-width="4"/><path d="M110,104 L120,56 L130,104 Z" fill="' + C.t + '"/><text x="44" y="52" font-size="12" fill="' + C.b + '" font-weight="700">price ?</text><text x="160" y="30" font-size="12" fill="' + C.r + '" font-weight="700">rates ↑</text>'),
    divers: svg(240, 120, (function () {
      var a = "", b = "", c = "";
      for (var i = 0; i <= 40; i++) { var x = 14 + i * 5.4, u = Math.sin(i * 0.7) * 26, v = Math.sin(i * 0.7 + 2.4) * 26; a += (i ? "L" : "M") + x + "," + (60 + u); b += (i ? "L" : "M") + x + "," + (60 + v); c += (i ? "L" : "M") + x + "," + (60 + (u + v) / 2); }
      return '<path d="' + a + '" fill="none" stroke="' + C.s + '" stroke-width="1.6" opacity=".8"/><path d="' + b + '" fill="none" stroke="' + C.y + '" stroke-width="1.6" opacity=".9"/><path d="' + c + '" fill="none" stroke="#102742" stroke-width="2.6"/><text x="226" y="114" text-anchor="end" font-size="10" fill="' + C.t + '">dark line = 50/50 mix</text>'; })())
  };
  var S1 = [
    ["time", "How many hours a week can you study, every week, for five to six months?", ["Under 6", "6 to 11", "12 or more"]],
    ["time", "How settled are the next six months (exams, a move, a new job, a newborn)?", ["Very busy", "Some disruption", "Fairly stable"]],
    ["eng", "How comfortable are you reading dense English under time pressure?", ["It's a struggle", "OK", "Comfortable"]],
    ["why", "Do you know which job you want the CFA to help you get?", ["Not really", "A rough idea", "Yes, clearly"]],
    ["admin", "Do you meet the entry rule (final year of a degree, a degree, or 4,000 hours of work and/or study) and have a valid passport?", ["No / not sure", "Will soon", "Yes"]]
  ];
  var K = [
    ["quant", "normal", "In a normal distribution, roughly what share of outcomes lies within one standard deviation of the mean?", ["50%", "68%", "95%", "99.7%"], 1, "About 68% lies within ±1σ, 95% within ±2σ and 99.7% within ±3σ. You will use these numbers for confidence intervals and risk at every level."],
    ["quant", "grow", "You invest 1,000 at 5% a year, compounded annually. About how much do you have after 5 years?", ["1,250", "1,276", "1,300", "1,050"], 1, "1,000 × 1.05⁵ = 1,276. Simple interest would give 1,250; compounding earns interest on interest."],
    ["quant", "pv", "What is 1,100 received in one year worth today, if the interest rate is 10%?", ["990", "1,000", "1,010", "1,100"], 1, "Present value = 1,100 ÷ 1.10 = 1,000. Discounting is compounding run backwards, and it underlies every valuation in the CFA Program."],
    ["quant", "spread", "Both sets of points have the same average. Which has the higher standard deviation?", ["A", "B", "They are equal", "You cannot tell"], 1, "Standard deviation measures how far points typically sit from their mean. B's points are far more spread out, so its standard deviation is higher."],
    ["acct", "bs", "A company borrows 500 in cash from a bank. What happens on its balance sheet?", ["Assets +500, equity +500", "Assets +500, liabilities +500", "Only cash changes", "Profit rises by 500"], 1, "Cash (an asset) rises by 500 and so does the loan (a liability). Borrowing is not income, and assets = liabilities + equity still holds."],
    ["acct", "credit", "A firm sells goods for 100 on 60-day credit this month. This month, what happens to revenue and cash?", ["Revenue 100, cash 100", "Revenue 0, cash 0", "Revenue 100, cash 0", "Revenue 0, cash 100"], 2, "Under accrual accounting revenue is recorded when the goods are delivered, not when cash arrives. That is why profit and cash flow differ."],
    ["econ", "sd", "Demand for a product rises (the demand curve shifts right) while supply is unchanged. What happens to price?", ["It rises", "It falls", "It stays the same", "Supply falls"], 0, "At the old price buyers now want more than sellers offer, so the price is bid up until the market clears at a higher price and quantity."],
    ["econ", "infl", "A deposit pays 6% a year and inflation is 4%. Roughly what is your real return?", ["10%", "6%", "4%", "2%"], 3, "Real return ≈ nominal return − inflation = 6% − 4% = 2% (more precisely 1.06 ÷ 1.04 − 1 = 1.9%)."],
    ["markets", "bond", "Market interest rates rise. What happens to the price of a bond you already own that pays a fixed coupon?", ["It rises", "It falls", "It does not change", "It depends on the issuer only"], 1, "New bonds now pay more, so yours is worth less: its fixed payments are discounted at a higher rate. Price and yield move in opposite directions."],
    ["markets", "divers", "Two assets each have 20% volatility and do not move perfectly together. A 50/50 portfolio of them has volatility of:", ["More than 20%", "Exactly 20%", "Less than 20%", "40%"], 2, "Unless the correlation is exactly +1, some ups offset some downs, so the mix is less volatile than either asset. That is diversification."]
  ];
  var AREA = { quant: "Quantitative methods", acct: "Financial statements", econ: "Economics", markets: "Markets and investing" };
  var FIX = {
    quant: 'Revisit compounding, discounting and basic statistics; our <a href="blog-ba-ii-plus-calculator-guide.html">BA II Plus guide</a> walks through the time-value maths, and the <a href="blog-cfa-level-1-formula-sheet.html">formula sheet</a> lists what to know.',
    acct: 'Take the financial statements part of the <a href="prerequisites.html">prerequisites course</a>, starting with <a href="prereq-three-statements.html">the three statements</a> and <a href="prereq-accrual-accounting.html">accrual accounting</a>.',
    econ: 'Take the economics part of the <a href="prerequisites.html">prerequisites course</a>, starting with <a href="prereq-inflation-price-indexes.html">inflation</a> and <a href="prereq-market-structures.html">market structures</a>.',
    markets: 'Read <a href="blog-first-principles-method.html">the first-principles method</a>: bond pricing and diversification both follow from discounting and from how returns combine.'
  };
  var ADV = {
    time: 'Time is the biggest risk. Most people who pass report <b>300+ hours</b>; at under 6 hours a week that takes about a year. Book a later window or free up hours first.',
    eng: 'The exam is in English only. Practise timed reading with question banks early, not just at the end.',
    why: 'Be clear why you are doing it: the motivation has to last 300 hours. See <a href="blog-cfa-jobs-salaries.html">CFA jobs and salaries</a>.',
    admin: 'Check eligibility before anything else: see <a href="blog-cfa-requirements.html">CFA requirements</a>.'
  };
  var h = '<div class="rd"><p class="rd-intro">Part 1 is about your situation; part 2 is a quick knowledge check with answers explained as you go. Nothing is sent anywhere.</p>';
  h += '<h3 class="rd-h">Part 1: your situation</h3><ol class="rd-s">';
  S1.forEach(function (q, i) {
    h += '<li><p>' + q[1] + '</p><div class="rd-opts" role="radiogroup">' + q[2].map(function (o, j) {
      return '<label><input type="radio" name="rs' + i + '" value="' + j + '"><span>' + o + "</span></label>"; }).join("") + "</div></li>";
  });
  h += '</ol><h3 class="rd-h">Part 2: do you know the basics?</h3><ol class="rd-k">';
  K.forEach(function (q, i) {
    h += '<li class="rd-q" data-i="' + i + '"><div class="rd-pic">' + V[q[1]] + '<span class="rd-tag">' + AREA[q[0]] + '</span></div><div><p>' + q[2] + '</p><div class="rd-opts four" role="radiogroup">' +
      q[3].map(function (o, j) { return '<label><input type="radio" name="rk' + i + '" value="' + j + '"><span>' + o + "</span></label>"; }).join("") +
      '</div><p class="rd-exp" hidden></p></div></li>';
  });
  h += '</ol><div class="rd-out" aria-live="polite"><p>Answer all fifteen questions to see your result.</p></div></div>';
  box.innerHTML = h;
  var out = box.querySelector(".rd-out");
  box.addEventListener("change", function (e) {
    var t = e.target;
    if (t.name && t.name.indexOf("rk") === 0) {
      var i = +t.name.slice(2), q = K[i], li = box.querySelector('.rd-q[data-i="' + i + '"]'), ok = +t.value === q[4];
      li.classList.remove("ok", "no"); li.classList.add(ok ? "ok" : "no");
      li.querySelectorAll("label").forEach(function (l, j) { l.classList.toggle("right", j === q[4]); });
      var ex = li.querySelector(".rd-exp"); ex.hidden = false; ex.innerHTML = "<b>" + (ok ? "Correct." : "Not quite.") + "</b> " + q[5];
    }
    var sc = {}, n = 0, tot = 0, kc = 0, kn = 0, area = {};
    S1.forEach(function (q, i) { var c = box.querySelector('input[name="rs' + i + '"]:checked'); if (!c) return; n++; tot += +c.value; sc[q[0]] = Math.min(sc[q[0]] === undefined ? 2 : sc[q[0]], +c.value); });
    K.forEach(function (q, i) { var c = box.querySelector('input[name="rk' + i + '"]:checked'); var a = area[q[0]] = area[q[0]] || [0, 0]; a[1]++; if (!c) return; kn++; if (+c.value === q[4]) { kc++; a[0]++; } });
    var left = S1.length + K.length - n - kn;
    if (left) { out.innerHTML = "<p>" + left + " question" + (left > 1 ? "s" : "") + " to go.</p>"; return; }
    var sit = Math.round(tot / (2 * S1.length) * 100), kno = Math.round(kc / K.length * 100), verdict;
    if (sc.admin === 0) verdict = "First check that you can register: the entry rules come before everything else.";
    else if (sit >= 70 && kno >= 80) verdict = "You look ready. Pick a window five to six months away, register early and start this week.";
    else if (sit >= 50 && kno >= 50) verdict = "Nearly ready. Close the gaps below in the first month of your plan, then follow a normal five-to-six-month schedule.";
    else verdict = "Not yet. Spend one or two months on the foundations below, then start the full plan; you will save time overall.";
    var bars = Object.keys(AREA).map(function (k) { var a = area[k], p = Math.round(a[0] / a[1] * 100);
      return '<div class="rd-bar"><span>' + AREA[k] + '</span><i><b style="width:' + Math.max(p, 3) + '%;background:' + (p >= 75 ? C.g : p >= 50 ? C.y : C.r) + '"></b></i><em>' + a[0] + "/" + a[1] + "</em></div>"; }).join("");
    var tips = Object.keys(FIX).filter(function (k) { return area[k][0] < area[k][1]; }).map(function (k) { return "<li>" + FIX[k] + "</li>"; })
      .concat(Object.keys(ADV).filter(function (k) { return sc[k] !== undefined && sc[k] < 2; }).map(function (k) { return "<li>" + ADV[k] + "</li>"; })).join("");
    if (window.fpTrack && !box._tracked) { box._tracked = 1; window.fpTrack("selfcheck_completed", "selfcheck_knowledge", kc); }
    out.innerHTML = '<div class="rd-scores"><p><b>' + sit + '%</b><span>situation</span></p><p><b>' + kc + "/" + K.length + '</b><span>knowledge</span></p></div>' + bars +
      "<p class=\"rd-verdict\">" + verdict + "</p>" + (tips ? "<ul>" + tips + "</ul>" : "") + '<p><a class="btn" href="prerequisites.html">Start the prerequisites course</a></p>';
  });
})();

/* ---- consent + Microsoft Clarity (loads only after Accept) + named events ---- */
(function () {
  var meta = document.querySelector('meta[name="fp-clarity"]'), ID = meta && meta.content;
  var KEY = "fp-consent";
  function get() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function set(v) { try { localStorage.setItem(KEY, v); } catch (e) {} }
  var loaded = false;
  function load() {
    if (loaded || !ID) return; loaded = true;
    (function (c, l, a, r, i, t, y) { c[a] = c[a] || function () { (c[a].q = c[a].q || []).push(arguments); }; t = l.createElement(r); t.async = 1; t.src = "https://www.clarity.ms/tag/" + i; y = l.getElementsByTagName(r)[0]; y.parentNode.insertBefore(t, y); })(window, document, "clarity", "script", ID);
    window.clarity("consentv2", { ad_Storage: "denied", analytics_Storage: "granted" });
    window.clarity("set", "page_type", (location.pathname.split("/").pop() || "index").replace(/-.*$/, "").replace(".html", ""));
  }
  /* named events for redesign analysis; no-ops until Clarity is loaded */
  window.fpTrack = function (name, tag, val) {
    if (!loaded || !window.clarity) return;
    window.clarity("event", name);
    if (tag) window.clarity("set", tag, String(val));
  };
  function banner() {
    if (!ID || document.querySelector(".consent")) return;
    var b = document.createElement("div"); b.className = "consent";
    b.innerHTML = '<div class="consent-box" role="dialog" aria-modal="true" aria-labelledby="consent-h" aria-describedby="consent-p">' +
      '<h2 id="consent-h">We value your privacy</h2>' +
      '<p id="consent-p">We use cookies and similar technologies to understand how visitors use this website, so we can improve it. Click \u201cAccept all\u201d to allow analytics cookies, or \u201cReject all\u201d to use only what the site needs to work. You can change your choice at any time under \u201cCookie settings\u201d at the bottom of every page.</p>' +
      '<p class="consent-l"><a href="privacy.html">Privacy policy</a></p>' +
      '<div class="consent-b"><button type="button" class="btn line" data-c="no">Reject all</button><button type="button" class="btn" data-c="yes">Accept all</button></div></div>';
    document.body.appendChild(b);
    document.documentElement.classList.add("consent-open");
    var yes = b.querySelector('[data-c="yes"]'); try { yes.focus({ preventScroll: true }); } catch (x) { yes.focus(); }
    b.addEventListener("keydown", function (e) {
      if (e.key !== "Tab") return;
      var f = b.querySelectorAll("a,button"), first = f[0], last = f[f.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    });
    b.addEventListener("click", function (e) {
      var c = e.target.getAttribute("data-c"); if (!c) return;
      set(c === "yes" ? "granted" : "denied");
      if (c === "yes") load();
      else if (loaded && window.clarity) window.clarity("consentv2", { ad_Storage: "denied", analytics_Storage: "denied" });
      b.remove(); document.documentElement.classList.remove("consent-open");
    });
  }
  var choice = get();
  if (choice === "granted") load(); else if (!choice && !/privacy\.html$/.test(location.pathname)) banner();
  document.addEventListener("click", function (e) {
    var o = e.target.closest("[data-consent-open]"); if (o) { e.preventDefault(); try { localStorage.removeItem(KEY); } catch (x) {} banner(); return; }
    var t = e.target.closest("[data-track]"); if (t) window.fpTrack(t.getAttribute("data-track"));
    var st = e.target.closest(".loopable"); if (st) window.fpTrack("diagram_toggle");
  });
})();

/* ---- practice questions: answer, see why, score kept in this browser ---- */
(function () {
  var box = document.querySelector(".pq");
  if (!box) return;
  var KEY = "fp-practice2-" + box.getAttribute("data-key"), items = box.querySelectorAll("ol > li"), score = box.querySelector(".pq-score");
  var saved = {};
  try { saved = JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) {}
  function show(li, v) {
    var c = +li.getAttribute("data-c");
    li.setAttribute("data-a", v);
    li.className = v === c ? "ok" : "no";
    li.querySelectorAll(".lq-o button").forEach(function (b, j) {
      b.disabled = true;
      if (j === c) b.classList.add("right");
      else if (j === v) b.classList.add("wrong");
    });
    li.querySelector(".pq-e").hidden = false;
  }
  function tally() {
    var a = box.querySelectorAll("li[data-a]").length, r = box.querySelectorAll("li.ok").length;
    score.innerHTML = a ? "<b>" + r + " of " + a + "</b> correct" + (a < items.length ? ", " + (items.length - a) + " to go" : ", all answered") : "Choose an answer to see the explanation.";
  }
  items.forEach(function (li, i) {
    if (saved[i] !== undefined) show(li, saved[i]);
    li.querySelectorAll(".lq-o button").forEach(function (b) {
      b.addEventListener("click", function () {
        if (li.hasAttribute("data-a")) return;
        var v = +b.getAttribute("data-v");
        show(li, v); saved[i] = v;
        try { localStorage.setItem(KEY, JSON.stringify(saved)); } catch (e) {}
        tally();
        if (window.fpTrack && Object.keys(saved).length === items.length) window.fpTrack("practice_completed");
      });
    });
  });
  box.querySelector(".pq-reset").addEventListener("click", function () {
    saved = {}; try { localStorage.removeItem(KEY); } catch (e) {}
    items.forEach(function (li) {
      li.removeAttribute("data-a"); li.className = ""; li.querySelector(".pq-e").hidden = true;
      li.querySelectorAll(".lq-o button").forEach(function (b) { b.disabled = false; b.className = ""; });
    });
    tally();
  });
  tally();
})();

/* ---- formula sheets: one-idea cards + quiz mode (recall, mark, review the gaps) ---- */
(function () {
  var tools = document.querySelector(".fs-tools");
  if (!tools) return;
  var KEY = "fp-fs-" + tools.getAttribute("data-fs"), marks = {};
  try { marks = JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) {}
  function save() { try { localStorage.setItem(KEY, JSON.stringify(marks)); } catch (e) {} }
  function hash(s) { var h = 5381; for (var i = 0; i < s.length; i++) h = ((h << 5) + h + s.charCodeAt(i)) | 0; return (h >>> 0).toString(36); }
  var tables = [].filter.call(document.querySelectorAll("article.post .body table"), function (t) {
    var th = t.querySelector("thead th"); return th && /^formula/i.test(th.textContent.trim());
  });
  var rows = [];
  tables.forEach(function (t) {
    var wrap = t.closest(".tablewrap") || t, count = document.createElement("p");
    count.className = "fs-count"; wrap.parentNode.insertBefore(count, wrap); t._count = count; t._rows = [];
    t.querySelectorAll("tbody tr").forEach(function (tr) {
      var c = tr.children; if (c.length < 2) return;
      var f = c[0], m = c[1], r = { tr: tr, f: f, m: m, t: t, id: hash((f.textContent + "|" + m.textContent).replace(/\s+/g, " ").slice(0, 160)), hasM: m.textContent.trim().length > 0 };
      var act = document.createElement("span"); act.className = "fs-act";
      act.innerHTML = '<button type="button" data-k="1">Knew it</button><button type="button" data-k="0">Not yet</button>';
      m.appendChild(act); r.act = act;
      act.addEventListener("click", function (e) {
        var b = e.target.closest("button"); if (!b) return;
        marks[r.id] = +b.getAttribute("data-k"); save(); paint(r); tally();
        if (only.checked && marks[r.id] === 1) tr.classList.add("fs-gone");
      });
      [f, m].forEach(function (cell) {
        cell.addEventListener("click", function (e) {
          if (!cell.classList.contains("fs-hide") || e.target.closest(".fs-act")) return;
          cell.classList.remove("fs-hide"); tr.classList.add("fs-open");
        });
      });
      rows.push(r); t._rows.push(r);
    });
  });
  tools.innerHTML =
    '<div class="fs-modes" role="group" aria-label="Study mode">' +
    '<button type="button" data-m="read" aria-pressed="true">Read</button>' +
    '<button type="button" data-m="f" aria-pressed="false">Quiz me: hide the formulas</button>' +
    '<button type="button" data-m="m" aria-pressed="false">Quiz me: hide the meanings</button></div>' +
    '<label class="fs-only"><input type="checkbox"> Only show the ones I\'m still learning</label>' +
    '<div class="fs-prog"><div class="fs-bar"><span></span></div><p></p><button type="button" class="fs-reset">Reset my marks</button></div>' +
    '<p class="fs-hint" hidden>Try to recall the hidden part, then tap it to check yourself and mark how you did.</p>';
  var only = tools.querySelector(".fs-only input"), mode = "read";
  function paint(r) {
    r.tr.classList.toggle("fs-known", marks[r.id] === 1);
    r.tr.classList.toggle("fs-again", marks[r.id] === 0);
  }
  function apply() {
    document.body.classList.toggle("fs-quiz", mode !== "read");
    tools.querySelector(".fs-hint").hidden = mode === "read";
    rows.forEach(function (r) {
      r.f.classList.remove("fs-hide"); r.m.classList.remove("fs-hide"); r.tr.classList.remove("fs-open");
      var skip = mode === "f" && !r.hasM;
      r.tr.classList.toggle("fs-skip", mode !== "read" && skip);
      if (mode === "f" && !skip) r.f.classList.add("fs-hide");
      if (mode === "m" && r.hasM) r.m.classList.add("fs-hide");
      r.tr.classList.toggle("fs-gone", only.checked && marks[r.id] === 1);
      paint(r);
    });
  }
  function tally() {
    var k = 0;
    rows.forEach(function (r) { if (marks[r.id] === 1) k++; });
    tools.querySelector(".fs-bar span").style.width = (rows.length ? 100 * k / rows.length : 0) + "%";
    tools.querySelector(".fs-prog p").innerHTML = "<b>" + k + " of " + rows.length + "</b> formulas marked “Knew it”";
    tables.forEach(function (t) {
      var n = 0; t._rows.forEach(function (r) { if (marks[r.id] === 1) n++; });
      t._count.textContent = n === t._rows.length && n ? "This topic: all " + n + " known" : "This topic: " + n + " of " + t._rows.length + " known";
      t._count.classList.toggle("done", n === t._rows.length && n > 0);
    });
  }
  tools.querySelector(".fs-modes").addEventListener("click", function (e) {
    var b = e.target.closest("button"); if (!b) return;
    mode = b.getAttribute("data-m");
    tools.querySelectorAll(".fs-modes button").forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
    apply();
    if (mode !== "read" && window.fpTrack) window.fpTrack("formula_quiz_start");
  });
  only.addEventListener("change", apply);
  tools.querySelector(".fs-reset").addEventListener("click", function () {
    marks = {}; try { localStorage.removeItem(KEY); } catch (e) {} apply(); tally();
  });
  apply(); tally();
})();

/* ---- 1-to-1 retake sessions: pick a weekend slot (next 6 months), send a request ---- */
(function () {
  var bk = document.querySelector(".bk");
  if (!bk) return;
  var EP = bk.getAttribute("data-endpoint"), TIMES = { 6: ["10:00", "10:30"], 0: ["15:00", "15:30"] };
  var zone = (Intl.DateTimeFormat().resolvedOptions().timeZone || "your local time");
  bk.querySelector(".bk-zone").textContent = zone.replace(/_/g, " ");
  function berlinOffset(ms) {
    var p = {}; new Intl.DateTimeFormat("en-GB", { timeZone: "Europe/Berlin", hourCycle: "h23", year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit" })
      .formatToParts(new Date(ms)).forEach(function (x) { p[x.type] = x.value; });
    return Date.UTC(+p.year, +p.month - 1, +p.day, +p.hour, +p.minute) - ms;
  }
  function berlinToUTC(y, m, d, hm) {
    var g = Date.UTC(y, m, d, +hm.slice(0, 2), +hm.slice(3)), t = g - berlinOffset(g);
    var o2 = berlinOffset(t); return o2 === berlinOffset(g) ? t : g - o2;
  }
  function berlinDay(ms) { // y, m, d and weekday of a date in Berlin
    var p = {}; new Intl.DateTimeFormat("en-GB", { timeZone: "Europe/Berlin", year: "numeric", month: "2-digit", day: "2-digit", weekday: "short" })
      .formatToParts(new Date(ms)).forEach(function (x) { p[x.type] = x.value; });
    return { y: +p.year, m: +p.month - 1, d: +p.day, w: ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"].indexOf(p.weekday) };
  }
  var now = Date.now(), slots = [], seen = {};
  for (var i = 0; i < 184; i++) {
    var b = berlinDay(now + i * 864e5), key = b.y + "-" + b.m + "-" + b.d;
    if (seen[key] || !TIMES[b.w]) continue; seen[key] = 1;
    TIMES[b.w].forEach(function (hm) {
      var t = berlinToUTC(b.y, b.m, b.d, hm);
      if (t > now + 48 * 3600e3) slots.push(t);
    });
  }
  var fDay = new Intl.DateTimeFormat(undefined, { weekday: "long", day: "numeric", month: "long" });
  var fTime = new Intl.DateTimeFormat(undefined, { hour: "2-digit", minute: "2-digit" });
  var fMonth = new Intl.DateTimeFormat(undefined, { month: "long", year: "numeric" });
  var fBerlin = new Intl.DateTimeFormat("en-GB", { timeZone: "Europe/Berlin", weekday: "short", day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
  var months = [], byMonth = {};
  slots.forEach(function (t) {
    var d = new Date(t), k = d.getFullYear() + "-" + d.getMonth();
    if (!byMonth[k]) { byMonth[k] = []; months.push({ k: k, label: fMonth.format(d) }); }
    byMonth[k].push(t);
  });
  var taken = {}, chosen = null, cur = months.length ? months[0].k : null;
  var mEl = bk.querySelector(".bk-months"), dEl = bk.querySelector(".bk-days"), form = bk.querySelector(".bk-form");
  function iso(t) { return new Date(t).toISOString(); }
  function drawMonths() {
    mEl.innerHTML = months.map(function (m) { return '<button type="button" role="tab" data-k="' + m.k + '" aria-selected="' + (m.k === cur) + '">' + m.label + "</button>"; }).join("");
  }
  function drawDays() {
    var groups = {}, order = [];
    (byMonth[cur] || []).forEach(function (t) { var k = new Date(t).toDateString(); if (!groups[k]) { groups[k] = []; order.push(k); } groups[k].push(t); });
    dEl.innerHTML = order.map(function (k) {
      return '<div class="bk-day"><p>' + fDay.format(new Date(groups[k][0])) + "</p><div>" + groups[k].map(function (t) {
        var tk = taken[iso(t)];
        return '<button type="button" data-t="' + t + '"' + (tk ? " disabled" : "") + ' aria-pressed="' + (chosen === t) + '">' + (tk ? "Taken" : fTime.format(new Date(t))) + "</button>";
      }).join("") + "</div></div>";
    }).join("") || '<p class="bk-note">No open times this month.</p>';
  }
  function choose(t) {
    chosen = t;
    bk.querySelector(".bk-chosen").innerHTML = "Your time: <b>" + fDay.format(new Date(t)) + ", " + fTime.format(new Date(t)) + "</b> (" + zone.replace(/_/g, " ") + "), which is " + fBerlin.format(new Date(t)) + " in Germany";
    form.classList.add("ready"); drawDays();
  }
  mEl.addEventListener("click", function (e) { var b = e.target.closest("button"); if (!b) return; cur = b.getAttribute("data-k"); drawMonths(); drawDays(); });
  dEl.addEventListener("click", function (e) {
    var b = e.target.closest("button"); if (!b || b.disabled) return;
    choose(+b.getAttribute("data-t"));
    if (window.fpTrack) window.fpTrack("tutor_slot_chosen");
  });
  drawMonths(); drawDays();
  if (EP) fetch(EP).then(function (r) { return r.json(); }).then(function (j) { (j.taken || []).forEach(function (x) { taken[x] = 1; }); drawDays(); }).catch(function () {});
  var err = bk.querySelector(".bk-err");
  form.addEventListener("submit", function (e) {
    e.preventDefault(); err.textContent = "";
    var f = form.elements, need = [["name", "your name"], ["email", "your email"], ["level", "the level you are retaking"], ["window", "the exam window"], ["result", "your result"], ["prep", "how you prepared"]];
    if (!chosen) { err.textContent = "Please pick a time first."; return; }
    for (var i = 0; i < need.length; i++) if (!String(f[need[i][0]].value || "").trim()) { err.textContent = "Please add " + need[i][1] + "."; return; }
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(f.email.value)) { err.textContent = "Please check your email address."; return; }
    if (!f.ok.checked) { err.textContent = "Please tick the box to agree to how your details are used."; return; }
    if (!EP) { err.textContent = "Booking is not open yet. Please try again later."; return; }
    var btn = form.querySelector("button[type=submit]"); btn.disabled = true; btn.textContent = "Sending…";
    var d = { slot: iso(chosen), local: fDay.format(new Date(chosen)) + ", " + fTime.format(new Date(chosen)) + " (" + zone + ")", tz: zone,
      name: f.name.value.trim(), email: f.email.value.trim(), level: f.level.value, country: f.country.value.trim(), window: f.window.value,
      result: f.result.value, prep: f.prep.value.trim(), goals: f.goals.value.trim(), website: f.website.value };
    fetch(EP, { method: "POST", body: JSON.stringify(d) }).then(function (r) { return r.json(); }).then(function (j) {
      if (j.ok) {
        form.hidden = true; bk.querySelector(".bk-step").hidden = true;
        var done = bk.querySelector(".bk-done"); done.hidden = false; bk.querySelector(".bk-mail").textContent = d.email; done.focus();
        if (window.fpTrack) window.fpTrack("tutor_request_sent");
        return;
      }
      if (j.error === "taken") { taken[d.slot] = 1; chosen = null; drawDays(); err.textContent = "Someone has just requested that time. Please pick another one."; }
      else err.textContent = "That didn't go through (" + (j.error || "error") + "). Please check the form and try again.";
      btn.disabled = false; btn.textContent = "Send my request";
    }).catch(function () { err.textContent = "That didn't go through. Please check your connection and try again."; btn.disabled = false; btn.textContent = "Send my request"; });
  });
})();

/* ---- scroll-linked motion (Nov 2026): figures drift and settle as you scroll; the hero stack opens up;
   the "what each level looks like" section pins and steps through Level I, II and III. Off for reduced motion. ---- */
(function () {
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  var root = document.documentElement; root.classList.add("sm");
  var par = [].slice.call(document.querySelectorAll("[data-par], .post .figure, .ccard"));
  par = par.filter(function (e, i) { return par.indexOf(e) === i && !e.closest(".scrolly") && !(e.parentNode.closest && e.parentNode.closest("[data-par]")); });
  par.forEach(function (e) { e.classList.add("par"); });
  var hero = document.querySelector(".h5");
  var sy = document.querySelector(".scrolly");
  var steps = sy ? sy.querySelectorAll(".sy-step") : [], figs = sy ? sy.querySelectorAll(".sy-fig") : [], rail = sy ? sy.querySelector(".sy-rail i") : null, cur = 0;
  function pin() { return false; }
  function setStep(i) {
    if (i === cur) return; cur = i;
    steps.forEach(function (s, k) { s.classList.toggle("on", k === i); s.classList.toggle("past", k < i); });
    figs.forEach(function (f, k) { f.classList.toggle("on", k === i); f.classList.toggle("past", k < i); });
  }
  if (sy) {
    sy.classList.toggle("pinned", pin());
    steps.forEach(function (s, k) { s.addEventListener("click", function () {
      if (!sy.classList.contains("pinned")) { setStep(k); return; }
      var r = sy.getBoundingClientRect(), span = sy.offsetHeight - window.innerHeight;
      window.scrollTo({ top: window.scrollY + r.top + span * (k + 0.5) / steps.length, behavior: "smooth" });
    }); });
  }
  var ticking = false;
  function frame() {
    ticking = false;
    var vh = window.innerHeight;
    par.forEach(function (e) {
      var r = e.getBoundingClientRect();
      if (r.bottom < -100 || r.top > vh + 100) return;
      var p = Math.max(0, Math.min(1, (vh - r.top) / (vh + r.height)));   /* 0 entering at the bottom, 1 leaving at the top */
      e.style.setProperty("--p", p.toFixed(3));
    });
    if (hero) {
      var h = hero.getBoundingClientRect(), q = Math.max(0, Math.min(1, -h.top / Math.max(1, h.height)));
      hero.style.setProperty("--q", q.toFixed(3));
    }
    if (sy && sy.classList.contains("pinned")) {
      var r2 = sy.getBoundingClientRect(), span2 = sy.offsetHeight - vh, u = Math.max(0, Math.min(0.9999, -r2.top / Math.max(1, span2)));
      setStep(Math.floor(u * steps.length));
      sy.style.setProperty("--u", Math.max(0.02, u).toFixed(3));
    }
  }
  function onScroll() { if (!ticking) { ticking = true; requestAnimationFrame(frame); } }
  window.addEventListener("scroll", onScroll, { passive: true });
  window.addEventListener("resize", function () { if (sy) sy.classList.toggle("pinned", pin()); onScroll(); });
  frame();
})();

/* ---- first-principles scene (Nov 2026): timeline progress u drives keyframes data-k="u,x,y,s,o,sy;..." ---- */
(function () {
  var sec = document.querySelector(".fps"); if (!sec) return;
  var still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var els = [].slice.call(sec.querySelectorAll("[data-k]")).map(function (e) {
    return { e: e, k: e.getAttribute("data-k").split(";").map(function (f) { return f.split(",").map(Number); }) };
  });
  var caps = sec.querySelectorAll(".fps-cap"), steps = sec.querySelectorAll(".fps-steps li");
  function sm(t) { return t * t * (3 - 2 * t); }
  function at(k, u) {
    if (u <= k[0][0]) return k[0];
    for (var i = 1; i < k.length; i++) if (u <= k[i][0]) {
      var a = k[i - 1], b = k[i], t = sm((u - a[0]) / Math.max(1e-6, b[0] - a[0])), r = [u];
      for (var j = 1; j < a.length; j++) r.push(a[j] + (b[j] - a[j]) * t);
      return r;
    }
    return k[k.length - 1];
  }
  var last = -1, active = -1, captionCache = [];
  function draw(u) {
    if (u === last || (Math.abs(u - last) < 0.000015 && u !== 0 && u !== 1)) return; last = u;
    els.forEach(function (o) {
      var v = at(o.k, u);
      var transform = "translate(" + v[1].toFixed(3) + " " + v[2].toFixed(3) + ") scale(" + v[3].toFixed(3) + " " + (v[3] * v[5]).toFixed(4) + ")";
      var opacity = v[4].toFixed(3);
      if (transform !== o.transform) { o.e.setAttribute("transform", transform); o.transform = transform; }
      if (opacity !== o.opacity) { o.e.style.opacity = opacity; o.opacity = opacity; }
    });
    var cur = 0; caps.forEach(function (c, i) { if (u >= +c.getAttribute("data-u")) cur = i; });
    caps.forEach(function (c, i) {
      if (cur !== active) {
        c.classList.toggle("on", i === cur);
        c.setAttribute("aria-hidden",i === cur ? "false" : "true");
      }
      if (still) return;
      var start = Number(c.getAttribute("data-u"));
      var next = i + 1 < caps.length ? Number(caps[i+1].getAttribute("data-u")) : 1;
      var widthIn = i > 0 ? Math.min(.055, (start - Number(caps[i-1].getAttribute("data-u"))) * .7) : .03;
      var widthOut = i + 1 < caps.length ? Math.min(.055, (next - start) * .7) : .03;
      var enter = i === 0 ? 1 : sm(Math.max(0, Math.min(1,(u-start+widthIn/2)/widthIn)));
      var exit = i === caps.length-1 ? 1 : 1-sm(Math.max(0,Math.min(1,(u-next+widthOut/2)/widthOut)));
      var alpha = enter * exit;
      var opacity = alpha.toFixed(4), transform = "translate3d(0," + ((1-enter)*12-(1-exit)*8).toFixed(2) + "px,0)";
      var pointer = alpha > .5 ? "auto" : "none";
      var cached = captionCache[i] || (captionCache[i] = {});
      if (cached.opacity !== opacity) { c.style.opacity = opacity; cached.opacity = opacity; }
      if (cached.transform !== transform) { c.style.transform = transform; cached.transform = transform; }
      if (cached.pointer !== pointer) { c.style.pointerEvents = pointer; cached.pointer = pointer; }
    });
    if (cur !== active) {
      steps.forEach(function (s, i) { s.classList.toggle("on", i === cur); s.classList.toggle("past", i < cur); });
      active = cur;
    }
    sec.style.setProperty("--u", u.toFixed(3));
  }
  if (still) { sec.classList.add("static"); draw(1); return; }
  sec.classList.add("auto");
  var stage=sec.querySelector(".fps-stage");
  var elapsed=0, previous=0, raf2=0, visible=false;
  // Start on the fully formed equation. Cut back to it without a blank frame.
  var total=26000, paused=false;
  function paint(){
    var t=elapsed;
    // Keep the opening caption fully legible, then start the first movement promptly.
    draw(t<1300 ? .005 : t<1500 ? .005+.045*(t-1300)/200 : t<5500 ? .05+.26*(t-1500)/4000 :
      t<12000 ? .31+.36*(t-5500)/6500 : t<15000 ? .67+.33*(t-12000)/3000 : 1);
  }
  var toggle=document.createElement("button");
  toggle.type="button";
  toggle.className="fp-play";
  function showControl(){
    var label=paused?"Play animation":"Pause animation";
    toggle.setAttribute("aria-label",label);
    toggle.title=label;
    toggle.innerHTML='<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="currentColor"><path d="'+
      (paused?'M7 4L20 12 7 20Z':'M6 4h4v16H6zM14 4h4v16h-4z')+'"/></svg>';
  }
  showControl();
  stage.appendChild(toggle);
  toggle.onclick=function(){
    paused=!paused;
    showControl();
    if(paused)stop();else start();
  };
  function loop(now){
    raf2=0;if(!visible||document.hidden){previous=0;return;}
    var dt=previous?now-previous:0;previous=now;elapsed=(elapsed+dt)%total;paint();raf2=requestAnimationFrame(loop);
  }
  function start(){if(!paused&&!raf2&&visible&&!document.hidden){previous=0;raf2=requestAnimationFrame(loop);}}
  function stop(){if(raf2)cancelAnimationFrame(raf2);raf2=0;previous=0;}
  function restart(){elapsed=0;last=-1;paint();}
  if("IntersectionObserver" in window){
    new IntersectionObserver(function(es){var next=es[0].isIntersecting;if(next&&!visible){visible=true;start();}else if(!next){visible=false;stop();}},{threshold:.15}).observe(stage);
  }else{visible=true;start();}
  document.addEventListener("visibilitychange",function(){if(document.hidden)stop();else start();});
  restart();
})();

/* ---- "what each level looks like": one level at a time, advancing on its own while in view ---- */
(function () {
  var sy = document.querySelector(".scrolly"); if (!sy) return;
  var steps = sy.querySelectorAll(".sy-step"), figs = sy.querySelectorAll(".sy-fig"), i = 0, tm = 0, user = false;
  function show(k) { i = k; steps.forEach(function (s, n) { s.classList.toggle("on", n === k); }); figs.forEach(function (f, n) { f.classList.toggle("on", n === k); f.classList.toggle("past", n < k); }); }
  steps.forEach(function (s, n) { s.addEventListener("click", function () { user = true; clearInterval(tm); show(n); }); });
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches || !("IntersectionObserver" in window)) return;
  new IntersectionObserver(function (es) {
    clearInterval(tm);
    if (es[0].isIntersecting && !user) tm = setInterval(function () { show((i + 1) % steps.length); }, 7000);
  }, { threshold: 0.5 }).observe(sy);
})();

/* Signed-in indicator: when the visitor has signed in with Google on a course lesson (fp-member, set by gate.js),
   show their initial and first name in the header on every page, with their email and a sign-out button. */
(function () {
  var m; try { m = JSON.parse(localStorage.getItem("fp-member") || "null"); } catch (e) { m = null; }
  var bar = document.querySelector("header.top .wrap");
  if (!m || !m.e || !bar) return;
  var name = (m.n || m.e.split("@")[0]).split(" ")[0];
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };
  var box = document.createElement("div");
  box.className = "acct";
  box.innerHTML = '<button type="button" class="acct-btn" aria-expanded="false" aria-haspopup="true" aria-label="Signed in as ' + esc(m.e) + '">' +
    '<span class="acct-i" aria-hidden="true">' + esc(name.charAt(0).toUpperCase()) + '</span><span class="acct-n">' + esc(name) + '</span></button>' +
    '<div class="acct-menu" hidden><p>Signed in with Google as<br><b>' + esc(m.e) + '</b></p>' +
    '<p class="acct-s">All prerequisites lessons are open to you.</p><a href="prerequisites.html">Go to the courses</a>' +
    '<button type="button" class="linkbtn" data-signout>Sign out</button></div>';
  var burger = bar.querySelector(".burger");
  bar.appendChild(box);
  var btn = box.querySelector(".acct-btn"), menu = box.querySelector(".acct-menu");
  btn.addEventListener("click", function (e) { e.stopPropagation(); var o = menu.hidden; menu.hidden = !o; btn.setAttribute("aria-expanded", o ? "true" : "false"); });
  document.addEventListener("click", function (e) { if (!box.contains(e.target)) { menu.hidden = true; btn.setAttribute("aria-expanded", "false"); } });
  box.querySelector("[data-signout]").addEventListener("click", function () {
    try { localStorage.removeItem("fp-member"); } catch (x) {}
    if (window.google && google.accounts && google.accounts.id) google.accounts.id.disableAutoSelect();
    location.reload();
  });
})();


(function(){
 if(document.querySelector("article.post")||window.matchMedia("(prefers-reduced-motion: reduce)").matches||!("IntersectionObserver" in window)||!Element.prototype.animate)return;
 var observer=new IntersectionObserver(function(entries){entries.forEach(function(e){if(!e.isIntersecting)return;observer.unobserve(e.target);e.target.animate([{opacity:.75,transform:"translateY(10px)"},{opacity:1,transform:"none"}],{duration:450,easing:"cubic-bezier(.22,1,.36,1)",fill:"none"});});},{threshold:.15});
 document.querySelectorAll(".ap-path h2,.ap-levels a,.fps-head,.lib h2,.ap-philosophy h2,.ap-philosophy-copy,.ap-principles>div,.acard h1,.acard .lead,.post .figure,.post .jc,.post .body > h2").forEach(function(e){observer.observe(e);});
})();

/* Consistent compact wordmark, retaining the existing link and accessible name. */
(function(){var b=document.querySelector("header.top .brand");if(b){b.innerHTML='<span class="fp-wordmark">First Principles<span aria-hidden="true">.</span></span>';b.setAttribute("aria-label","First Principles home");}})();

/* Intent-based navigation prefetch: bounded, same-origin public documents only. */
(function(){
 var conn=navigator.connection;
 if(conn&&(conn.saveData||/^(slow-)?2g$/.test(conn.effectiveType)))return;
 var seen=new Set(),timer=0;
 function eligible(a){
   if(!a||a.hasAttribute("download")||a.target||a.closest(".mi.has > .ml"))return null;
   try{var u=new URL(a.href,location.href);if(u.origin!==location.origin||u.search||u.hash||!/(?:\.html|\/$)/.test(u.pathname)||u.pathname===location.pathname)return null;return u.href;}catch(e){return null;}
 }
 function queue(e){var url=eligible(e.target.closest&&e.target.closest("a[href]"));if(!url||seen.has(url)||seen.size>=4)return;clearTimeout(timer);timer=setTimeout(function(){if(seen.has(url)||seen.size>=4)return;seen.add(url);var link=document.createElement("link");link.rel="prefetch";link.href=url;document.head.appendChild(link);},120);}
 document.addEventListener("pointerover",queue,{passive:true});
 document.addEventListener("focusin",queue);
 document.addEventListener("pointerout",function(){clearTimeout(timer);},{passive:true});
})();
