/* Sign in with Google for the prerequisites courses. The first lessons are open; on later lessons the text stops
   after a few paragraphs (CSS, html:not(.fp-member)) and this script shows Google's sign-in button. After sign-in the
   page opens at once, the sign-in is remembered in this browser (fp-member), and the Google ID token is sent to our
   Apps Script (tools/members_apps_script.gs), which checks it with Google and records the member. */
(function () {
  var C = window.FP_GATE;
  if (!C || !C.id || !C.ep) return;
  var KEY = "fp-member", root = document.documentElement;
  function get() { try { return JSON.parse(localStorage.getItem(KEY) || "null"); } catch (e) { return null; } }
  function put(m) { try { localStorage.setItem(KEY, JSON.stringify(m)); } catch (e) {} }
  function claims(jwt) {
    var b = jwt.split(".")[1].replace(/-/g, "+").replace(/_/g, "/");
    while (b.length % 4) b += "=";
    return JSON.parse(decodeURIComponent(Array.prototype.map.call(atob(b), function (c) { return "%" + ("00" + c.charCodeAt(0).toString(16)).slice(-2); }).join("")));
  }
  function members() {
    var m = get();
    document.querySelectorAll("[data-member]").forEach(function (el) {
      el.hidden = !m;
      var b = el.querySelector("b"); if (b && m) b.textContent = m.e;
    });
  }
  function onCredential(r) {
    var p; try { p = claims(r.credential); } catch (e) { return; }
    var mk = document.getElementById("gate-mkt");
    put({ e: p.email, n: p.given_name || p.name || "", t: Date.now() });
    root.classList.add("fp-member");
    members();
    fetch(C.ep, { method: "POST", keepalive: true, body: JSON.stringify({ credential: r.credential, consent: !!(mk && mk.checked), page: location.pathname.replace(/^\//, "") }) }).catch(function () {});
    if (window.fpTrack) window.fpTrack("member_signin");
    setTimeout(function () { location.reload(); }, 400);   /* show the signed-in header and the whole lesson */
  }
  function button() {
    var host = document.getElementById("gate-btn");
    if (!host || get()) return;
    var s = document.createElement("script");
    s.src = "https://accounts.google.com/gsi/client"; s.async = true;
    s.onload = function () {
      google.accounts.id.initialize({ client_id: C.id, callback: onCredential, auto_select: false, ux_mode: "popup", context: "signin" });
      google.accounts.id.renderButton(host, { theme: "filled_blue", size: "large", shape: "pill", text: "signin_with", logo_alignment: "left" });
    };
    s.onerror = function () { host.textContent = "Google sign-in could not load. Check your connection, or allow accounts.google.com, and reload the page."; };
    document.head.appendChild(s);
  }
  document.addEventListener("click", function (e) {
    if (!e.target.closest || !e.target.closest("[data-signout]")) return;
    try { localStorage.removeItem(KEY); } catch (x) {}
    if (window.google && google.accounts && google.accounts.id) google.accounts.id.disableAutoSelect();
    location.reload();
  });
  members();
  button();
})();
