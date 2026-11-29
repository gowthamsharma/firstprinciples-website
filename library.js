/* Build your own First Principles: choose topics, and the matching books leave the shelf, fly to the desk
   and open into cards. The choice is remembered in this browser (fp-lib-v1), so the next visit opens on it. */
(function () {
  var root = document.getElementById("library"), dataEl = document.getElementById("lib-data");
  if (!root || !dataEl) return;
  var D = JSON.parse(dataEl.textContent), KEY = "fp-lib-v1";
  var still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var chips = [].slice.call(root.querySelectorAll(".lib-chip")), build = root.querySelector("[data-build]");
  var note = root.querySelector(".lib-note"), reset = root.querySelector(".lib-reset"), mine = root.querySelector(".mine");
  var shelf = root.querySelector(".shelf"), shelfH = root.querySelector(".shelf-h");
  var order = [];                                   /* topics in the order they were picked */
  var topicOf = {}; D.topics.forEach(function (t) { topicOf[t.k] = t; });

  function save(v) { try { if (v) localStorage.setItem(KEY, JSON.stringify(v)); else localStorage.removeItem(KEY); } catch (e) {} }
  function load() { try { return JSON.parse(localStorage.getItem(KEY) || "null"); } catch (e) { return null; } }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }

  function picks() {
    var seen = {}, out = [];
    order.forEach(function (k) {
      var t = topicOf[k]; if (!t) return;
      var s = t.s.filter(function (x) { if (seen[x] || !D.items[x]) return false; seen[x] = 1; return true; });
      if (s.length) out.push({ k: k, l: t.l, s: s });
    });
    return out;
  }
  function count() { return picks().reduce(function (a, g) { return a + g.s.length; }, 0); }
  function refresh() {
    chips.forEach(function (c) { c.setAttribute("aria-pressed", order.indexOf(c.getAttribute("data-k")) >= 0 ? "true" : "false"); });
    build.disabled = !order.length;
    var n = count();
    note.textContent = order.length ? n + (n === 1 ? " page" : " pages") + " will come off the shelf." : "Choose one or more topics.";
  }

  function card(i) {
    var it = D.items[i];
    return '<a class="mcard" href="' + it.s + '.html" data-s="' + it.s + '" style="--c:' + it.c + '">' +
      (it.th ? '<span class="mc-img"><img src="' + it.th + '" alt="" loading="lazy"></span>' : '<span class="mc-img mc-none"></span>') +
      '<span class="mc-b"><b>' + esc(it.t) + '</b><span>' + esc(it.d) + '</span></span></a>';
  }
  function render(groups) {
    mine.innerHTML = '<div class="mine-top"><h3>Your page</h3><p>Pages on ' + groups.map(function (g) { return esc(g.l.charAt(0).toLowerCase() + g.l.slice(1)).replace(/^level /, 'Level ').replace(/^the cfa/, 'the CFA'); }).join(", ").replace(/, ([^,]*)$/, " and $1") +
      ', in the order you chose. The rest of the library is still on the shelf above.</p></div>' +
      groups.map(function (g) { return '<section class="mine-sec"><h4>' + esc(g.l) + '</h4><div class="mine-grid">' + g.s.map(card).join("") + '</div></section>'; }).join("");
    mine.hidden = false;
  }
  function restoreShelf() {
    shelf.querySelectorAll(".book").forEach(function (b) { b.classList.remove("out", "gone"); b.style.visibility = ""; });
    shelfH.textContent = "The library";
  }
  function settle(groups) {
    var chosen = {}; groups.forEach(function (g) { g.s.forEach(function (s) { chosen[s] = 1; }); });
    shelf.querySelectorAll(".book").forEach(function (b) { if (chosen[b.getAttribute("data-s")]) b.classList.add("gone"); });
    shelfH.textContent = "The rest of the library";
    reset.hidden = false; build.textContent = "Rebuild my page"; note.textContent = "Your page is below the shelf.";
    document.body.classList.add("has-mine");
  }

  function fly(groups) {
    var cards = [].slice.call(mine.querySelectorAll(".mcard"));
    if (still) { settle(groups); return; }
    cards.forEach(function (c) { c.classList.add("waiting"); });
    var sx = window.scrollX, sy = window.scrollY, n = 0;
    cards.forEach(function (c, i) {
      var s = c.getAttribute("data-s"), b = shelf.querySelector('.book[data-s="' + s + '"]');
      if (!b) { c.classList.remove("waiting"); return; }
      var r0 = b.getBoundingClientRect(), r1 = c.getBoundingClientRect();
      var g = b.cloneNode(true); g.className = "book ghost"; g.removeAttribute("href");
      g.style.cssText += ";position:absolute;left:" + (r0.left + sx) + "px;top:" + (r0.top + sy) + "px;width:" + r0.width + "px;height:" + r0.height + "px;margin:0;z-index:60";
      document.body.appendChild(g);
      b.classList.add("out");
      var delay = i * 110, dx = r1.left - r0.left, dy = r1.top - r0.top;
      var a = g.animate([
        { transform: "translate(0,0) rotate(0deg)", width: r0.width + "px", height: r0.height + "px", offset: 0 },
        { transform: "translate(-6px,-38px) rotate(-8deg)", width: r0.width + "px", height: r0.height + "px", offset: 0.22 },
        { transform: "translate(" + (dx * .55) + "px," + (dy * .45 - 60) + "px) rotate(" + (i % 2 ? 14 : -12) + "deg)", width: (r0.width + r1.width) / 2 + "px", height: (r0.height + r1.height) / 2 + "px", offset: 0.62 },
        { transform: "translate(" + dx + "px," + dy + "px) rotate(0deg)", width: r1.width + "px", height: r1.height + "px", offset: 1 }
      ], { duration: 1250, delay: delay, easing: "cubic-bezier(.45,.05,.25,1)", fill: "forwards" });
      a.onfinish = function () {
        g.remove(); c.classList.remove("waiting"); c.classList.add("opening");
        if (++n === cards.length) settle(groups);
      };
    });
    /* follow the books down to the desk */
    setTimeout(function () { var t = mine.getBoundingClientRect().top + window.scrollY - 90; window.scrollTo({ top: t, behavior: "smooth" }); }, 700);
  }

  function go(animate) {
    var groups = picks(); if (!groups.length) return;
    restoreShelf(); render(groups); save(order.slice());
    if (animate) {
      var top = shelf.getBoundingClientRect().top + window.scrollY - 120;
      window.scrollTo({ top: top, behavior: still ? "auto" : "smooth" });
      setTimeout(function () { fly(groups); }, still ? 0 : 450);
    } else settle(groups);
  }

  chips.forEach(function (c) { c.addEventListener("click", function () {
    var k = c.getAttribute("data-k"), i = order.indexOf(k);
    if (i >= 0) order.splice(i, 1); else order.push(k);
    refresh();
  }); });
  build.addEventListener("click", function () { go(true); if (window.fpTrack) window.fpTrack("library_build"); });
  reset.addEventListener("click", function () {
    order = []; save(null); mine.hidden = true; mine.innerHTML = ""; restoreShelf(); refresh();
    reset.hidden = true; build.textContent = "Build my page"; document.body.classList.remove("has-mine");
    root.scrollIntoView({ behavior: still ? "auto" : "smooth" });
  });

  var saved = load();
  if (saved && saved.length) { order = saved.filter(function (k) { return topicOf[k]; }); refresh(); go(false); }
  else refresh();
})();
