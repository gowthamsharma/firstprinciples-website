/* Analyse your result. Main route: the candidate drops their CFA score report PDF; results-pdf.js reads it in the
   browser. Fallback: enter the numbers by hand. Both feed render(), which applies CFA Institute's own guidance
   (confidence interval against the minimum passing score; topic intervals against 50% and 70%). The priority list is
   our study-planning heuristic and is labelled as such. Nothing is uploaded or saved. */
(function () {
  var root = document.getElementById("analyser"), dataEl = document.getElementById("ra-data");
  if (!root || !dataEl) return;
  var D = JSON.parse(dataEl.textContent);
  var grid = document.getElementById("ra-grid"), out = document.getElementById("ra-out"), score = document.getElementById("ra-score");
  var drop = document.getElementById("ra-drop"), file = document.getElementById("ra-file"), msg = document.getElementById("ra-msg");
  var LV = ["", "Level I", "Level II", "Level III"], ROM = ["", "I", "II", "III"];
  function val(name) { var e = root.querySelector('input[name="' + name + '"]:checked'); return e ? e.value : ""; }
  function num(el) { var v = parseFloat(el.value); return isFinite(v) ? v : null; }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function r0(x) { return Math.round(x); }

  /* ---------- reading one topic, in CFA Institute's terms ---------- */
  function topicRead(t) {
    var s = t.s, lo = t.lo, hi = t.hi, has = lo != null && hi != null;
    if ((has && hi < 50) || t.up50 === "below") return ["low", "The whole interval is below 50%: CFA Institute suggests substantial remediation."];
    if (has && lo >= 70) return ["high", "The whole interval is above 70%: a reasonable signal of mastery. Keep it fresh with practice."];
    if (has && lo >= 50 && hi < 70) return ["mid", "The interval sits between 50% and 70%: CFA Institute suggests continuing diligent study."];
    var band = s != null ? (s >= 70 ? "high" : s >= 50 ? "mid" : "low") : t.band;
    if (band === "high") return ["high", has ? "Above 70%, but the interval reaches below it: good, not yet secure." : "Above 70% of available points."];
    if (band === "mid") return ["mid", has ? "Between 50% and 70%, with an interval that reaches " + (lo < 50 ? "below 50%: closer to weak than it looks." : "above 70%: keep studying, it may be nearly there.") : "Between 50% and 70%: keep studying this topic."];
    if (band === "low") return ["low", has ? "Below 50%, with an interval that reaches above it: still the weakest kind of result. Rebuild it from the foundations." : "Below 50% of available points: rebuild it from the foundations."];
    return ["mid", ""];
  }

  /* ---------- the overall scale, drawn like page 1 but horizontal ---------- */
  function overallSvg(d) {
    var sc = D.scale[d.lv], small = root.clientWidth < 560, W = small ? 360 : 640, x = function (v) { return 30 + (v - sc[0]) / (sc[1] - sc[0]) * (W - 60); };
    var o = '<svg class="ra-ov" viewBox="0 0 ' + W + ' 120" role="img" aria-label="Your scale score against the minimum passing score">';
    o += '<line x1="30" y1="86" x2="' + (W - 30) + '" y2="86" stroke="#BAC4CF"/>';
    for (var v = sc[0]; v <= sc[1]; v += 100) o += '<line x1="' + x(v) + '" y1="82" x2="' + x(v) + '" y2="90" stroke="#8D98A5"/>' + (small && (v - sc[0]) % 200 ? "" : '<text x="' + x(v) + '" y="106" text-anchor="middle" font-size="11" fill="#8D98A5">' + v + "</text>");
    if (d.ciLo != null && d.ciHi != null) o += '<rect x="' + x(d.ciLo) + '" y="42" width="' + Math.max(2, x(d.ciHi) - x(d.ciLo)) + '" height="26" rx="4" fill="rgba(122,174,214,.25)" stroke="#7AAED6"/>';
    if (d.avg != null) o += '<line x1="' + x(d.avg) + '" y1="34" x2="' + x(d.avg) + '" y2="86" stroke="#8D98A5" stroke-dasharray="4 4"/><text x="' + (x(d.avg) + (d.avg < d.mps ? -5 : 5)) + '" y="38" text-anchor="' + (d.avg < d.mps ? "end" : "start") + '" font-size="11" fill="#8D98A5">average</text>';
    o += '<line x1="' + x(d.mps) + '" y1="14" x2="' + x(d.mps) + '" y2="86" stroke="#E9EDF2" stroke-width="2"/><text x="' + (x(d.mps) + 6) + '" y="16" font-size="11" fill="#E9EDF2">pass line ' + d.mps + "</text>";
    if (d.score != null) o += '<line x1="' + x(d.score) + '" y1="38" x2="' + x(d.score) + '" y2="72" stroke="' + (d.score >= d.mps ? "#78C2AE" : "#E07F73") + '" stroke-width="4"/>';
    return o + "</svg>";
  }

  function render(d) {
    var sc = D.scale[d.lv], html = [];
    if (d.score != null && (d.score < sc[0] || d.score > sc[1])) html.push('<p class="ra-warn">' + LV[+d.lv] + " scale scores run from " + sc[0] + " to " + sc[1] + ". Check the number on page 1.</p>");

    /* overall */
    var o = "";
    var ci = d.ci || (d.up === "above" ? (d.passed ? "" : "overlap") : d.up === "below" ? "below" : "");
    if (d.ciLo != null && d.ciHi != null && !d.passed) ci = d.ciHi >= d.mps ? "overlap" : "below";
    if (d.score != null) o += overallSvg(d);
    if (d.passed) {
      o += "<p><b>You passed " + LV[+d.lv] + ".</b> Everyone who reaches the minimum passing score passes, whatever the score; there is no grade above a pass.</p>" +
        "<p>If you describe the result anywhere, Standard VII(B) applies: you may state the facts (for example, that you passed Level " + ROM[+d.lv] + "), but not imply that a score or a first-attempt pass shows superior ability, and not cite an expected date for earning the charter.</p>";
      if (d.lv === "3") o += "<p>Level III candidates who pass receive an email rather than a score report, so the topic breakdown below may not apply.</p>";
    } else {
      if (ci === "overlap") o += "<p><b>You were close.</b> The upper end of your confidence interval reaches the minimum passing score. CFA Institute's guidance is that you may still need to study a little more: targeted work on the weaker topics, not a restart.</p>";
      else if (ci === "below") o += "<p><b>The gap is real.</b> Your whole confidence interval sits below the minimum passing score. CFA Institute's guidance is to consider substantial remediation before retaking: change the plan, not only the hours.</p>";
      else if (ci === "above") o += "<p>An interval entirely above the line normally comes with a pass. Check the result on page 1 again.</p>";
      else o += "<p>Look at the blue rectangle on page 1. If it touches or crosses the minimum passing score line, you were close; if it sits entirely below, CFA Institute suggests substantial remediation.</p>";
      if (d.score != null && d.score < d.mps) o += "<p>Your score is " + (d.mps - d.score) + " scale points below " + d.mps + ". Scale points are not questions or percentages, so the gap cannot be turned into a number of marks.</p>";
      o += '<p class="small">If your score was very close to the line, the ethics adjustment may have applied. It can move a borderline result to either side.</p>';
    }
    if (d.score != null) {
      var facts = ["Score " + d.score, "minimum passing score " + d.mps];
      if (d.ciLo != null && d.ciHi != null) facts.push("interval about " + d.ciLo + " to " + d.ciHi);
      if (d.avg != null) facts.push("average of all candidates about " + d.avg);
      else if (d.vsAvg) facts.push(d.vsAvg + " the average of all candidates");
      o += '<p class="small">' + facts.join("; ") + ".</p>";
    }
    html.push('<div class="ra-card"><h3>Your overall result' + (d.exam ? ", " + esc(d.exam) + " " + LV[+d.lv] : "") + "</h3>" + o + "</div>");

    /* topics */
    var list = d.topics.map(function (t) {
      var rd = topicRead(t), w = (t.wl + t.wh) / 2, s = t.s != null ? t.s : null;
      var gap = s != null ? Math.max(0, 70 - s) : (rd[0] === "low" ? 30 : rd[0] === "mid" ? 12 : 0);
      return { t: t, k: rd[0], txt: rd[1], w: w, p: w * gap };
    });
    if (list.length) {
      var bars = list.map(function (L) {
        var t = L.t, inner = "";
        if (t.lo != null && t.hi != null) inner += '<i class="ra-ci" style="left:' + t.lo + "%;width:" + Math.max(1, t.hi - t.lo) + '%"></i>';
        if (t.avg != null) inner += '<i class="ra-avg" style="left:' + t.avg + '%"></i>';
        if (t.s != null) inner += '<i class="ra-dot" style="left:' + Math.min(100, Math.max(0, t.s)) + '%"></i>';
        var nums = t.s != null ? "About " + r0(t.s) + "%" + (t.lo != null ? " (interval " + r0(t.lo) + "–" + r0(t.hi) + "%)" : "") + ". " : "";
        var av = t.avgSide ? "The topic score is " + t.avgSide + " the average of all candidates. " : (t.avg != null && t.s != null ? "The topic score is " + (t.s >= t.avg ? "above" : "below") + " the average of all candidates. " : "");
        return '<li class="ra-b ' + L.k + '"><span class="ra-bn">' + esc(t.n) + ' <em>' + t.wl + "–" + t.wh + '%</em></span><span class="ra-bar">' + inner +
          '<i class="ra-l50"></i><i class="ra-l70"></i></span><span class="ra-bt">' + nums + L.txt + " " + av + "</span></li>";
      }).join("");
      html.push('<div class="ra-card"><h3>Topic by topic</h3><p class="small">Dashed lines at 50% and 70% of available points, as on the report; the short grey mark is the average of all candidates. No topic has its own pass mark, and these scores cannot be added up to your total.' +
        (d.source === "pdf" && d.numbers ? " Percentages are read from the report's chart and rounded, so treat them as approximate." : "") + '</p><ul class="ra-bars">' + bars + "</ul></div>");

      var pr = list.filter(function (L) { return L.p > 0; }).sort(function (a, b) { return b.p - a.p; });
      var head = d.passed ? "Topics to revisit" : "Where to spend the next hours";
      if (pr.length) {
        var max = pr[0].p;
        html.push('<div class="ra-card"><h3>' + head + '</h3><p class="small">Our study-planning rule of thumb, not a CFA Institute calculation: each topic\'s mid-point weight multiplied by its distance below 70%, the practice level CFA Institute suggests aiming for. Heavier, weaker topics come first.' +
          (d.passed ? " Later levels build on several of these topics, so a weak one is worth repairing before you move on." : "") + '</p><ol class="ra-pr">' +
          pr.slice(0, 6).map(function (L) { return "<li><span>" + esc(L.t.n) + '</span><i style="width:' + Math.round(L.p / max * 100) + '%"></i></li>'; }).join("") + "</ol></div>");
      } else if (!d.passed) {
        html.push('<div class="ra-card"><h3>' + head + "</h3><p>Every topic is at or above 70%. With a result close to the line, the gain usually comes from timing, mixed-topic practice and full mocks rather than from one topic.</p></div>");
      }
    }
    if (!d.passed) {
      html.push('<div class="ra-card"><h3>Sitting again</h3><ul><li>You may take each level up to six times, at most twice in a calendar year, and not in windows less than six months apart. The registration system shows the windows open to you.</li>' +
        "<li>CFA Institute suggests aiming for 70% or more on practice problems before the exam.</li>" +
        "<li>Results are not re-marked: retabulations are not available.</li></ul>" +
        '<p><a href="blog-failed-cfa-level-1.html">A 20-week retake plan</a> and <a href="cfa-tutor.html">a 1-to-1 session to read the report together</a>.</p></div>');
    }
    out.innerHTML = html.join("");
    out.hidden = false;
    out.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "start" });
    if (window.fpTrack) window.fpTrack("result_analyse_" + (d.source || "hand"));
  }

  /* ---------- route 1: the PDF ---------- */
  function say(t, bad) { msg.textContent = t; msg.className = "ra-msg" + (bad ? " bad" : ""); msg.hidden = !t; }
  function take(f) {
    if (!f) return;
    if (!/\.pdf$/i.test(f.name) && f.type !== "application/pdf") { say("Choose the PDF of your score report.", true); return; }
    if (f.size > 8e6) { say("That file is larger than a CFA score report. Choose the report PDF.", true); return; }
    say("Reading your report on this device…");
    drop.classList.add("busy");
    var go = function () {
      f.arrayBuffer().then(function (buf) { return window.fpReadCFAReport(buf); }).then(function (d) {
        drop.classList.remove("busy"); file.value = "";
        d.source = "pdf";
        say("Read on this device. Nothing was uploaded or saved; your name and CFA Institute ID were not read.");
        render(d);
      }).catch(function (e) { drop.classList.remove("busy"); file.value = ""; say(e && e.message && !/^[A-Z][a-z]+Error/.test(e.message) ? e.message : "This PDF could not be read. Make sure it is the score report from your CFA Institute account, or enter the numbers by hand below.", true); });
    };
    if (window.fpReadCFAReport) go();
    else { var s = document.createElement("script"); s.src = "results-pdf.js?v=1"; s.onload = go; s.onerror = function () { drop.classList.remove("busy"); say("The reader could not load. Check your connection and try again.", true); }; document.head.appendChild(s); }
  }
  file.addEventListener("change", function () { take(file.files[0]); });
  ["dragenter", "dragover"].forEach(function (ev) { drop.addEventListener(ev, function (e) { e.preventDefault(); drop.classList.add("over"); }); });
  ["dragleave", "drop"].forEach(function (ev) { drop.addEventListener(ev, function (e) { e.preventDefault(); drop.classList.remove("over"); }); });
  drop.addEventListener("drop", function (e) { take(e.dataTransfer && e.dataTransfer.files[0]); });

  /* ---------- route 2: by hand ---------- */
  function rows() {
    var lv = val("lv"), sc = D.scale[lv];
    score.placeholder = "for example " + (sc[2] - 30);
    score.min = sc[0]; score.max = sc[1];
    grid.innerHTML = '<div class="ra-gh"><span>Topic and weight</span><span>Score %</span><span>Low %</span><span>High %</span></div>' +
      D.topics[lv].map(function (t, i) {
        return '<div class="ra-tr" data-i="' + i + '"><span class="ra-tn">' + esc(t[0]) + " <em>" + t[1] + "–" + t[2] + '%</em></span>' +
          '<input type="number" min="0" max="100" inputmode="decimal" aria-label="' + esc(t[0]) + ' score" class="ra-s">' +
          '<input type="number" min="0" max="100" inputmode="decimal" aria-label="' + esc(t[0]) + ' interval low" class="ra-lo">' +
          '<input type="number" min="0" max="100" inputmode="decimal" aria-label="' + esc(t[0]) + ' interval high" class="ra-hi"></div>';
      }).join("");
  }
  function byHand() {
    var lv = val("lv"), T = D.topics[lv], tps = [];
    grid.querySelectorAll(".ra-tr").forEach(function (r, i) {
      var v = num(r.querySelector(".ra-s")); if (v == null) return;
      var lo = num(r.querySelector(".ra-lo")), hi = num(r.querySelector(".ra-hi"));
      if (lo != null && hi != null && lo > hi) { var t = lo; lo = hi; hi = t; }
      tps.push({ n: T[i][0], wl: T[i][1], wh: T[i][2], s: v, lo: lo, hi: hi });
    });
    render({ lv: lv, passed: val("res") === "pass", score: num(score), mps: D.scale[lv][2], ci: val("ci"), topics: tps, source: "hand" });
  }
  root.querySelectorAll('input[name="lv"]').forEach(function (r) { r.addEventListener("change", rows); });
  document.getElementById("ra-go").addEventListener("click", byHand);
  rows();
})();
