"""'Build your own First Principles': a bookshelf of every guide, and topic choices that pull the matching
pages off the shelf and lay them out as the visitor's own page (library.js does the animation).

Topics are listed in the order Level I students most often need them. A page can sit under several topics;
on the visitor's page it appears once, under the first chosen topic that holds it."""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent

TOPICS = [
    ("l1", "Level I", ["blog-ready-for-cfa-level-1", "cfa-level-1", "blog-level-1-strategy", "cfa-level-1-practice-questions",
                        "blog-cfa-level-1-formula-sheet", "blog-ba-ii-plus-calculator-guide", "blog-cfa-calculator-settings", "blog-study-plan",
                        "blog-cfa-study-order", "blog-hardest-cfa-topics", "blog-ethics", "blog-mock-exams", "blog-exam-day", "cfa-dates-fees",
                        "cfa-pass-rates", "blog-cfa-results-dates", "cfa-result-analyser", "blog-failed-cfa-level-1", "blog-cfa-level-1-job", "prerequisites"]),
    ("start", "Getting started", ["cfa-program", "blog-cfa-requirements", "blog-cfa-any-background", "blog-cfa-for-engineers",
                                  "blog-cfa-level-differences", "blog-cfa-total-cost", "prerequisites"]),
    ("l2", "Level II", ["cfa-level-2", "blog-level-2-item-sets", "blog-cfa-level-2-formula-sheet"]),
    ("l3", "Level III", ["cfa-level-3", "blog-level-3-constructed-response", "blog-level-3-pathways", "blog-level-3-last-month",
                          "blog-cfa-level-3-formula-sheet"]),
    ("cost", "Costs and fees", ["blog-cfa-total-cost", "cfa-dates-fees", "blog-cfa-roi"]),
    ("dates", "Exam dates and results", ["cfa-dates-fees", "blog-cfa-results-dates", "blog-cfa-results", "cfa-result-analyser", "blog-exam-day"]),
    ("pass", "Pass rates and difficulty", ["cfa-pass-rates", "blog-why-cfa-is-hard", "blog-hardest-cfa-topics", "blog-cfa-time-to-pass",
                                           "blog-how-long-cfa"]),
    ("career", "Salaries and careers", ["blog-cfa-salary", "blog-cfa-jobs-salaries", "blog-is-cfa-worth-it", "blog-cfa-roi",
                                        "blog-cfa-level-1-job", "blog-why-cfa-is-prestigious"]),
    ("plan", "Study plan and methods", ["blog-study-plan", "blog-cfa-study-order", "blog-cfa-self-study", "blog-choosing-prep-materials",
                                        "blog-mock-exams", "blog-ethics", "blog-first-principles-method"]),
    ("tools", "Calculator and formulas", ["blog-ba-ii-plus-calculator-guide", "blog-cfa-calculator-settings", "blog-cfa-level-1-formula-sheet",
                                          "blog-cfa-level-2-formula-sheet", "blog-cfa-level-3-formula-sheet"]),
    ("retake", "Failed an exam", ["cfa-result-analyser", "blog-failed-cfa-level-1", "cfa-tutor", "blog-cfa-results", "blog-mock-exams"]),
    ("compare", "CFA or another qualification", ["blog-cfa-vs-frm", "blog-cfa-vs-mba", "blog-cfa-vs-cpa-cfp-acca", "blog-cipm-and-cfa-institute-programs"]),
    ("country", "The CFA in your country", ["cfa-by-country", "cfa-in-us", "cfa-in-uk", "cfa-in-india", "cfa-in-canada", "cfa-in-uae", "cfa-in-germany",
                                             "cfa-in-singapore", "cfa-in-hong-kong", "cfa-in-pakistan", "cfa-in-nigeria", "cfa-in-china", "cfa-in-australia"]),
    ("foundations", "Accounting and economics foundations", ["prerequisites", "course-financial-statement-analysis", "course-economics",
                                                              "cfa-level-1-practice-questions"]),
    ("history", "History of the CFA", ["blog-history-of-cfa", "blog-why-cfa-is-prestigious", "blog-cipm-and-cfa-institute-programs"]),
]

# spine colours by kind of book (muted, no yellow)
SPINE = {"level": "#3D6898", "money": "#2E7468", "exam": "#6B5893", "study": "#8C5448", "country": "#4C6A44", "course": "#2F5C7E", "other": "#566273"}
KIND = {"cfa-level-1": "level", "cfa-level-2": "level", "cfa-level-3": "level", "cfa-program": "level", "blog-cfa-level-differences": "level",
        "blog-cfa-total-cost": "money", "blog-cfa-roi": "money", "blog-cfa-salary": "money", "blog-cfa-jobs-salaries": "money",
        "blog-is-cfa-worth-it": "money", "cfa-dates-fees": "exam", "cfa-pass-rates": "exam", "blog-cfa-results": "exam",
        "blog-cfa-results-dates": "exam", "blog-exam-day": "exam", "blog-mock-exams": "exam", "prerequisites": "course",
        "course-financial-statement-analysis": "course", "course-economics": "course", "cfa-level-1-practice-questions": "course",
        "cfa-tutor": "course", "cfa-result-analyser": "exam"}

