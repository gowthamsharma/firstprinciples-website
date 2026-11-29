/* Analyse your result: reads the inputs from a CFA score report and applies CFA Institute's own guidance
   (confidence interval against the minimum passing score; topic intervals against 50% and 70%).
   The priority list is our study-planning heuristic, labelled as such. Nothing is sent anywhere. */
(function () {
  var root = document.getElementById("analyser"), dataEl = document.getElementById("ra-data");
  if (!root || !dataEl) return;
  var D = JSON.parse(dataEl.textContent);
  var grid = document.getElementById("ra-grid"), out = document.getElementById("ra-out"), score = document.getElementById("ra-score");
  function val(name) { var e = root.querySelector('input[name="' + name + '"]:checked'); return e ? e.value : ""; }
  function num(el) { var v = parseFloat(el.value); return isFinite(v) ? v : null; }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }

  function rows() {
    var lv = val("lv"), sc = D.scale[lv];
    score.placeholder = "for example " + (sc[2] - 30);
    score.min = sc[0]; score.max = sc[1];
    grid.innerHTML = '<div class="ra-gh"><span>Topic and weight</span><span>Score %</span><span>Low %</span><span>High %</span></div>' +
      D.topics[lv].map(function (t, i) {
        return '<div class="ra-tr" data-i="' + i + '"><span class="ra-tn">' + esc(t[0]) + ' <em>' + t[1] + "–" + t[2] + '%</em></span>' +
          '<input type="number" min="0" max="100" inputmode="decimal" aria-label="' + esc(t[0]) + ' score" class="ra-s">' +
          '<input type="number" min="0" max="100" inputmode="decimal" aria-label="' + esc(t[0]) + ' interval low" class="ra-lo">' +
          '<input type="number" min="0" max="100" inputmode="decimal" aria-label="' + esc(t[0]) + ' interval high" class="ra-hi"></div>';
      }).join("");
    out.hidden = true;
  }

  function topicRead(s, lo, hi) {
    var has = lo != null && hi != null;
    if (has && hi < 50) return ["low", "Interval entirely below 50%: CFA Institute suggests substantial remediation."];
    if (has && lo >= 70) return ["high", "Interval entirely above 70%: a reasonable signal of mastery. Keep it fresh with practice."];
    if (has && lo >= 50 && hi < 70) return ["mid", "Interval between 50% and 70%: CFA Institute suggests continuing diligent study."];
    if (s >= 70) return ["high", has ? "Score above 70%, but the interval reaches below it: good, not yet secure." : "Score at or above 70%. Add the interval limits to see how firm that is."];
    if (s >= 50) return ["mid", has ? "Score between 50% and 70%, with an interval that reaches " + (lo < 50 ? "below 50%: closer to weak than it looks." : "above 70%: keep studying, it may be nearly there.") : "Score between 50% and 70%: keep studying this topic."];
    return ["low", has ? "Score below 50%, with an interval that reaches above it: still the weakest kind of result. Rebuild it from the foundations." : "Score below 50%. Add the interval limits to check whether the whole range sits below 50%."];
  }

  function analyse() {
    var lv = val("lv"), res = val("res"), ci = val("ci"), sc = D.scale[lv], s = num(score), html = [];
    var L = ["", "Level I", "Level II", "Level III"][+lv];
    if (s != null && (s < sc[0] || s > sc[1])) { html.push('<p class="ra-warn">' + L + ' scale scores run from ' + sc[0] + ' to ' + sc[1] + '. Check the number on page 1.</p>'); }

    /* overall */
    var o = "";
    if (res === "pass") {
      o = "<p>You reached the standard. Everyone who reaches the minimum passing score passes, whatever the score; there is no grade above a pass.</p>" +
        "<p>If you describe the result anywhere, Standard VII(B) applies: you may state the facts (for example, that you passed Level " + ["", "I", "II", "III"][+lv] + "), but not imply that a score or a first-attempt pass shows superior ability, and not cite an expected date for earning the charter.</p>";
      if (lv === "3") o += "<p>Level III candidates who pass receive an email rather than a score report, so the topic breakdown below may not apply.</p>";
    } else {
      if (ci === "overlap") o = "<p><b>You were close.</b> Your confidence interval touches or crosses the minimum passing score. CFA Institute's guidance is that you may still need to study a little more: targeted work on the weaker topics, not a restart.</p>";
      else if (ci === "below") o = "<p><b>The gap is real.</b> Your whole confidence interval sits below the minimum passing score. CFA Institute's guidance is to consider substantial remediation before retaking: change the plan, not only the hours.</p>";
      else if (ci === "above") o = "<p>An interval entirely above the line normally comes with a pass. Check the result on page 1 again.</p>";
      else o = "<p>Look at the blue rectangle on page 1. If it touches or crosses the minimum passing score line, you were close; if it sits entirely below, CFA Institute suggests substantial remediation.</p>";
      if (s != null && s < sc[2]) o += "<p>Your score is " + (sc[2] - s) + " scale points below " + sc[2] + ". Scale points are not questions or percentages, so the gap cannot be turned into a number of marks.</p>";
      o += '<p class="small">If your score was very close to the line, the ethics adjustment may have applied. It can move a borderline result to either side.</p>';
    }
    html.push('<div class="ra-card"><h3>Your overall result</h3>' + o + "</div>");

    /* topics */
    var T = D.topics[lv], rowsEl = grid.querySelectorAll(".ra-tr"), list = [];
    rowsEl.forEach(function (r, i) {
      var v = num(r.querySelector(".ra-s")); if (v == null) return;
      var lo = num(r.querySelector(".ra-lo")), hi = num(r.querySelector(".ra-hi"));
      if (lo != null && hi != null && lo > hi) { var t = lo; lo = hi; hi = t; }
      var w = (T[i][1] + T[i][2]) / 2, rd = topicRead(v, lo, hi);
      list.push({ n: T[i][0], w: w, wr: T[i][1] + "–" + T[i][2] + "%", s: v, lo: lo, hi: hi, k: rd[0], t: rd[1], p: w * Math.max(0, 70 - v) });
    });
    if (list.length) {
      var bars = list.map(function (t) {
        var band = t.lo != null && t.hi != null ? '<i class="ra-ci" style="left:' + t.lo + "%;width:" + Math.max(1, t.hi - t.lo) + '%"></i>' : "";
        return '<li class="ra-b ' + t.k + '"><span class="ra-bn">' + esc(t.n) + ' <em>' + t.wr + '</em></span><span class="ra-bar">' + band +
          '<i class="ra-dot" style="left:' + Math.min(100, Math.max(0, t.s)) + '%"></i><i class="ra-l50"></i><i class="ra-l70"></i></span><span class="ra-bt">' + t.t + "</span></li>";
      }).join("");
      html.push('<div class="ra-card"><h3>Topic by topic</h3><p class="small">Reference lines at 50% and 70%, as on the report. No topic has its own pass mark, and these scores cannot be added up to your total.</p><ul class="ra-bars">' + bars + "</ul></div>");

      var pr = list.filter(function (t) { return t.p > 0; }).sort(function (a, b) { return b.p - a.p; });
      if (pr.length) {
        var max = pr[0].p;
        html.push('<div class="ra-card"><h3>Where to spend the next hours</h3><p class="small">Our study-planning rule of thumb, not a CFA Institute calculation: each topic\'s mid-point weight multiplied by its distance below 70%, the practice level CFA Institute suggests aiming for. Heavier, weaker topics come first.</p><ol class="ra-pr">' +
          pr.slice(0, 6).map(function (t) { return '<li><span>' + esc(t.n) + '</span><i style="width:' + Math.round(t.p / max * 100) + '%"></i></li>'; }).join("") + "</ol></div>");
      } else if (res !== "pass") {
        html.push('<div class="ra-card"><h3>Where to spend the next hours</h3><p>Every topic you entered is at or above 70%. With a result close to the line, the gain usually comes from timing, mixed-topic practice and full mocks rather than from one topic.</p></div>');
      }
    }

    /* next steps */
    if (res !== "pass") {
      html.push('<div class="ra-card"><h3>Sitting again</h3><ul><li>You may take each level up to six times, at most twice in a calendar year, and not in windows less than six months apart. The registration system shows the windows open to you.</li>' +
        '<li>CFA Institute suggests aiming for 70% or more on practice problems before the exam.</li>' +
        '<li>Results are not re-marked: retabulations are not available.</li></ul>' +
        '<p><a href="blog-failed-cfa-level-1.html">A 20-week retake plan</a> and <a href="cfa-tutor.html">a 1-to-1 session to read the report together</a>.</p></div>');
    }
    out.innerHTML = html.join("");
    out.hidden = false;
    out.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "start" });
    if (window.fpTrack) window.fpTrack("result_analyse_l" + lv);
  }

  root.querySelectorAll('input[name="lv"]').forEach(function (r) { r.addEventListener("change", rows); });
  document.getElementById("ra-go").addEventListener("click", analyse);
  rows();
})();
