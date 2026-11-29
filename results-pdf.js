/* Reads a CFA Program score report PDF inside the browser (pdf.js, served from this site).
   Nothing is uploaded or stored. The report carries two things we use:
   1. its accessible text description (exam, result, score, minimum passing score, and for each topic its weight
      and CFA Institute's own statements: above or below 70% and 50%, the topic average, and the interval's upper bound);
   2. the chart drawing, from which the positions of the score line, interval rectangle and average line give the numbers.
   Name and CFA Institute ID are on the report but are never read into the result. */
(function () {
  var BASE = "vendor/pdfjs/";
  var loading = null;
  function lib() {
    if (window.pdfjsLib) return Promise.resolve(window.pdfjsLib);
    if (loading) return loading;
    loading = new Promise(function (ok, bad) {
      var s = document.createElement("script");
      s.src = BASE + "pdf.min.js";
      s.onload = function () { window.pdfjsLib.GlobalWorkerOptions.workerSrc = BASE + "pdf.worker.min.js"; ok(window.pdfjsLib); };
      s.onerror = function () { loading = null; bad(new Error("The PDF reader could not load. Check your connection and try again.")); };
      document.head.appendChild(s);
    });
    return loading;
  }

  function mul(a, b) {
    return [a[0] * b[0] + a[2] * b[1], a[1] * b[0] + a[3] * b[1], a[0] * b[2] + a[2] * b[3], a[1] * b[2] + a[3] * b[3],
            a[0] * b[4] + a[2] * b[5] + a[4], a[1] * b[4] + a[3] * b[5] + a[5]];
  }
  function ap(m, x, y) { return [m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5]]; }
  function col(a) {
    if (typeof a === "string" && a[0] === "#") return [parseInt(a.substr(1, 2), 16), parseInt(a.substr(3, 2), 16), parseInt(a.substr(5, 2), 16)];
    if (a && a[0] != null) return [a[0], a[1], a[2]];
    return [0, 0, 0];
  }
  function is(c, t) { return Math.abs(c[0] - t[0]) < 8 && Math.abs(c[1] - t[1]) < 8 && Math.abs(c[2] - t[2]) < 8; }
  var BLUE = [205, 231, 245], GREY = [102, 102, 102], REF = [167, 168, 170], BLACK = [0, 0, 0];

  /* every filled rectangle and every stroked straight line on the page, in top-left page coordinates */
  function shapes(P, page) {
    return page.getOperatorList().then(function (ol) {
      var O = P.OPS, vp = page.getViewport({ scale: 1 });
      var st = { m: vp.transform.slice(), f: [0, 0, 0], s: [0, 0, 0], w: 1 }, stack = [], path = [], out = [];
      for (var i = 0; i < ol.fnArray.length; i++) {
        var fn = ol.fnArray[i], a = ol.argsArray[i];
        if (fn === O.save) stack.push({ m: st.m.slice(), f: st.f, s: st.s, w: st.w });
        else if (fn === O.restore) { if (stack.length) st = stack.pop(); }
        else if (fn === O.transform) st.m = mul(st.m, a);
        else if (fn === O.paintFormXObjectBegin) { stack.push({ m: st.m.slice(), f: st.f, s: st.s, w: st.w }); if (a && a[0]) st.m = mul(st.m, a[0]); }
        else if (fn === O.paintFormXObjectEnd) { if (stack.length) st = stack.pop(); }
        else if (fn === O.setFillRGBColor) st.f = col(a);
        else if (fn === O.setStrokeRGBColor) st.s = col(a);
        else if (fn === O.setLineWidth) st.w = a[0];
        else if (fn === O.constructPath) {
          var ops = a[0], c = a[1], k = 0, cur = null;
          path = [];
          for (var j = 0; j < ops.length; j++) {
            var op = ops[j];
            if (op === O.rectangle) {
              var p0 = ap(st.m, c[k], c[k + 1]), p1 = ap(st.m, c[k] + c[k + 2], c[k + 1] + c[k + 3]); k += 4;
              path.push({ r: 1, x0: Math.min(p0[0], p1[0]), x1: Math.max(p0[0], p1[0]), y0: Math.min(p0[1], p1[1]), y1: Math.max(p0[1], p1[1]) });
            } else if (op === O.moveTo) { cur = ap(st.m, c[k], c[k + 1]); k += 2; }
            else if (op === O.lineTo) { var q = ap(st.m, c[k], c[k + 1]); k += 2; if (cur) path.push({ x0: cur[0], y0: cur[1], x1: q[0], y1: q[1] }); cur = q; }
            else if (op === O.curveTo) k += 6;
            else if (op === O.curveTo2 || op === O.curveTo3) k += 4;
          }
        } else if (fn === O.fill || fn === O.eoFill || fn === O.fillStroke || fn === O.eoFillStroke) {
          path.forEach(function (p) { if (p.r) out.push({ t: "rect", x0: p.x0, x1: p.x1, y0: p.y0, y1: p.y1, c: st.f }); });
          path = [];
        } else if (fn === O.stroke || fn === O.closeStroke) {
          path.forEach(function (p) {
            if (!p.r) out.push({ t: "line", x0: Math.min(p.x0, p.x1), x1: Math.max(p.x0, p.x1), y0: Math.min(p.y0, p.y1), y1: Math.max(p.y0, p.y1), c: st.s, w: st.w });
          });
          path = [];
        } else if (fn === O.endPath) path = [];
      }
      return out;
    });
  }
  function text(page) {
    return page.getTextContent().then(function (tc) { return tc.items.map(function (i) { return i.str; }).join(" ").replace(/\s+/g, " "); });
  }
  var hz = function (l) { return Math.abs(l.y1 - l.y0) < 0.6 && l.x1 - l.x0 > 4; };
  var mid = function (o) { return (o.x0 + o.x1) / 2; };

  /* page 1: the overall chart. Scale from the score line and the minimum-passing-score line, whose values are printed. */
  function overall(sh, score, mps) {
    var mpsL = sh.filter(function (l) { return l.t === "line" && hz(l) && is(l.c, GREY) && l.w < 1.5 && l.x1 - l.x0 > 80 && l.x1 - l.x0 < 600; })[0];
    if (!mpsL) return {};
    var near = function (o) { return o.x1 > mpsL.x0 && o.x0 < mpsL.x1 && Math.abs((o.y0 + o.y1) / 2 - mpsL.y0) < 90; };
    var rect = sh.filter(function (r) { return r.t === "rect" && is(r.c, BLUE) && near(r); })[0];
    var sc = sh.filter(function (l) { return l.t === "line" && hz(l) && is(l.c, GREY) && l.w >= 1.5 && near(l); })[0];
    var av = sh.filter(function (l) { return l.t === "line" && hz(l) && is(l.c, BLACK) && l.w >= 1.5 && near(l); })[0];
    if (!sc || score === mps) return {};
    var k = (mpsL.y0 - sc.y0) / (score - mps);
    if (!(k > 0)) return {};
    var v = function (y) { return Math.round(mps + (mpsL.y0 - y) / k); };
    return { lo: rect ? v(rect.y1) : null, hi: rect ? v(rect.y0) : null, avg: av ? v(av.y0) : null };
  }

  /* page 2: one column per topic; the 70% and 50% reference lines set the scale */
  function topics(sh) {
    var refs = sh.filter(function (l) { return l.t === "line" && hz(l) && is(l.c, REF); });
    var ys = {};
    refs.forEach(function (l) { var y = Math.round(l.y0 * 2) / 2; ys[y] = (ys[y] || 0) + 1; });
    var ry = Object.keys(ys).map(Number).filter(function (y) { return ys[y] >= 3; }).sort(function (a, b) { return a - b; });
    if (ry.length < 2) return null;
    var y70 = ry[0], y50 = ry[1], per = (y50 - y70) / 20;
    var pct = function (y) { return 50 + (y50 - y) / per; };
    var top = y70 - 45 * per, bot = y50 + 60 * per;
    var inChart = function (o) { var c = (o.y0 + o.y1) / 2; return c > top && c < bot; };
    var rects = sh.filter(function (r) { return r.t === "rect" && is(r.c, BLUE) && inChart(r); }).sort(function (a, b) { return a.x0 - b.x0; });
    var scores = sh.filter(function (l) { return l.t === "line" && hz(l) && is(l.c, GREY) && l.w >= 1.5 && inChart(l); });
    var avgs = sh.filter(function (l) { return l.t === "line" && hz(l) && is(l.c, BLACK) && l.w >= 1.5 && inChart(l); });
    var pick = function (arr, x) {
      var best = null, d = 1e9;
      arr.forEach(function (o) { var dd = Math.abs(mid(o) - x); if (dd < d) { d = dd; best = o; } });
      return d < 25 ? best : null;
    };
    var clip = function (p) { return Math.max(0, Math.min(100, p)); };
    var cols = scores.slice().sort(function (a, b) { return a.x0 - b.x0; });
    return cols.map(function (s) {
      var x = mid(s), r = pick(rects, x), a = pick(avgs, x);
      return { s: clip(pct(s.y0)), lo: r ? clip(pct(r.y1)) : null, hi: r ? clip(pct(r.y0)) : null, avg: a ? clip(pct(a.y0)) : null };
    });
  }

  function said(seg, re) { var m = seg.match(re); return m ? m[1].toLowerCase() : null; }

  function read(buf) {
    return lib().then(function (P) {
      return P.getDocument({ data: new Uint8Array(buf), isEvalSupported: false }).promise;
    }).then(function (doc) {
      var pages = [];
      for (var i = 1; i <= doc.numPages; i++) pages.push(doc.getPage(i));
      return Promise.all(pages).then(function (pg) {
        return Promise.all(pg.map(text)).then(function (tx) {
          return Promise.all(pg.map(function (p) { return shapes(window.pdfjsLib, p); })).then(function (sh) {
            doc.destroy();
            return build(tx, sh);
          });
        });
      });
    });
  }

  function build(tx, sh) {
    var all = tx.join(" ");
    if (!/CFA.{0,4}Program Exam Results/i.test(all)) throw new Error("This does not look like a CFA Program score report. Download the PDF from the results page of your CFA Institute account and try again.");
    var ex = all.match(/Exam:\s*(\d{4})\s+(\w+)\s+Level\s+(III|II|I)\b/);
    var lv = ex ? { I: "1", II: "2", III: "3" }[ex[3]] : null;
    var res = all.match(/Result:\s*(.*?)\s*Your Score/i);
    var passed = res ? !/not/i.test(res[1]) && /pass/i.test(res[1]) : /you passed/i.test(all);
    var score = +(all.match(/Your Score:\s*(\d{4})/) || [])[1] || null;
    var mps = +(all.match(/Minimum Passing Score \(MPS\):\s*(\d{4})/) || [])[1] || null;
    if (!lv || !score || !mps) throw new Error("The report was opened, but its level, score or minimum passing score could not be read. You can enter the numbers by hand below.");
    var up = said(all, /upper bound of a confidence interval around your score is (above|below) the Minimum Passing Score/i);
    var vsAvg = said(all, /Your score is (above|below) the Administration Average/i);

    var tps = [], re = /The topic (.+?) has a weight of (\d+) to (\d+) percent\.(.*?)(?=The topic |This graphic shows your exam performance on each|$)/g, m;
    while ((m = re.exec(all))) {
      var seg = m[4];
      var band = /Your score on [^.]*? is below seventy percent of all possible points in the topic and above fifty/i.test(seg) ? "mid" :
                 /Your score on [^.]*? is above seventy percent/i.test(seg) ? "high" : /Your score on [^.]*? is below fifty percent/i.test(seg) ? "low" :
                 /Your score on [^.]*? is below seventy percent/i.test(seg) ? "mid" : null;
      tps.push({ n: m[1].trim(), wl: +m[2], wh: +m[3], band: band,
                 avgSide: said(seg, /topic score is (above|below) the Topic Administration Average/i),
                 up70: said(seg, /upper bound[^.]*? is (above|below) seventy percent/i),
                 up50: said(seg, /upper bound[^.]*? is (above|below) fifty percent/i) });
    }
    var ov = sh[0] ? overall(sh[0], score, mps) : {};
    var g = null;
    for (var i = 1; i < sh.length && !g; i++) { var t = topics(sh[i]); if (t && t.length) g = t; }
    var numbers = !!(g && g.length === tps.length);
    tps.forEach(function (t, i) {
      if (numbers) { t.s = g[i].s; t.lo = g[i].lo; t.hi = g[i].hi; t.avg = g[i].avg; }
      /* the report's own words win: if a drawn number disagrees with them, drop the numbers for that topic */
      if (t.s != null && t.band) {
        var b = t.s >= 70 ? "high" : t.s >= 50 ? "mid" : "low";
        if (Math.abs(t.s - 70) > 1.5 && Math.abs(t.s - 50) > 1.5 && b !== t.band) { t.s = t.lo = t.hi = t.avg = null; }
      }
    });
    return { lv: lv, exam: ex ? ex[1] + " " + ex[2] : "", passed: passed, score: score, mps: mps, up: up, vsAvg: vsAvg,
             ciLo: ov.lo, ciHi: ov.hi, avg: ov.avg, topics: tps, numbers: numbers };
  }

  window.fpReadCFAReport = read;

})();