EXTRA = [  # pages that are not markdown posts
    {"slug": "cfa-result-analyser", "title": "Analyse your CFA result",
     "summary": "Read the score report the way CFA Institute designed it, then see which topics to study first for the retake."},
    {"slug": "prerequisites", "title": "Prerequisites courses: financial statement analysis and economics",
     "summary": "Two short courses in the accounting and economics that all three levels assume, with a graded quiz after every lesson."},
    {"slug": "course-financial-statement-analysis", "title": "Financial Statement Analysis course",
     "summary": "How the three statements are built, the accounting choices companies make, and the adjustments analysts apply."},
    {"slug": "course-economics", "title": "Economics course",
     "summary": "Markets and elasticity, firms and market structures, output and inflation, money, trade and exchange rates."},
    {"slug": "cfa-level-1-practice-questions", "title": "Level I exam-like questions with worked answers",
     "summary": "One hundred questions in the exam's format, ten for each Level I topic, each with a full explanation."},
]


def _meta(folder):
    out = {}
    for f in sorted((ROOT / "content" / folder).glob("*.md")):
        m = re.match(r"---\n(.*?)\n---\n", f.read_text(encoding="utf-8"), re.S)
        meta = {}
        for line in m.group(1).splitlines():
            k, _, v = line.partition(":")
            meta[k.strip()] = v.strip()
        meta["slug"] = meta.get("slug") or f.stem
        out[meta["slug"]] = meta
    return out


def _short(title):
    t = title.split(":")[0].strip()
    return t if len(t) <= 38 else t[:36].rsplit(" ", 1)[0] + "…"


def _trim(s, n=150):
    s = re.sub(r"\s+", " ", s or "").strip()
    if len(s) <= n:
        return s
    cut = s[:n]
    i = cut.rfind(". ")
    return cut[:i + 1] if i > 60 else cut.rsplit(" ", 1)[0] + "…"


def items():
    meta = {}
    for folder in ("cfa", "blog", "country", "course"):
        meta.update(_meta(folder))
    for e in EXTRA:
        meta[e["slug"]] = e
    order = []
    for _, _, slugs in TOPICS:
        for s in slugs:
            if s not in order:
                order.append(s)
    for s in meta:            # every remaining blog post is on the shelf too
        if s.startswith("blog-") and s not in order:
            order.append(s)
    out = []
    for s in order:
        if s not in meta or not (ROOT / f"{s}.html").exists():
            continue
        m = meta[s]
        alt = {"prerequisites": "prereq-three-statements", "course-financial-statement-analysis": "prereq-three-statements",
               "course-economics": "prereq-price-elasticity", "cfa-level-1-practice-questions": "cfa-level-1", "cfa-result-analyser": "blog-cfa-results"}.get(s, s)
        thumb = f"thumb-{alt}.svg" if (ROOT / f"thumb-{alt}.svg").exists() else ""
        kind = KIND.get(s) or ("country" if s.startswith("cfa-in-") or s == "cfa-by-country" else
                               "study" if s.startswith("blog-") and any(w in s for w in ("study", "strategy", "plan", "order", "self", "materials", "ethics", "method", "item-sets", "constructed", "pathways", "last-month", "formula", "calculator", "ready", "failed")) else "other")
        out.append({"s": s, "t": m["title"], "n": _short(m["title"]), "d": _trim(m.get("summary", "")), "th": thumb, "c": SPINE[kind]})
    return out


def section():
    its = items()
    known = {i["s"] for i in its}
    topics = [{"k": k, "l": label, "s": [s for s in slugs if s in known]} for k, label, slugs in TOPICS]
    chips = "".join(f'<button type="button" class="lib-chip" data-k="{t["k"]}" aria-pressed="false">{html.escape(t["l"])}</button>' for t in topics)
    data = json.dumps({"topics": topics, "items": {i["s"]: i for i in its}}, ensure_ascii=False).replace("</", "<\\/")
    return f"""<section class="lib" id="library" aria-labelledby="lib-h"><div class="wrap">
  <h2 id="lib-h">Choose your topics</h2>
  <p class="sub">Pick what you want to know first. The pages for each topic appear below, and they will still be here next time you visit.</p>
  <div class="lib-chips" role="group" aria-label="Topics">{chips}</div>
  <div class="mine" aria-live="polite"></div>
  <p class="lib-more" hidden><a href="blog.html">Every guide, in the blog</a><button type="button" class="lib-reset">Clear my topics</button></p>
</div></section>
<script type="application/json" id="lib-data">{data}</script>"""
