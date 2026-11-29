/* Choose your topics: tapping a topic sends its pages out of the chip and lays them down as cards, grouped
   under the topic, in the order chosen. A page shows once. The choice is kept in this browser (fp-lib-v1). */
(function () {
  var root = document.getElementById("library"), dataEl = document.getElementById("lib-data");
  if (!root || !dataEl) return;
  var D = JSON.parse(dataEl.textContent), KEY = "fp-lib-v1";
  var still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var chips = [].slice.call(root.querySelectorAll(".lib-chip")), mine = root.querySelector(".mine");
  var more = root.querySelector(".lib-more"), reset = root.querySelector(".lib-reset");
  var topicOf = {}; D.topics.forEach(function (t) { topicOf[t.k] = t; });
  var order = [];

  function save() { try { if (order.length) localStorage.setItem(KEY, JSON.stringify(order)); else localStorage.removeItem(KEY); } catch (e) {} }
  function load() { try { return JSON.parse(localStorage.getItem(KEY) || "[]") || []; } catch (e) { return []; } }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function groups() {
    var seen = {}, out = [];
    order.forEach(function (k) {
      var t = topicOf[k]; if (!t) return;
      var s = t.s.filter(function (x) { if (seen[x] || !D.items[x]) return false; seen[x] = 1; return true; });
      out.push({ k: k, l: t.l, s: s });
    });
    return out;
  }
  function card(slug) {
    var it = D.items[slug];
    return '<a class="mcard" href="' + it.s + '.html" data-s="' + it.s + '" style="--c:' + it.c + '">' +
      (it.th ? '<span class="mc-img"><img src="' + it.th + '" alt="" loading="lazy"></span>' : '') +
      '<span class="mc-b"><b>' + esc(it.t) + '</b><span>' + esc(it.d) + '</span></span></a>';
  }
  /* render, then animate any card that was not on screen before from the chip that brought it */
  function render(fromChip) {
    var before = {};
    mine.querySelectorAll(".mcard").forEach(function (c) { before[c.getAttribute("data-s")] = c.getBoundingClientRect(); });
    var gs = groups();
    mine.innerHTML = gs.map(function (g) {
      return '<section class="mine-sec" data-k="' + g.k + '"><h3>' + esc(g.l) + '</h3>' +
        (g.s.length ? '<div class="mine-grid">' + g.s.map(card).join("") + '</div>' : '<p class="mine-none">Every page on this topic is already above.</p>') + '</section>';
    }).join("");
    more.hidden = !order.length; document.body.classList.toggle("has-mine", order.length > 0);
    chips.forEach(function (c) { c.setAttribute("aria-pressed", order.indexOf(c.getAttribute("data-k")) >= 0 ? "true" : "false"); });
    if (still) return;
    var src = fromChip ? fromChip.getBoundingClientRect() : null, n = 0;
    mine.querySelectorAll(".mcard").forEach(function (c) {
      var s = c.getAttribute("data-s"), r1 = c.getBoundingClientRect(), r0 = before[s];
      if (r0) {   /* already there: glide to its new place */
        var dx = r0.left - r1.left, dy = r0.top - r1.top;
        if (dx || dy) c.animate([{ transform: "translate(" + dx + "px," + dy + "px)" }, { transform: "none" }], { duration: 450, easing: "cubic-bezier(.2,.7,.2,1)" });
        return;
      }
      if (!src) return;
      var sx = src.left + src.width / 2 - (r1.left + r1.width / 2), sy = src.top + src.height / 2 - (r1.top + r1.height / 2);
      var rot = (n % 2 ? 1 : -1) * (8 + (n * 5) % 9);
      c.animate([
        { transform: "translate(" + sx + "px," + sy + "px) scale(.12) rotate(" + rot * 3 + "deg)", opacity: 0 },
        { transform: "translate(" + sx * .35 + "px," + (sy * .35 - 40) + "px) scale(.7) rotate(" + rot + "deg)", opacity: 1, offset: .55 },
        { transform: "none", opacity: 1 }
      ], { duration: 900, delay: n * 90, easing: "cubic-bezier(.3,.6,.2,1)", fill: "backwards" });
      n++;
    });
  }
  chips.forEach(function (c) { c.addEventListener("click", function () {
    var k = c.getAttribute("data-k"), i = order.indexOf(k);
    if (i >= 0) order.splice(i, 1); else order.push(k);
    save(); render(i >= 0 ? null : c);
    if (window.fpTrack && i < 0) window.fpTrack("topic_" + k);
  }); });
  reset.addEventListener("click", function () { order = []; save(); render(null); });
  order = load().filter(function (k) { return topicOf[k]; });
  render(null);
})();
