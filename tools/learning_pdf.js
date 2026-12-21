// Makes pdf/<slug>.pdf for every Continued learning brief, from the built page with the print styles.
// Usage (from the repo root, after `python3 build_site.py`):  node tools/learning_pdf.js
// Starts its own static server, so nothing else needs to run.
const http = require("http"), fs = require("fs"), path = require("path");
const { chromium } = require("playwright");
const ROOT = path.resolve(__dirname, "..");
const TYPES = { ".html": "text/html", ".css": "text/css", ".js": "text/javascript", ".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg", ".woff2": "font/woff2" };
const server = http.createServer((req, res) => {
  const p = path.join(ROOT, decodeURIComponent(req.url.split("?")[0]).replace(/^\/+/, "") || "index.html");
  if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { "Content-Type": TYPES[path.extname(p)] || "application/octet-stream" });
  fs.createReadStream(p).pipe(res);
});
(async () => {
  await new Promise((ok) => server.listen(0, ok));
  const port = server.address().port;
  const slugs = fs.readdirSync(path.join(ROOT, "content", "learning")).filter((f) => f.endsWith(".md"))
    .map((f) => (fs.readFileSync(path.join(ROOT, "content", "learning", f), "utf8").match(/^slug:\s*(\S+)/m) || [])[1]).filter(Boolean);
  fs.mkdirSync(path.join(ROOT, "pdf"), { recursive: true });
  const b = await chromium.launch();
  const page = await b.newPage();
  await page.route(/cloudflareinsights|clarity\.ms|accounts\.google/, (r) => r.abort());
  for (const s of slugs) {
    await page.goto(`http://localhost:${port}/${s}.html`, { waitUntil: "networkidle" });
    await page.evaluate(() => { document.documentElement.classList.remove("consent-open"); document.querySelectorAll(".consent").forEach((e) => e.remove());
      // Links in the PDF must point at the live site, not the local server used to print it.
      document.querySelectorAll("a[href]").forEach((a) => { const u = new URL(a.getAttribute("href"), location.href);
        if (u.hostname === "localhost") a.setAttribute("href", "https://firstprinciples.courses" + u.pathname + u.search + u.hash); }); });
    await page.emulateMedia({ media: "print" });
    await page.pdf({ path: path.join(ROOT, "pdf", `${s}.pdf`), format: "A4", printBackground: true, displayHeaderFooter: true,
      headerTemplate: '<div style="font:8px sans-serif;color:#667;width:100%;padding:0 16mm">First Principles: Continued learning</div>',
      footerTemplate: '<div style="font:8px sans-serif;color:#667;width:100%;padding:0 16mm;display:flex;justify-content:space-between"><span>firstprinciples.courses/continued-learning.html</span><span><span class="pageNumber"></span> of <span class="totalPages"></span></span></div>',
      margin: { top: "18mm", bottom: "18mm", left: "16mm", right: "16mm" } });
    console.log("pdf/" + s + ".pdf");
  }
  await b.close(); server.close();
})();
