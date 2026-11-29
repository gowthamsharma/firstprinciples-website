"""
Build the whole First Principles website from content/ into this folder (flat .html files).

    content/cfa/*.md      the CFA Program guide (levels, dates, fees, pass rates)
    content/blog/*.md     study-strategy posts
    content/prereq/*.md   the foundation concepts for all three levels (one page each)

Each .md file starts with a small header between --- lines (title, summary, ...), then Markdown.
In the text, [[figure]] places the page's diagram and [[widget:name]] a hands-on widget.
Run it: open this file in PyCharm and click Run (needs the 'markdown' package: pip install markdown).
"""
import datetime
import html
import json
import pathlib
import re

import markdown

import figures
import calcviz

ROOT = pathlib.Path(__file__).resolve().parent
SITE = "https://firstprinciples.courses"
TODAY = datetime.date.today().isoformat()
NAME, EMAIL = "Gowtham Kumar", "gkinba@gmail.com"
# 1-to-1 retake sessions: Google Apps Script web app (tools/booking_apps_script.gs) that stores requests and emails them.
BOOKING_ENDPOINT = "https://script.google.com/macros/s/AKfycbwquUJALMblqX-KFEehOaV0l7_CEOiJGb3Bnw-H8bFsCSdn79giW_QrqIAAtVNy0GeB4A/exec"
CLARITY_ID = "zf2slpx8uv"  # Microsoft Clarity project ID; loads only after the visitor accepts the banner
CF_BEACON = "a9877ea4bed648d990739f9b34199681"  # Cloudflare Web Analytics token (cookieless); empty = no tracking
CHECKED = "16 November 2026"
DEFAULT_UPDATED = "2026-11-17"   # pages without an `updated:` field were last changed on this date
LASTMOD = {}                     # page -> ISO date, for the sitemap
AUTHOR = {"@type": "Person", "name": NAME, "url": "https://firstprinciples.courses/index.html#about",
          "jobTitle": "Fixed income index management professional, Frankfurt; CFA Level III candidate",
          "alumniOf": "Frankfurt School of Finance & Management"}
PUBLISHER = {"@type": "Organization", "name": "First Principles", "url": "https://firstprinciples.courses/",
             "logo": {"@type": "ImageObject", "url": "https://firstprinciples.courses/logo-512.png", "width": 512, "height": 512}}


def upd(p):
    return p.get("updated") or DEFAULT_UPDATED


def show_date(iso):
    return datetime.date.fromisoformat(iso).strftime("%-d %B %Y")

DISCLAIMER = ("CFA Institute does not endorse, promote, or warrant the accuracy or quality of the products or services offered by "
              "First Principles. CFA® and Chartered Financial Analyst® are registered trademarks owned by CFA Institute.")


BOOKING_FORM = """<section class="bk" id="book" data-endpoint="{endpoint}">
<div class="bk-step"><h3><span>1</span>Pick a time</h3>
<p class="bk-tz">Times are shown in your time zone: <b class="bk-zone"></b>. Sessions run on Saturdays and Sundays.</p>
<div class="bk-months" role="tablist" aria-label="Month"></div>
<div class="bk-days"><p class="bk-note">Loading the open times…</p></div>
<noscript><p class="bk-note">The booking calendar needs JavaScript switched on.</p></noscript></div>
<form class="bk-form" novalidate>
<h3><span>2</span>Tell me about your exam</h3>
<p class="bk-chosen" aria-live="polite">No time chosen yet. Pick one above.</p>
<div class="bk-grid">
<label>Your name<input name="name" autocomplete="name" required maxlength="120"></label>
<label>Email<input name="email" type="email" autocomplete="email" required maxlength="200"></label>
<fieldset><legend>Level you are retaking</legend><label class="bk-r"><input type="radio" name="level" value="I" required> Level I</label><label class="bk-r"><input type="radio" name="level" value="II"> Level II</label></fieldset>
<label>Country<input name="country" autocomplete="country-name" maxlength="80"></label>
<label>Exam window you sat<select name="window" required><option value="">Choose…</option><option>November 2026</option><option>August 2026</option><option>May 2026</option><option>February 2026</option><option>Earlier</option></select></label>
<label>Your result band<select name="result" required><option value="">Choose…</option><option>Band 10 (closest to passing)</option><option>Band 9</option><option>Band 8</option><option>Band 7</option><option>Band 6</option><option>Band 5</option><option>Band 4</option><option>Band 3</option><option>Band 2</option><option>Band 1</option><option>Not sure</option></select></label>
</div>
<label>How did you prepare? <small>Hours studied, materials used, how many mock exams</small><textarea name="prep" rows="4" required maxlength="2000"></textarea></label>
<label>What would you like from the session? <small>Optional</small><textarea name="goals" rows="3" maxlength="2000"></textarea></label>
<label class="bk-hp" aria-hidden="true">Website<input name="website" tabindex="-1" autocomplete="off"></label>
<label class="bk-c"><input type="checkbox" name="ok" required><span>I agree that these details are stored and used to arrange my session (see the <a href="privacy.html#sessions">privacy notice</a>).</span></label>
<p class="bk-err" role="alert"></p>
<button class="btn" type="submit">Send my request</button>
<p class="bk-small">You pay nothing now. Gowtham replies by email within 48 hours to confirm the time and send the €25 payment link (card or PayPal) and the video-call link.</p>
</form>
<div class="bk-done" hidden tabindex="-1"><h3>Request sent</h3><p>Thank you. Your time is held for you. Gowtham will reply to <b class="bk-mail"></b> within 48 hours to confirm it and send the payment and video-call links. If nothing arrives, check your spam folder.</p></div>
</section>"""


RETAKE_BOX = ('<aside class="retake"><p class="rt-k">1-to-1 retake session</p>'
              '<p><b>Didn’t pass Level I or Level II?</b> Book 30 minutes with Gowtham: we read your score report together, '
              'find where the marks went and build your plan for the retake. €25, at a weekend time that suits you.</p>'
              '<a class="btn" href="cfa-tutor.html#book" data-track="retake_box">Choose a time</a></aside>')


def obfuscate(s):
    return "".join(f"&#{ord(ch)};" for ch in s)


def load(folder):
    posts = []
    for f in sorted((ROOT / "content" / folder).glob("*.md")):
        text = f.read_text(encoding="utf-8")
        m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
        meta = {}
        for line in m.group(1).splitlines():
            k, _, v = line.partition(":")
            meta[k.strip()] = v.strip()
        meta["body_md"] = m.group(2)
        meta["slug"] = meta.get("slug") or f.stem
        meta["order"] = float(meta.get("order", 0))
        posts.append(meta)
    return sorted(posts, key=lambda p: p["order"])


THUMB_FALLBACK = {"prereq-depreciation-methods": "dep_methods", "prereq-fifo-lifo-weighted-average": "inventory_cost",
                  "prereq-bonds-effective-interest": "bond_reason", "prereq-price-elasticity": "consumer_surplus",
                  "prereq-money-creation": "money_multiplier"}


def fig_key(p):
    if p.get("figure"):
        return p["figure"]
    m = re.search(r"\[\[fig:(\w+)", p["body_md"])
    return m.group(1) if m else THUMB_FALLBACK.get(p["slug"], "bond_reason")


def make_thumb(p):
    """A 16:9 picture for cards: the page's own diagram, labels removed, on the navy stage."""
    svg = getattr(figures, fig_key(p))()
    w, h = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg).groups())
    inner = re.sub(r"<svg[^>]*>|</svg>", "", svg)
    if len(re.findall(r"<(?:path|rect|circle)", re.sub(r"<text[^>]*>.*?</text>", "", inner, flags=re.S))) > 2:
        inner = re.sub(r"<text[^>]*>.*?</text>", "", inner, flags=re.S)   # a picture: drop its labels
    inner = inner.replace('fill="#000"', 'fill="#1A2532"').replace('stroke="#000"', 'stroke="#1A2532"').replace('stroke="#3A4757"', 'stroke="#556579"')
    inner = re.sub(r' class="[^"]*"| style="[^"]*"', "", inner)
    inner = re.sub(r'stroke-width="([\d.]+)"', lambda m: f'stroke-width="{float(m.group(1)) * 1.9:.1f}"', inner)
    inner = re.sub(r'<rect([^>]*?) fill="none" stroke="(#[0-9A-Fa-f]{6})"', r'<rect\1 fill="\2" fill-opacity=".22" stroke="\2"', inner)
    k = min(560 / w, 290 / h)
    tx, ty = (640 - w * k) / 2, (360 - h * k) / 2 + 6
    grid = "".join(f'<path d="M{x},0 V360" stroke="#ffffff" stroke-opacity=".04"/>' for x in range(40, 640, 40))
    grid += "".join(f'<path d="M0,{y} H640" stroke="#ffffff" stroke-opacity=".04"/>' for y in range(40, 360, 40))
    out = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 360" width="640" height="360">'
           f'<defs><radialGradient id="g" cx="70%" cy="20%" r="90%"><stop offset="0" stop-color="#2A3A4D"/><stop offset="1" stop-color="#1A2532"/></radialGradient></defs>'
           f'<rect width="640" height="360" fill="url(#g)"/>{grid}<g transform="translate({tx:.1f},{ty:.1f}) scale({k:.4f})">{inner}</g></svg>')
    name = f"thumb-{p['slug']}.svg"
    (ROOT / name).write_text(out, encoding="utf-8")
    return name


def _formula_tex(f):
    """Turn the calculator guide's formula shorthand ({num}/{den}, <sub>, <sup>, words) into LaTeX."""
    t = f.strip()
    t = re.sub(r"\{([^{}]+)\}/\{([^{}]+)\}", r"\\dfrac{\1}{\2}", t)
    t = re.sub(r"<sub>(.*?)</sub>", r"_{\1}", t)
    t = re.sub(r"<sup>(.*?)</sup>", r"^{\1}", t)
    t = re.sub(r"√ (\\dfrac\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\})", r"\\sqrt{\1}", t)
    t = re.sub(r"√ (\(.*\))\s*$", r"\\sqrt{\1}", t)
    t = re.sub(r"√ (Σ.*)$", r"\\sqrt{\1}", t)
    t = re.sub(r"(\d),(\d{3})", r"\1{,}\2", t)
    for a, b in (("×", r"\times "), ("÷", r"\div "), ("−", "-"), ("Σ", r"\sum "), ("σ", r"\sigma "), ("x̄", r"\bar{x}"),
                 ("Δ", r"\Delta "), ("…", r"\dots "), ("%", r"\%"), ("ln ", r"\ln "), ("ln(", r"\ln(")):
        t = t.replace(a, b)


    def words(m):
        before = m.string[:m.start()].rstrip()
        after = m.string[m.end():].lstrip()
        pre = "\\ " if before and (before[-1].isdigit() or before[-1] in ")}") else ""
        post = "\\ " if after[:1].isdigit() else ""
        return pre + r"\text{" + m.group(0) + "}" + post
    t = re.sub(r"(?<![\\a-zA-Z{])(?!ln\b|dfrac|sqrt|times|div|sum|sigma|bar|Delta|dots|text)[A-Za-z]{2,}(?: [a-z]{2,}| [0-9]+\b(?= [a-z]))*", words, t)
    return t.replace(r" a \text{month}", r"\text{ a month}")


def _formula_html(f):
    return "\\(" + _formula_tex(f) + "\\)"


def try_box(title, keys, *rest):
    note, extra = "", {}
    for r in rest:
        if re.match(r"^[fvm]=", r):
            extra[r[0]] = r[2:].strip()
        elif r:
            note = r
    note = f'<p class="try-out">{markdown.markdown(note)[3:-4]}</p>' if note else ""
    setup = ""
    if extra.get("f"):
        lines = "".join(f'<div class="fm-l">{_formula_html(x.strip())}</div>' for x in extra["f"].split(";;"))
        setup += f'<div class="try-f"><p class="try-lbl">The formula</p><div class="fm">{lines}</div></div>'
    if extra.get("v"):
        setup += f'<div class="try-v"><p class="try-lbl">The picture</p><div class="stage">{calcviz.visual(extra["v"])}</div></div>'
    mem = ""
    if extra.get("m"):
        cells = "".join(f'<span class="mc"><b>{html.escape(x.split(":", 1)[0].strip())}</b>{html.escape(x.split(":", 1)[1].strip())}</span>' for x in extra["m"].split(";;"))
        mem = f'<div class="try-mem"><p class="try-lbl">What each memory holds</p><div class="mcs">{cells}</div></div>'
    keys_lbl = '<p class="try-lbl">The keys</p>' if setup else ""
    return (f'<div class="try{" rich" if setup else ""}" data-keys="{html.escape(keys, quote=True)}"><div class="try-head"><b>{html.escape(title)}</b>'
            f'<button type="button" class="try-play">Play on the calculator</button></div>{setup}{keys_lbl}<div class="chips" aria-label="Keys: {html.escape(keys)}"></div>{mem}{note}</div>')


def render_md(p):
    md = markdown.Markdown(extensions=["tables", "sane_lists", "attr_list"])
    boxes = []

    def hold(m):
        parts = m.group(1).split("|")
        boxes.append(try_box(*[x.strip() for x in parts]))
        return f"\n\nTRYBOX{len(boxes) - 1}X\n\n"
    src = re.sub(r"\[\[try:(.+?)\]\]", hold, p["body_md"])
    maths = []

    def keep(m):
        maths.append(m.group(0))
        return f"MATHX{len(maths) - 1}X"
    src = _MATH_RE.sub(keep, src)
    body = md.convert(src)
    body = re.sub(r"MATHX(\d+)X", lambda m: html.escape(maths[int(m.group(1))], quote=False), body)
    body = re.sub(r"<p>TRYBOX(\d+)X</p>", lambda m: boxes[int(m.group(1))], body)
    def wraptable(m):
        t = m.group(0)
        cells = [re.sub(r"<[^>]+>|MATHX\d+X", "", c) for c in re.findall(r"<td>(.*?)</td>", t, re.S)]
        wordy = sum(1 for c in cells if len(c.split()) >= 7) >= max(1, len(cells) // 6)
        return '<div class="tablewrap"><table' + (' class="txt"' if wordy else "") + ">" + t[7:] + "</div>"
    body = re.sub(r"<table>.*?</table>", wraptable, body, flags=re.S)

    def figure_html(key, cap):
        return f'<figure class="figure wide"><div class="stage">{getattr(figures, key)()}</div>' + (f"<figcaption>{cap}</figcaption>" if cap else "") + "</figure>"

    body = re.sub(r"<p>\[\[figure\]\]</p>", lambda _: figure_html(p["figure"], p.get("caption", "")) if p.get("figure") else "", body)
    body = re.sub(r"<p>\[\[fig:(\w+)(?:\|(.*?))?\]\]</p>", lambda m: figure_html(m.group(1), m.group(2)), body)
    body = re.sub(r"<p>\[\[widget:(\w+)\]\]</p>", lambda m: f'<div class="widget" data-widget="{m.group(1)}"></div>', body)
    body = re.sub(r"<p>\[\[practice:([\w-]+)\]\]</p>", lambda m: practice_html(m.group(1)), body)
    body = body.replace("<blockquote>\n<p><strong>The one idea.</strong>", '<blockquote class="idea">\n<p><strong>The one idea.</strong>')
    body = body.replace("<p>[[studymode]]</p>", f'<div class="fs-tools" data-fs="{p["slug"]}"></div>')
    body = body.replace("<p>[[book]]</p>", '<p class="book"><a class="btn" href="#book" data-track="tutor_cta">Choose a time</a><span>30 minutes · €25 · Levels I and II · weekend slots up to six months ahead</span></p>')
    body = body.replace("<p>[[retake]]</p>", RETAKE_BOX)
    body = body.replace("<p>[[booking]]</p>", BOOKING_FORM.replace("{endpoint}", BOOKING_ENDPOINT))
    body = body.replace("<p>[[waitlist]]</p>", f'<p class="waitlist"><a class="btn" href="mailto:{obfuscate(EMAIL)}?subject=First%20Principles%20course%20waitlist" data-track="waitlist_click">Email me when it opens</a><span>One email when the course opens. No newsletter, no sharing your address.</span></p>')
    return body


def words(p):
    return len(re.sub(r"<[^>]+>", " ", p["body_md"]).split())


def minutes(p):
    return max(2, round(words(p) / 200))


# ---- header menu: (label, hub page, columns); each column is (heading, [(text, href, note)])
MENU = [
    ("Most searched", "most-searched.html", [
        ("Flagship guides", [("BA II Plus calculator guide", "blog-ba-ii-plus-calculator-guide.html", "Every function, on a live calculator"),
                             ("CFA salary by country", "blog-cfa-salary.html", "What charterholders earn in 19 countries"),
                             ("CFA jobs and salaries", "blog-cfa-jobs-salaries.html", "10 career paths, with bonuses"),
                             ("Is the CFA worth the money?", "blog-cfa-roi.html", "Cost against pay, by country"),
                             ("How long it takes to pass", "blog-cfa-time-to-pass.html", "A model of 100,000 candidates")]),
        ("Before you start", [("Are you ready for Level I?", "blog-ready-for-cfa-level-1.html", "A 2-minute self-check"),
                              ("CFA for engineers", "blog-cfa-for-engineers.html", ""), ("CFA from any background", "blog-cfa-any-background.html", ""),
                              ("How Level I helps your job", "blog-cfa-level-1-job.html", ""), ("CIPM and other CFA Institute programs", "blog-cipm-and-cfa-institute-programs.html", "")]),
        ("CFA Program guide", [("The CFA Program explained", "cfa-program.html", ""), ("2027 exam dates and fees", "cfa-dates-fees.html", ""),
                               ("Pass rates", "cfa-pass-rates.html", ""), ("Requirements and eligibility", "blog-cfa-requirements.html", ""),
                               ("Total cost", "blog-cfa-total-cost.html", ""), ("Most challenging topics", "blog-hardest-cfa-topics.html", "")]),
        ("CFA in your country", [("United States", "cfa-in-us.html", ""), ("United Kingdom", "cfa-in-uk.html", ""), ("India", "cfa-in-india.html", ""),
                                 ("Canada", "cfa-in-canada.html", ""), ("UAE", "cfa-in-uae.html", ""), ("Germany", "cfa-in-germany.html", ""),
                                 ("All 12 countries", "cfa-by-country.html", "")]),
        ("Big questions", [("Is the CFA worth it?", "blog-is-cfa-worth-it.html", ""), ("Why the CFA is hard", "blog-why-cfa-is-hard.html", ""),
                           ("Results: when and how", "blog-cfa-results.html", ""), ("Results dates by level", "blog-cfa-results-dates.html", ""), ("CFA vs FRM", "blog-cfa-vs-frm.html", ""),
                           ("CFA vs MBA", "blog-cfa-vs-mba.html", ""), ("CFA vs CPA, CFP, ACCA, CA", "blog-cfa-vs-cpa-cfp-acca.html", "")])]),
    ("Levels", "cfa-program.html", [
        ("Level I", [("Level I: format and topics", "cfa-level-1.html", ""), ("Level I strategy", "blog-level-1-strategy.html", ""),
                     ("Level I practice questions", "cfa-level-1-practice-questions.html", ""), ("Level I formula sheet", "blog-cfa-level-1-formula-sheet.html", ""),
                     ("Level I course", "cfa-level-1-course.html", "")]),
        ("Level II", [("Level II: format and topics", "cfa-level-2.html", ""), ("Item sets (vignettes)", "blog-level-2-item-sets.html", ""),
                      ("Level II formula sheet", "blog-cfa-level-2-formula-sheet.html", "")]),
        ("Level III", [("Level III: format and topics", "cfa-level-3.html", ""), ("Written (constructed response) answers", "blog-level-3-constructed-response.html", ""),
                       ("Choosing your pathway", "blog-level-3-pathways.html", ""), ("The last month before the exam", "blog-level-3-last-month.html", ""),
                       ("Level III formula sheet", "blog-cfa-level-3-formula-sheet.html", "")]),
        ("All three levels", [("How the levels differ", "blog-cfa-level-differences.html", ""), ("Pass rates by level", "cfa-pass-rates.html", ""),
                              ("Exam dates 2027 and fees", "cfa-dates-fees.html", ""), ("Results dates", "blog-cfa-results-dates.html", "")])]),
    ("How to prepare", "how-to-prepare.html", [
        ("Start here", [("Are you ready? Self-check", "blog-ready-for-cfa-level-1.html", ""), ("Build your study plan", "blog-study-plan.html", ""),
                        ("Best order to study topics", "blog-cfa-study-order.html", ""), ("Free study planner (Excel)", "free-resources.html#planner", ""),
                        ("Self-study without coaching", "blog-cfa-self-study.html", ""), ("Choosing prep materials", "blog-choosing-prep-materials.html", "")]),
        ("Level I", [("How to pass Level I", "blog-level-1-strategy.html", ""), ("100 practice questions", "cfa-level-1-practice-questions.html", ""),
                     ("Formula sheet", "blog-cfa-level-1-formula-sheet.html", ""), ("Calculator guide", "blog-ba-ii-plus-calculator-guide.html", ""),
                     ("Failed Level I? What next", "blog-failed-cfa-level-1.html", ""),
                     ("1-to-1 retake session", "cfa-tutor.html", "30 minutes on your score report and retake plan")]),
        ("Level II", [("How to pass Level II", "blog-level-2-item-sets.html", ""), ("Formula sheet", "blog-cfa-level-2-formula-sheet.html", ""), ("Prerequisites for valuation", "prerequisites.html", "")]),
        ("Level III", [("How to pass Level III", "blog-level-3-constructed-response.html", ""), ("Pick your pathway", "blog-level-3-pathways.html", ""),
                       ("The last four weeks", "blog-level-3-last-month.html", ""), ("Formula sheet", "blog-cfa-level-3-formula-sheet.html", "")]),
        ("Every level", [("Most challenging topics", "blog-hardest-cfa-topics.html", ""), ("Ethics", "blog-ethics.html", ""), ("Mock exams", "blog-mock-exams.html", ""), ("Exam day", "blog-exam-day.html", ""),
                         ("The first-principles method", "blog-first-principles-method.html", "")])]),
    ("Prerequisites", "prerequisites.html", None),       # filled from the concepts at build time
    ("Free resources", "free-resources.html", [
        ("Tools", [("Study planner (Excel)", "free-resources.html#planner", "Plan, track hours, keep your streak"),
                   ("BA II Plus calculator online", "blog-ba-ii-plus-calculator-guide.html", "Press every key in your browser"),
                   ("Formula sheets: Level I, II, III", "blog-cfa-level-1-formula-sheet.html", "Every formula by topic, for all three levels"),
                   ("Level I readiness self-check", "blog-ready-for-cfa-level-1.html", "Ten questions, instant advice"),
                   ("Level I practice questions", "cfa-level-1-practice-questions.html", "100 questions with worked answers")]),
        ("Learn", [("Prerequisites course", "prerequisites.html", "50 graded lessons, with your progress saved"),
                   ("The CFA course", "cfa-course.html", "Video lessons, opening 2027"), ("1-to-1 retake session", "cfa-tutor.html", "For Level I and II retakers · 30 minutes"), ("CFA in your country", "cfa-by-country.html", ""),
                   ("Study blog", "blog.html", "")])]),
    ("Blog", "blog.html", []),
    ("1-to-1 sessions", "cfa-tutor.html", []),
]
MENU_HTML = ""


# feature tiles on the right of each menu panel: (title, text, link)
PROMOS = {
    "Most searched": [("A BA II Plus in your browser", "Press every key, or watch worked exam examples play out with the formula behind each one.", "blog-ba-ii-plus-calculator-guide.html"),
                      ("What a CFA earns, worldwide", "Base pay and bonuses in 19 countries, and the ten jobs charterholders do.", "blog-cfa-salary.html"),
                      ("1-to-1 retake session", "Didn't pass Level I or II? 30 minutes on your score report and a plan for the retake.", "cfa-tutor.html")],
    "Levels": [("100 Level I practice questions", "Ten per topic, in the exam's format, each with a worked answer.", "cfa-level-1-practice-questions.html"),
               ("Ready for Level I?", "Ten honest questions and a plan for the gaps, in two minutes.", "blog-ready-for-cfa-level-1.html")],
    "How to prepare": [("Free study planner", "An Excel planner that builds your weekly plan and keeps your streak.", "free-resources.html#planner"),
                       ("1-to-1 retake session", "Failed Level I or II? 30 minutes on your score report and a plan for the retake.", "cfa-tutor.html")],
    "Prerequisites": [("50 concepts, all free", "Accounting and economics from the ground up, each with an animated diagram.", "prerequisites.html"),
                      ("Start with the three statements", "How the balance sheet, income statement and cash flow fit together.", "prereq-three-statements.html")],
    "Free resources": [("Free study planner", "Plan your hours, track every session, protect your streak.", "free-resources.html#planner"),
                       ("Online BA II Plus", "A working calculator with every worksheet, free in your browser.", "blog-ba-ii-plus-calculator-guide.html")],
}


def menu_html(active):
    """The header menu. Desktop: a full-width panel opens on hover or keyboard focus, with link columns
    on the left and two feature tiles on the right. Phones: a drawer with tap-to-open sections."""
    out = ""
    for i, (label, hub, cols) in enumerate(MENU):
        links = [h for _, items in (cols or []) for _, h, _ in items]
        cur = ' aria-current="page"' if (active == hub or active in links) else ""
        if not cols:
            hl = " hl" if hub == "cfa-tutor.html" else ""
            out += f'<div class="mi{hl}"><a class="ml" href="{hub}"{cur}>{label}</a></div>'
            continue
        body = "".join(f'<div class="mc"><p class="mh">{head}</p><ul>' + "".join(f'<li><a href="{h}">{t}</a></li>' for t, h, _ in items) + "</ul></div>"
                       for head, items in cols)
        tiles = "".join(f'<a class="mt mt{k}" href="{h}"><b>{t}</b><span>{x}</span><i aria-hidden="true"></i></a>'
                        for k, (t, x, h) in enumerate(PROMOS.get(label, [])))
        out += (f'<div class="mi has"><a class="ml" href="{hub}"{cur} aria-haspopup="true">{label}</a>'
                f'<button type="button" class="mx" aria-expanded="false" aria-label="Show {label} links"></button>'
                f'<div class="mega"><div class="wrap"><div class="mleft"><a class="mhome" href="{hub}">{label} home</a>'
                f'<div class="mcols">{body}</div></div>' + (f'<div class="mtiles">{tiles}</div>' if tiles else "") + '</div></div></div>')
    return out



# ---- math: LaTeX between \( \) (inline) or \[ \] (display), rendered to HTML at build time with KaTeX
#      (npm install; node render_math.js). Without node/KaTeX the page falls back to KaTeX in the browser.
KATEX_VER = "0.16.11"
_MATH_CACHE = {}
_MATH_RE = re.compile(r"\\\[(.+?)\\\]|\\\((.+?)\\\)", re.S)
_MATH_OK = None


def _render_math(items):
    global _MATH_OK
    import subprocess
    todo = [k for k in dict.fromkeys(items) if k not in _MATH_CACHE]
    if todo and _MATH_OK is not False:
        try:
            r = subprocess.run(["node", str(ROOT / "render_math.js")], input=json.dumps([[t, d] for t, d in todo]),
                               capture_output=True, text=True, cwd=ROOT, timeout=120, check=True)
            if r.stderr.strip():
                print(r.stderr.strip())
            for k, h in zip(todo, json.loads(r.stdout)):
                _MATH_CACHE[k] = h
            _MATH_OK = True
        except Exception as e:  # no node or no katex: render in the browser instead
            if _MATH_OK is None:
                print("math: build-time rendering unavailable (", e.__class__.__name__, ") - using KaTeX in the browser")
            _MATH_OK = False
    return all(k in _MATH_CACHE for k in items)



# ---- automatic typesetting of worked arithmetic in page text, e.g. "(200 − 20) × 0.75 = 135"
_NUM = r"(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?%?"
_TOK = _NUM + r"|[×÷/^=≈+−]|[()\[\]]|√|²|³|½"
_ARITH_RE = re.compile(r"(?<![\w.,/$£€¥₹^])(?:" + _TOK + r")(?:\s?(?:" + _TOK + r"))*")


def _balance(s):
    """Trim unmatched brackets at the ends of a detected run."""
    for o, c in (("(", ")"), ("[", "]")):
        while s.count(o) > s.count(c) and s.startswith(o):
            s = s[1:].lstrip()
        while s.count(c) > s.count(o) and s.endswith(c):
            s = s[:-1].rstrip()
    return s


def _arith_tex(t):
    t = t.strip()
    t = re.sub(r"(\d),(\d{3})", r"\1{,}\2", t)
    t = re.sub(r"\^\(([^()]+)\)", r"^{\1}", t)
    t = re.sub(r"\^(?!\{)([−-]?[\d.,]+)", r"^{\1}", t)
    t = t.replace("²", "^{2}").replace("³", "^{3}").replace("½", r"\tfrac{1}{2}")
    t = re.sub(r"√\s?(\([^()]*\)|\[[^\[\]]*\]|[\d.]+)", lambda m: r"\sqrt{" + m.group(1).strip("()[]") + "}", t)
    for a, b in (("×", r"\times "), ("÷", r"\div "), ("−", "-"), ("≈", r"\approx "), ("%", r"\%")):
        t = t.replace(a, b)
    return t


def auto_math(fragment):
    """Wrap worked arithmetic in text nodes (outside tags, links, code, svg, scripts and buttons) in \\( \\)."""
    skip = re.compile(r"(<(script|style|svg|a|code|pre|textarea|title|button)\b.*?</\2>|<[^>]+>)", re.S)
    out, pos = [], 0
    for m in skip.finditer(fragment):
        out.append(_auto_text(fragment[pos:m.start()]))
        out.append(m.group(0))
        pos = m.end()
    out.append(_auto_text(fragment[pos:]))
    return "".join(out)


def _auto_text(text):
    if not text.strip() or ("\\(" in text) or ("\\[" in text):
        return text

    def sub(m):
        raw = m.group(0)
        core = _balance(raw.strip())
        core = core.rstrip(" =+−×÷/^").lstrip(" =×÷/^")
        core = _balance(core)
        if core.count("(") != core.count(")") or core.count("[") != core.count("]"):
            return raw
        nums = re.findall(_NUM, core)
        if len(nums) < 2 and not re.search(r"[√²³]", core):
            return raw
        if not re.search(r"[×÷^=≈²³√]|[\d)\]]\s?[+−/]\s?[(\[√]?\d", core):
            return raw
        i = raw.index(core)
        return raw[:i] + "\\(" + _arith_tex(core) + "\\)" + raw[i + len(core):]
    return _ARITH_RE.sub(sub, text)

def mathify(out):
    """Render every \\(..\\) and \\[..\\] outside <script>/<style>; add the KaTeX stylesheet if the page has math."""
    if "<main" in out:
        a = out.index("<main")
        b = out.index("</main>", a) if "</main>" in out[a:] else len(out)
        out = out[:a] + auto_math(out[a:b]) + out[b:]
    parts = re.split(r"(<script\b.*?</script>|<style\b.*?</style>)", out, flags=re.S)
    found = []
    for i in range(0, len(parts), 2):
        for m in _MATH_RE.finditer(parts[i]):
            tex = html.unescape(m.group(1) if m.group(1) is not None else m.group(2))
            found.append((tex.strip(), m.group(1) is not None))
    if not found:
        return out
    css = f'<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@{KATEX_VER}/dist/katex.min.css" crossorigin="anonymous">'
    if _render_math(found):
        def sub(m):
            tex = html.unescape(m.group(1) if m.group(1) is not None else m.group(2)).strip()
            return _MATH_CACHE[(tex, m.group(1) is not None)]
        for i in range(0, len(parts), 2):
            parts[i] = _MATH_RE.sub(sub, parts[i])
        out = "".join(parts)
        return out.replace("</head>", css + "\n</head>", 1)
    js = (f'<script defer src="https://cdn.jsdelivr.net/npm/katex@{KATEX_VER}/dist/katex.min.js" crossorigin="anonymous"></script>'
          f'<script defer src="https://cdn.jsdelivr.net/npm/katex@{KATEX_VER}/dist/contrib/auto-render.min.js" crossorigin="anonymous" '
          'onload="renderMathInElement(document.body,{delimiters:[{left:\'\\\\[\',right:\'\\\\]\',display:true},{left:\'\\\\(\',right:\'\\\\)\',display:false}]})"></script>')
    return out.replace("</head>", css + js + "\n</head>", 1)


def page(path, title, desc, main, active="", extra_head="", image="intro-poster.jpg"):
    beacon = (f"\n<script type=\"module\" src=\"https://static.cloudflareinsights.com/beacon.min.js\" data-cf-beacon='{{\"token\": \"{CF_BEACON}\"}}'></script>") if CF_BEACON else ""
    nav = menu_html(active)
    OBF = obfuscate(EMAIL)
    if og_photo(path[:-5]) and image == "intro-poster.jpg":
        image = f"img/{og_photo(path[:-5])}.jpg"
    pk = photo_key(path[:-5])
    if pk and '<section class="pagehead">' in main:
        main = main.replace('<section class="pagehead">', f'<section class="pagehead photo"{photo_style(pk)}>', 1)
        image = f"img/{pk}.jpg"
    canon = SITE + "/" + ("" if path == "index.html" else path)
    out = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="theme-color" content="#12233B">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="website"><meta property="og:url" content="{canon}">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}">
<meta property="og:image" content="{SITE}/{image}">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;0,6..72,600;1,6..72,400&amp;family=Public+Sans:ital,wght@0,400;0,500;0,600;0,700;1,400&amp;display=swap">
<link rel="stylesheet" href="style.css?v=17">
{extra_head}
{('<meta name="fp-clarity" content="' + CLARITY_ID + '">') if CLARITY_ID else ""}
</head>
<body>
<header class="top"><div class="wrap">
  <a class="brand" href="index.html"><img src="logo.svg?v=8" alt="First Principles" width="160" height="70"></a>
  <button type="button" class="burger" aria-expanded="false" aria-controls="mainnav" aria-label="Menu"><span></span></button>
  <nav aria-label="Main" id="mainnav">{nav}</nav>
  <a class="btn outline" href="prerequisites.html">Start learning</a>
</div></header>
{main}
<footer class="foot">
<div class="wrap flogo"><img src="logo.svg?v=8" alt="First Principles" width="160" height="70"></div>
<div class="wrap fcols">
  <div><p class="fh">Learn</p><a href="prerequisites.html">Prerequisite concepts</a><a href="cfa-level-1.html">CFA Level I</a><a href="cfa-level-2.html">CFA Level II</a><a href="cfa-level-3.html">CFA Level III</a><a href="cfa-level-1-practice-questions.html">Level I practice questions</a><a href="cfa-course.html">The CFA course</a></div>
  <div><p class="fh">Most searched</p><a href="blog-ba-ii-plus-calculator-guide.html">BA II Plus calculator guide</a><a href="blog-cfa-salary.html">CFA salary by country</a><a href="blog-cfa-jobs-salaries.html">CFA jobs and salaries</a><a href="blog-cfa-roi.html">Is the CFA worth the money?</a><a href="cfa-dates-fees.html">2027 exam dates and fees</a><a href="cfa-by-country.html">CFA by country</a></div>
  <div><p class="fh">Prepare</p><a href="how-to-prepare.html">How to prepare</a><a href="free-resources.html#planner">Free study planner (Excel)</a><a href="blog-cfa-study-order.html">Best order to study topics</a><a href="blog-mock-exams.html">Mock exams</a><a href="blog-exam-day.html">Exam day</a><a href="cfa-tutor.html">1-to-1 retake session</a></div>
  <div><p class="fh">First Principles</p><a href="index.html#about">About</a><a href="mailto:{OBF}">Contact by email</a><a href="blog.html">Study blog</a><a href="free-resources.html">Free resources</a><a href="photo-credits.html">Photo credits</a></div>
</div>
<div class="fbar"><div class="wrap">
  <p>{DISCLAIMER}</p>
  <p>Exam facts on this site were checked against CFA Institute's published pages on {CHECKED}. Dates, fees and policies change: always confirm on cfainstitute.org before you register. Explanations are original and are not taken from the CFA Program curriculum.</p>
  <p class="legal"><span>© 2026 {NAME}. Set in Newsreader and Public Sans (SIL Open Font License).</span><a href="privacy.html">Privacy</a><a href="#" data-consent-open>Cookie settings</a><a href="photo-credits.html">Photo credits</a><a href="sitemap.xml">Sitemap</a></p>
</div></div>
</footer>
<script src="site.js?v=17" defer></script>{beacon}
</body>
</html>
"""
    out = mathify(out)
    (ROOT / path).write_text(out, encoding="utf-8")
    return path


def faq_pairs(p):
    m = re.search(r"\n## Questions people ask\n(.*?)(?=\n## |\Z)", p["body_md"], re.S)
    if not m:
        return []
    return [(q.strip(), re.sub(r"\s+", " ", a).strip()) for q, a in re.findall(r"### (.+?)\n\n(.+?)(?=\n### |\Z)", m.group(1), re.S)]


def tags(p):
    return [t.strip() for t in p.get("tags", "").split(",") if t.strip()]


def jsonld(p, url, crumbs=None):
    out = ""
    faq = faq_pairs(p)
    if faq:
        out += '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"[*_]", "", a)}} for q, a in faq]}) + "</script>"
    k = photo_key(p["slug"], p)
    data = {"@context": "https://schema.org", "@type": "Article", "headline": p["title"][:110], "description": p.get("summary", ""),
            "image": f"{SITE}/img/{k}.jpg" if k else f"{SITE}/hero-poster.jpg",
            "author": AUTHOR, "datePublished": p.get("published", "2026-11-16" if upd(p) <= DEFAULT_UPDATED else upd(p)), "dateModified": upd(p),
            "mainEntityOfPage": url, "publisher": PUBLISHER, "keywords": ", ".join(tags(p))}
    out += f'<script type="application/ld+json">{json.dumps(data)}</script>'
    if crumbs:
        items = [{"@type": "ListItem", "position": i + 1, "name": n, "item": f"{SITE}/{h}"} for i, (n, h) in enumerate(crumbs)]
        out += '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}) + "</script>"
    return out


def slugify(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


PHOTOS = json.loads((ROOT / "photos.json").read_text(encoding="utf-8")) if (ROOT / "photos.json").exists() else {}
PAGE_PHOTO = {}  # slug -> photo key, filled from photos.json "pages"
for _k, _v in PHOTOS.items():
    for _slug in _v.get("pages", []):
        PAGE_PHOTO[_slug] = _k


SHOW_PHOTOS = False   # Nov 2026: no decorative photographs on pages; images carry information (our own diagrams)


def og_photo(slug, p=None):
    """The photograph kept only as the social-share preview image (link cards on LinkedIn, WhatsApp...)."""
    k = (p or {}).get("photo") or PAGE_PHOTO.get(slug)
    return k if k in PHOTOS else None


def photo_key(slug, p=None):
    return og_photo(slug, p) if SHOW_PHOTOS else None


def photo_style(key):
    return f' style="--ph:url(img/{key}.jpg);--pp:{PHOTOS[key].get("pos", "center 40%")}"' if key else ""


def credit(key):
    c = PHOTOS[key]
    return f'Photo: {html.escape(c["artist"] or "Unknown")}, <a href="{c["licurl"] or c["page"]}" rel="license noopener">{c["lic"]}</a>, <a href="{c["page"]}" rel="noopener">Wikimedia Commons</a>'


def card(p, chip, foot, feat=False):
    k = photo_key(p["slug"], p)
    src = f"img/{k}-s.jpg" if k else f'thumb-{p["slug"]}.svg'
    return (f'<a class="card{" feat" if feat else ""}{" photo" if k else ""}" href="{p["slug"]}.html">'
            f'<span class="thumb"><img src="{src}" alt="" loading="lazy" width="640" height="360"><span class="chip">{chip}</span></span>'
            f'<span class="cb"><span class="cm">{minutes(p)} min read</span><h4>{p["title"]}</h4><p>{p.get("summary", "")}</p><span class="cf">{foot}<em>By {NAME}</em></span></span></a>')


PROMO = {
    "default": ("Free CFA study planner", "An Excel planner that builds your weekly plan, tracks every topic and keeps your streak.", "free-resources.html#planner", "Get the planner"),
    "prereq": ("50 prerequisite concepts, free", "Financial statements and economics, rebuilt from the basics, each with its own animated diagram.", "prerequisites.html", "Start reading"),
    "retake": ("Failed Level I or II? Talk it through 1-to-1", "A 30-minute video session on your score report: where the marks went, what to change, and a week-by-week plan to your retake. €25, weekend times.", "cfa-tutor.html", "Choose a time"),
    "calc": ("A BA II Plus in your browser", "Press every key, or watch worked exam examples play out, each with its formula and a picture.", "blog-ba-ii-plus-calculator-guide.html", "Open the calculator"),
}


import quiz_bank, random as _random


def quiz_items(slug):
    out = []
    for i, item in enumerate(quiz_bank.Q[slug]):
        if len(item) == 3:                       # new format: (question, [correct, wrong, wrong], explanation)
            q, opts, x = item; c = 0
        else:
            q, opts, c, x = item
        order = list(range(len(opts)))
        _random.Random(f"{slug}-{i}").shuffle(order)
        out.append((q, [opts[k] for k in order], order.index(c), x))
    return out


def quiz_html(p, total):
    lis = ""
    for q, opts, c, x in quiz_items(p["slug"]):
        btns = "".join(f'<button type="button" data-v="{j}"><b>{"ABCD"[j]}</b>{html.escape(o)}</button>' for j, o in enumerate(opts))
        lis += f'<li data-c="{c}" data-x="{html.escape(x)}"><p>{html.escape(q)}</p><div class="lq-o">{btns}</div><p class="lq-e" hidden></p></li>'
    return (f'<section class="lq" id="quiz" data-lesson="{p["slug"]}" data-n="{p["n"]}" data-total="{total}">'
            f'<p class="lq-k">Lesson {p["n"]} of {total} &nbsp;·&nbsp; {p["module"]}</p><h2>Check your understanding</h2>'
            f'<p class="lq-sub">{len(quiz_bank.Q[p["slug"]])} exam-style questions. Get {-(-len(quiz_bank.Q[p["slug"]]) * 3 // 5)} or more right to complete the lesson; work them on paper first. Your best score is saved in this browser and counts towards your <a href="prerequisites.html">course grade</a>.</p>'
            f'<ol>{lis}</ol><div class="lq-r" aria-live="polite"></div></section>')


import practice_bank


def practice_items(key):
    out = []
    for i, (q, opts, x) in enumerate(practice_bank.TOPICS[key]):
        order = list(range(3))
        _random.Random(f"practice-{key}-{i}").shuffle(order)
        out.append((q, [opts[k] for k in order], order.index(0), x))
    return out


def rich(text):
    """Practice-question text: blank line = new paragraph, lines starting with | = table rows."""
    out = []
    for block in text.split("\n\n"):
        rows = []
        def flush_rows():
            if not rows:
                return
            cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
            head = len(cells) > 1 and not re.match(r"^[\d+\u2212\-$\u20ac\u00a3\u00a5\u20b9(]", cells[0][1] if len(cells[0]) > 1 else "0")
            t = '<div class="pq-t"><table>'
            for i, r in enumerate(cells):
                tag = "th" if head and i == 0 else "td"
                t += "<tr>" + "".join(f"<{tag}>{html.escape(c)}</{tag}>" for c in r) + "</tr>"
            out.append(t + "</table></div>")
            rows.clear()
        for line in block.split("\n"):
            if line.lstrip().startswith("|"):
                rows.append(line)
            else:
                flush_rows()
                if line.strip():
                    out.append("<p>" + html.escape(line.strip()) + "</p>")
        flush_rows()
    return "".join(out)


def practice_html(key):
    items = practice_items(key)
    lis = ""
    for i, (q, opts, c, x) in enumerate(items):
        btns = "".join(f'<button type="button" data-v="{j}"><b>{"ABC"[j]}</b>{html.escape(o)}</button>' for j, o in enumerate(opts))
        lis += (f'<li data-c="{c}"><div class="pq-q">{rich(q)}</div><div class="lq-o">{btns}</div>'
                f'<div class="pq-e" hidden><p class="pq-a"><b>Answer: {"ABC"[c]}.</b></p>{rich(x)}</div></li>')
    return (f'<section class="pq" id="questions" data-key="{key}"><div class="pq-head"><p class="pq-k">{len(items)} questions · Level I format · about 15 to 20 minutes</p>'
            f'<p class="pq-score" aria-live="polite">Choose an answer to see the explanation.</p></div><ol>{lis}</ol>'
            f'<p class="pq-foot"><button type="button" class="btn line pq-reset">Clear my answers</button></p></section>')


def practice_ld(key, p):
    """schema.org Quiz markup (Google's practice-problems format)."""
    name, weight, scope = practice_bank.META[key]
    parts = []
    for q, opts, c, x in practice_items(key):
        ans = [{"@type": "Answer", "position": j, "encodingFormat": "text/html", "text": o} for j, o in enumerate(opts)]
        acc = dict(ans[c]); acc["answerExplanation"] = {"@type": "Comment", "text": rich(x), "encodingFormat": "text/html"}
        parts.append({"@type": "Question", "eduQuestionType": "Multiple choice", "learningResourceType": "Practice problem", "name": q[:90],
                      "text": rich(q), "encodingFormat": "text/html", "suggestedAnswer": [a for j, a in enumerate(ans) if j != c], "acceptedAnswer": acc})
    d = {"@context": "https://schema.org", "@type": "Quiz", "name": p["title"], "about": {"@type": "Thing", "name": name},
         "educationalLevel": "CFA Program Level I", "assesses": scope, "hasPart": parts,
         "educationalAlignment": [{"@type": "AlignmentObject", "alignmentType": "educationalSubject", "targetName": name}]}
    return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False).replace("</", "<\\/") + "</script>"


def course_ld(p):
    lvl = p.get("course", "all")
    d = {"@context": "https://schema.org", "@type": "Course", "name": p["title"].split(":")[0], "description": p.get("summary", ""),
         "url": f"{SITE}/{p['slug']}.html", "inLanguage": "en", "provider": PUBLISHER, "author": AUTHOR,
         "educationalLevel": {"1": "CFA Program Level I", "2": "CFA Program Level II", "3": "CFA Program Level III"}.get(lvl, "CFA Program Levels I to III"),
         "teaches": ", ".join(tags(p)[:6]), "isAccessibleForFree": False,
         "hasCourseInstance": [{"@type": "CourseInstance", "courseMode": "Online", "courseWorkload": "PT300H",
                                 "startDate": "2027", "instructor": AUTHOR}]}
    return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script>"


def service_ld(p):
    d = {"@context": "https://schema.org", "@type": "Service", "name": "1-to-1 CFA retake session",
         "serviceType": "CFA exam tutoring", "description": p.get("summary", ""), "url": f"{SITE}/{p['slug']}.html",
         "provider": AUTHOR, "areaServed": "Worldwide", "availableChannel": {"@type": "ServiceChannel", "serviceUrl": f"{SITE}/{p['slug']}.html"},
         "offers": {"@type": "Offer", "price": "25", "priceCurrency": "EUR", "description": "30-minute video session"}}
    return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script>"


def promo(kind):
    return ""  # Nov 2026: no promotional boxes at the end of articles
    t, x, h, b = PROMO[kind]
    return (f'<aside class="promo"><div><h3>{t}</h3><p>{x}</p></div>'
            f'<a class="go" href="{h}" data-track="promo_click"><span>{b}</span><i aria-hidden="true"></i></a></aside>')


RETAKE_SLUGS = {"cfa-level-1", "cfa-level-2", "cfa-pass-rates", "blog-study-plan", "blog-level-1-strategy", "blog-level-2-item-sets",
                "blog-mock-exams", "blog-cfa-results", "blog-why-cfa-is-hard", "blog-cfa-level-1-formula-sheet", "blog-cfa-level-2-formula-sheet",
                "blog-cfa-time-to-pass", "blog-hardest-cfa-topics", "blog-failed-cfa-level-1", "blog-cfa-results-dates", "blog-cfa-self-study",
                "blog-cfa-study-order", "cfa-level-1-practice-questions"}


def article(p, back, cat, eyebrow, pager="", keep="", suffix="First Principles", kind="default", extra="", head_extra="", extra_ld="", title_tag=None):
    url = f"{SITE}/{p['slug']}.html"
    if p["slug"] in RETAKE_SLUGS or p["slug"].startswith("cfa-level-1-practice-questions-"):
        kind = "retake"
    tg = tags(p)
    chips = (f'<aside class="tags"><span>Tags:</span>' + "".join(f'<span>{html.escape(t)}</span>' for t in tg) + "</aside>") if tg else ""
    k = photo_key(p["slug"], p)
    cred = f'<p class="credit">{credit(k)}</p>' if k else ""
    inner = f'<article class="post"><div class="body">{render_md(p)}</div>{extra}{promo(kind) if not extra else ""}{chips}{cred}{pager}</article>'
    if p.get("layout") == "calc":
        dock = ('<aside id="ba2dock" aria-label="Calculator"><button type="button" class="dock-toggle" aria-expanded="false">Calculator</button>'
                '<div class="ba2-host"></div><p class="dock-note">Click the keys or type on your keyboard. Every grey box on this page plays its keystrokes here. '
                'This is our own replica of the BA II Plus key layout and logic, built for practice; check your exam answers on the real calculator.</p></aside>')
        body_block = f'<div class="wrap calcpage">{inner}{dock}</div>'
    else:
        body_block = f'<div class="wrap">{inner}</div>'
    art = "" if k else f'<img class="hart" src="thumb-{p["slug"]}.svg" alt="" width="640" height="360">'
    main = f"""<main>
<section class="ahead{' photo' if k else ''}"{photo_style(k)}>{art}<div class="wrap"><a class="back" href="{back[0]}">{back[1]}</a></div></section>
<div class="wrap"><header class="acard">
  <div class="ameta"><span class="rt">{minutes(p)} min read</span><span class="cat">{eyebrow}</span><span class="dt">Updated {show_date(upd(p))}</span></div>
  <h1>{p['title']}</h1>
  <div class="aby"><span>By <a href="index.html#about">{NAME}</a></span><span>{cat}</span></div>
  <p class="lead">{p.get('summary', '')}</p>
</header></div>
{body_block}
{keep}
</main>"""
    kw = f'<meta name="keywords" content="{html.escape(", ".join(tg))}">' if tg else ""
    if p.get("layout") == "calc":
        kw += '<script src="ba2.js" defer></script>'
    kw += head_extra
    LASTMOD[p["slug"] + ".html"] = upd(p)
    crumbs = [("Home", "index.html"), (back[1], back[0]), (p["title"], p["slug"] + ".html")]
    return page(p["slug"] + ".html", (p["seo_title"] + " | First Principles") if p.get("seo_title") else (title_tag or f"{p['title']} | {suffix}"), p.get("meta") or p.get("summary", ""), main, extra_head=kw + jsonld(p, url, crumbs) + extra_ld,
                image=(f"img/{og_photo(p['slug'], p)}.jpg" if og_photo(p['slug'], p) else "intro-poster.jpg"))


def keep_reading(items, chip, foot):
    return f'<section class="keep"><div class="wrap"><span class="eyebrow">Keep reading</span><div class="grid">{"".join(card(q, chip(q), foot(q)) for q in items)}</div></div></section>'


def nxt(lst, i, n=3):
    return [lst[(i + k) % len(lst)] for k in range(1, n + 1)]


def build():
    built = ["index.html"]
    cfa, blog, pre = load("cfa"), load("blog"), load("prereq")
    countries, practice, courses = load("country"), load("practice"), load("course")
    cfigs = json.loads((ROOT / "data" / "country_figs.json").read_text(encoding="utf-8"))
    for _k, _d in cfigs.items():
        setattr(figures, _k, (lambda d=_d: figures.country_fees(d)))
    for i, p in enumerate(pre):
        p["n"] = i + 1
    pcols = []
    for topic in ["Financial Statement Analysis", "Economics"]:
        mods = []
        for p in pre:
            if p["topic"] == topic and p["module"] not in mods:
                mods.append(p["module"])
        pcols.append((topic, [(m, f"prerequisites.html#{slugify(m)}", "") for m in mods]))
    for k, m in enumerate(MENU):
        if m[0] == "Prerequisites":
            MENU[k] = (m[0], m[1], pcols)
    for p in cfa + blog + pre + countries + practice + courses:
        make_thumb(p)

    for i, p in enumerate(cfa):
        built.append(article(p, ("cfa-program.html", "CFA Program guide"), f"Facts checked {CHECKED}", "CFA Program", suffix="CFA Program guide | First Principles",
                             keep=keep_reading(nxt(cfa, i), lambda q: "CFA guide", lambda q: "CFA Program guide")))
    for i, p in enumerate(blog):
        built.append(article(p, ("blog.html", "Study blog"), "Study blog", ("Study guide" if (p.get("group") or "").startswith("Most searched") else (p.get("group") or "Study blog").split(":")[0]), kind=("default" if p.get("layout") == "calc" else "prereq"), suffix="CFA study blog | First Principles",
                             keep=keep_reading(nxt(blog, i), lambda q: "Study blog", lambda q: "Study strategy")))
    for i, p in enumerate(pre):
        prev_p, next_p = (pre[i - 1] if i else None), (pre[i + 1] if i + 1 < len(pre) else None)
        pager = '<nav class="pager">'
        pager += (f'<a href="{prev_p["slug"]}.html"><span>Previous lesson</span>{prev_p["title"]}</a>' if prev_p else "")
        pager += (f'<a class="next" href="{next_p["slug"]}.html"><span>Next lesson</span>{next_p["title"]}</a>' if next_p else "")
        pager += "</nav>"
        built.append(article(p, ("prerequisites.html", "Prerequisites course"), f'Lesson {p["n"]} of {len(pre)}', p["topic"], pager, kind="calc", suffix="CFA prerequisite explained",
                             extra=quiz_html(p, len(pre)), head_extra='<script src="course.js?v=17" defer></script>',
                             keep=keep_reading(nxt(pre, i), lambda q: f'Concept {q["n"]:02d}', lambda q: q["topic"])))

    # ---- CFA by country
    for i, p in enumerate(countries):
        built.append(article(p, ("cfa-by-country.html", "CFA by country"), f"Facts checked {show_date(upd(p)).title()}", "CFA by country", suffix="First Principles",
                             title_tag=f"{p['title']} | First Principles",
                             keep=keep_reading(nxt(countries, i), lambda q: "CFA by country", lambda q: "Country guide")))
    built.append(hub("cfa-by-country.html", "CFA by country: exam centres, fees in local currency, salaries and recognition | First Principles",
                     "Country guides to the CFA Program: test centre cities, exam fees in local currency, salaries, employers, regulator recognition and local CFA societies in 12 countries.",
                     "CFA by country", f"{len(countries)} country guides", "The CFA in your country",
                     "The exams and fees are the same everywhere; almost everything else is local. Where to sit the exam, what it costs in your currency, what charterholders earn, which employers hire them and how regulators treat the charter.",
                     [("Country guides", "", countries, "Country guide")], "cfa-by-country.html"))

    # ---- Level I practice questions
    for i, p in enumerate(practice):
        built.append(article(p, ("cfa-level-1-practice-questions.html", "Level I practice questions"), "Practice questions", "Level I practice", suffix="First Principles",
                             title_tag=f"{p['title']} | First Principles", extra_ld=practice_ld(p["pkey"], p),
                             keep=keep_reading(nxt(practice, i), lambda q: "Practice", lambda q: "Level I practice")))
    rows = "".join(f'<tr><td><a href="{p["slug"]}.html">{practice_bank.META[p["pkey"]][0]}</a></td><td>{practice_bank.META[p["pkey"]][1]}</td><td>{practice_bank.META[p["pkey"]][2]}</td><td>10</td></tr>' for p in practice)
    table = (f'<section class="group"><h2>All ten topics</h2><div class="tablewrap" style="margin-top:1.2rem"><table><thead><tr><th>Topic</th><th>2027 weight</th><th>What the questions cover</th><th>Questions</th></tr></thead>'
             f'<tbody>{rows}</tbody></table></div><p class="sub" style="margin-top:1rem">Every question is original, written for First Principles in the Level I format (a short stem and three options), with a worked explanation. None is taken from CFA Institute material.</p></section>')
    out = hub("cfa-level-1-practice-questions.html", "CFA Level I practice questions: 100 free questions with worked answers | First Principles",
              "100 free CFA Level I practice questions across all ten topics, in the exam's three-option format, each with a worked explanation. Ethics, quant, FSA, fixed income, equity and more.",
              "Level I practice questions", "100 questions · 10 topics · free", "CFA Level I practice questions",
              "Ten original questions for every Level I topic, in the exam's format, each with a worked explanation of the right answer and why the others are wrong. Answer first, then check.",
              [("Pick a topic", "", practice, "10 questions")], "cfa-level-1-practice-questions.html")
    hp = (ROOT / out).read_text(encoding="utf-8")
    hp = hp.replace('<div class="wrap" style="padding-bottom:4rem">', '<div class="wrap" style="padding-bottom:4rem">' + table, 1)
    (ROOT / out).write_text(hp, encoding="utf-8")
    built.append(out)

    # ---- course pages
    for i, p in enumerate(courses):
        built.append(article(p, ("cfa-course.html", "The CFA course") if p["slug"] != "cfa-course" else ("index.html", "Home"), "The course", "CFA course", suffix="First Principles",
                             title_tag=(p["seo_title"] + " | First Principles") if p.get("seo_title") else f"{p['title']} | First Principles", extra_ld=service_ld(p) if p.get("service") else course_ld(p),
                             keep=keep_reading([q for q in courses if q is not p][:3], lambda q: "Course", lambda q: "CFA course")))

    # ---- prerequisites course page
    bmap = {q["slug"]: q for q in blog}
    def picks(slugs, head):
        return (f'<section class="cpicks"><p class="cph">{head}</p><div class="grid">' +
                "".join(card(bmap[x], "Study blog", (bmap[x].get("group") or "Study blog").split(":")[0]) for x in slugs if x in bmap) + "</div></section>")
    syll = ""
    for part, topic in (("Part 1", "Financial Statement Analysis"), ("Part 2", "Economics")):
        items_t = [q for q in pre if q["topic"] == topic]
        syll += f'<section class="cpart"><p class="cpk">{part} &nbsp;·&nbsp; {len(items_t)} lessons</p><h2>{"Financial statement analysis" if topic.startswith("Fin") else "Economics"}</h2>'
        mods = []
        for q in items_t:
            if q["module"] not in mods: mods.append(q["module"])
        for mi, mod in enumerate(mods):
            its = [q for q in items_t if q["module"] == mod]
            rows = "".join(f'<li data-s="{q["slug"]}"><span class="cn">{q["n"]:02d}</span><a href="{q["slug"]}.html">{q["title"]}</a><span class="cm">{minutes(q) + 2} min</span><span class="cs" aria-label="status">Not started</span></li>' for q in its)
            syll += (f'<div class="cmod" id="{slugify(mod)}"><div class="cmh"><h3>{mod}</h3><span class="cmp" data-mod="{slugify(mod)}" data-n="{len(its)}">0 / {len(its)}</span></div><ol>{rows}</ol></div>')
        syll += "</section>"
        if part == "Part 1":
            syll += picks(["blog-why-cfa-is-hard", "blog-hardest-cfa-topics", "blog-cfa-study-order"], "Worth reading between the two parts")
    syll += picks(["blog-ba-ii-plus-calculator-guide", "blog-ready-for-cfa-level-1", "blog-history-of-cfa"], "When you have finished")
    main = f"""<main>
<section class="pagehead"><div class="wrap solo"><div>
  <p class="crumbs"><a href="index.html">Home</a> › Prerequisites course</p>
  <span class="eyebrow">Course: {len(pre)} lessons, {sum(len(quiz_bank.Q[q["slug"]]) for q in pre)} exam-style questions and a final test</span>
  <h1>Prerequisites course: financial statements and economics</h1>
  <p class="lead">Financial statement analysis and economics sit underneath every level of the CFA Program: Level I teaches them, Level II applies them to valuation, and Level III assumes you can use them without being reminded. This course rebuilds the ideas that come up again and again, one lesson at a time, each with a diagram, a worked example and a graded quiz.</p>
</div></div></section>
<div class="wrap cwrap">
  <section class="cdash" aria-label="Your progress">
    <div class="cd-main">
      <p class="cd-k">Your progress</p>
      <p class="cd-big"><b data-k="done">0</b> of {len(pre)} lessons complete</p>
      <div class="cd-bar"><i data-k="bar"></i></div>
      <div class="cd-stats">
        <p><b data-k="avg">–</b><span>average score, lessons taken</span></p>
        <p><b data-k="test">–</b><span>final test, best</span></p>
        <p><b data-k="grade">–</b><span>course grade</span></p>
      </div>
    </div>
    <div class="cd-act">
      <a class="btn" data-k="cont" href="{pre[0]["slug"]}.html">Start lesson 1</a>
      <a class="btn line" href="course-test.html">Take the final test</a>
      <button type="button" class="cd-reset" data-k="reset">Reset my progress</button>
    </div>
  </section>
  <details class="crules"><summary>How grading works</summary>
    <ul>
      <li><b>Lessons.</b> Each lesson ends with five exam-style questions, most of them calculations or short cases. Three or more correct completes the lesson. You can retake a quiz as often as you like; your best score counts.</li>
      <li><b>Final test.</b> 25 questions drawn at random from the whole course, about 40 minutes. Retake it as often as you like; your best score counts.</li>
      <li><b>Course grade.</b> 70% from your best lesson scores across all lessons (a lesson not yet taken counts as zero), 30% from your best final test: A from 90%, B from 80%, C from 70%, D from 60%.</li>
      <li><b>Completion.</b> Complete all {len(pre)} lessons and score 70% or more on the final test to unlock a printable completion record.</li>
      <li><b>Privacy.</b> Progress is stored only in this browser, so it does not follow you to another device. Nothing is sent to us.</li>
    </ul>
  </details>
  <section class="crecord" data-k="record" hidden>
    <p class="cr-k">Course complete</p>
    <h2>Completion record</h2>
    <p class="cr-line">This records that <input type="text" data-k="name" placeholder="your name" aria-label="Your name"> completed all {len(pre)} lessons of the First Principles prerequisites course in financial statement analysis and economics, with a course grade of <b data-k="grade2"></b> and a best final test score of <b data-k="test2"></b>, on <b data-k="date"></b>.</p>
    <p class="cr-note">A personal record from First Principles (firstprinciples.courses). It is not a CFA Institute credential and does not count towards the CFA Program.</p>
    <button type="button" class="btn" data-k="print">Print or save as PDF</button>
  </section>
  {syll}
</div>
</main>"""
    built.append(page("prerequisites.html", "CFA prerequisites course: financial statements and economics, with graded quizzes | First Principles",
                      f"A {len(pre)}-lesson course in the financial statement analysis and economics behind CFA Levels I to III, with a graded quiz after every lesson, a final test and progress saved in your browser.",
                      main, active="prerequisites.html", extra_head='<script src="course.js?v=17" defer></script>'))

    # ---- final course test
    bank = []
    for q in pre:
        for qq, opts, c, x in quiz_items(q["slug"]):
            bank.append({"s": q["slug"], "t": q["title"], "m": q["module"], "p": 1 if q["topic"].startswith("Fin") else 2, "q": qq, "o": opts, "c": c, "x": x})
    main = f"""<main>
<section class="pagehead"><div class="wrap solo"><div>
  <p class="crumbs"><a href="index.html">Home</a> › <a href="prerequisites.html">Prerequisites course</a> › Final test</p>
  <span class="eyebrow">Final test · 25 questions · about 40 minutes</span>
  <h1>Prerequisites course: final test</h1>
  <p class="lead">Twenty-five questions drawn at random from all {len(pre)} lessons, so every attempt is different. Answer them all, then submit to see your score, your grade, a breakdown by part and a review of anything you missed.</p>
</div></div></section>
<div class="wrap cwrap"><section class="ctest" data-k="test"><p>Loading the test…</p></section></div>
<script type="application/json" id="bank">{json.dumps(bank, ensure_ascii=False).replace("</", "<\\/")}</script>
</main>"""
    built.append(page("course-test.html", "Final test: CFA prerequisites course | First Principles",
                      f"A 25-question final test on financial statement analysis and economics for CFA candidates, drawn at random from {len(bank)} questions, with instant grading and review.",
                      main, active="prerequisites.html", extra_head='<script src="course.js?v=17" defer></script>'))

    # ---- blog index
    order = ["Most searched: the guides candidates look for most", "Before you start: requirements, cost and careers", "The CFA compared", "How the exams work", "Strategy: how to tackle the exams", "Tools: formulas, calculator and self-study"]
    blog_groups = "".join(f'<section class="group"><h2>{g}</h2><div class="grid" style="margin-top:1.4rem">' + "".join(card(p, "Study blog", g.split(":")[0]) for p in blog if p.get("group") == g) + "</div></section>" for g in order)
    main = f"""<main>
<section class="pagehead"><div class="wrap solo"><div>
  <p class="crumbs"><a href="index.html">Home</a> › Study blog</p>
  <span class="eyebrow">Study blog</span>
  <h1>Everything CFA candidates ask, answered</h1>
  <p class="lead">Requirements, costs, salaries, how long it takes, how it compares with the FRM, MBA, CPA and ACCA, formulas and calculator settings, plus study plans, Level II vignettes, Level III written answers, ethics, mock exams and exam day. The advice draws on CFA Institute's own guidance and on what works for candidates, written as one consistent method.</p>
</div></div></section>
<div class="wrap" style="padding-bottom:4rem">
{blog_groups}
<section class="group"><h2>The CFA Program, in facts</h2><div class="grid" style="margin-top:1.4rem">{''.join(card(p, "CFA guide", "CFA Program guide") for p in cfa)}</div></section>
<section class="group"><h2>Prerequisite concepts</h2><p style="margin-top:1rem"><a class="more" href="prerequisites.html">All {len(pre)} financial statement analysis and economics concepts</a></p></section>
</div>
</main>"""
    built.append(page("blog.html", "CFA study blog: strategies for Levels I, II and III | First Principles",
                      "Practical strategies for the CFA exams: study plans, Level II item sets, Level III constructed response, ethics, mock exams and exam day.",
                      main, active="blog.html"))

    built.append(most_searched(blog))
    built.append(how_to_prepare(cfa, blog))
    built.append(free_resources(blog, pre))
    (ROOT / "glossary.html").write_text('<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex"><link rel="canonical" href="https://firstprinciples.courses/blog.html"><meta http-equiv="refresh" content="0; url=blog.html"><title>Moved</title><a href="blog.html">This page has moved to the study blog.</a>', encoding="utf-8")
    built.append(photo_credits())
    built.append(privacy())
    home(cfa, blog, pre)

    page("404.html", "Page not found | First Principles", "This page does not exist.",
         '<main><section class="pagehead"><div class="wrap solo"><div><span class="eyebrow">404</span><h1>That page is not here</h1><p class="lead">Try the <a style="color:#3DBEF0" href="index.html">home page</a>, the <a style="color:#3DBEF0" href="prerequisites.html">prerequisite concepts</a> or the <a style="color:#3DBEF0" href="blog.html">study blog</a>.</p></div></div></section></main>')

    newest = max(LASTMOD.values()) if LASTMOD else DEFAULT_UPDATED
    urls = "".join(f"  <url><loc>{SITE}/{'' if b == 'index.html' else b}</loc><lastmod>{LASTMOD.get(b, newest)}</lastmod></url>\n" for b in sorted(set(built)))
    (ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n', encoding="utf-8")
    print(f"built {len(set(built))} pages + 404 + sitemap + {len(cfa + blog + pre)} thumbnails")


def privacy():
    main = f"""<main>
<section class="pagehead"><div class="wrap solo"><div>
  <p class="crumbs"><a href="index.html">Home</a> › Privacy</p>
  <span class="eyebrow">Privacy</span>
  <h1>Privacy and cookies</h1>
  <p class="lead">What this site measures, why, and how to change your choice.</p>
</div></div></section>
<div class="wrap"><article class="post"><div class="body">
<h2>Visit counts (always on, no cookies)</h2>
<p>We use Cloudflare Web Analytics to count page views. It sets no cookies and does not track you across sites; it tells us which pages are read, where visitors come from (country, referring site) and which devices they use.</p>
<h2>Usage insights (only if you accept)</h2>
<p>If you click <b>Accept</b> on the banner, we load Microsoft Clarity. It records how pages are used: clicks, scrolling, time on page and anonymised session replays, so we can see which explanations work and redesign the ones that do not. Text you type into forms is masked. Clarity sets cookies and is provided by Microsoft; see the <a href="https://privacy.microsoft.com/privacystatement" rel="noopener">Microsoft privacy statement</a> and <a href="https://learn.microsoft.com/clarity/setup-and-installation/cookie-list" rel="noopener">Clarity's cookie list</a>.</p>
<p>If you click <b>Decline</b>, Clarity is never loaded. You can change your choice at any time with <a href="#" data-consent-open>cookie settings</a>.</p>
<h2>Your course progress</h2>
<p>Quiz scores and course progress are stored only in your own browser (local storage). They are never sent to us, and you can erase them from the course page.</p>
<h2 id="sessions">1-to-1 session requests</h2>
<p>If you request a <a href="cfa-tutor.html">1-to-1 session</a>, the details you enter (name, email, country, time zone, level, exam window, result band, how you prepared and what you want from the session) and the time you pick are sent to a Google Sheet and by email to Gowtham Kumar through Google (Google Apps Script and Gmail). They are used only to arrange and run your session, are never shared or used for marketing, and are deleted within 12 months of the session. Payment is handled by the card provider or PayPal you choose; we never see your card details. To see or delete your details, email us.</p>
<h2>Contact</h2>
<p>Questions about privacy: <a href="mailto:{obfuscate(EMAIL)}">email us</a>.</p>
</div></article></div>
</main>"""
    return page("privacy.html", "Privacy and cookies | First Principles", "What First Principles measures, why, and how to change your cookie choice.", main)


def photo_credits():
    rows = ""
    for k, c in sorted(PHOTOS.items(), key=lambda kv: kv[1]["title"]):
        used = ", ".join(f'<a href="{u}.html">{u.replace("blog-", "").replace("-", " ")}</a>' for u in c.get("pages", []))
        rows += (f'<div class="pc"><img src="img/{k}-s.jpg" alt="" loading="lazy" width="320" height="180"><div><p class="pt">{html.escape(c["title"].replace("File:", "").rsplit(".", 1)[0])}</p>'
                 f'<p>{credit(k)}</p><p class="pu">Used on: {used}</p></div></div>')
    main = f"""<main>
<section class="pagehead"><div class="wrap solo"><div>
  <p class="crumbs"><a href="index.html">Home</a> › Photo credits</p>
  <span class="eyebrow">Photo credits</span>
  <h1>The photographs on this site</h1>
  <p class="lead">Diagrams and charts are our own. The photographs below appear only as the preview picture when a page is shared on social media or in a message. They come from Wikimedia Commons under free licences (public domain, CC0, CC BY or CC BY-SA). Thank you to every photographer below.</p>
</div></div></section>
<div class="wrap" style="padding:3rem 1.5rem 4rem"><div class="pcs">{rows}</div></div>
</main>"""
    return page("photo-credits.html", "Photo credits | First Principles", "Credits and licences for the photographs used on First Principles.", main)


def hub(path, title, desc, crumb, eyebrow, h1, lead, sections, active):
    body = ""
    for head, intro, items, chip in sections:
        body += f'<section class="group"><h2>{head}</h2>' + (f'<p class="sub" style="margin-top:.6rem">{intro}</p>' if intro else "")
        body += '<div class="grid" style="margin-top:1.4rem">' + "".join(card(q, chip, q.get("group", "").split(":")[0] or q.get("topic") or "CFA guide") for q in items) + "</div></section>"
    main = f"""<main>
<section class="pagehead"><div class="wrap solo"><div>
  <p class="crumbs"><a href="index.html">Home</a> › {crumb}</p>
  <span class="eyebrow">{eyebrow}</span>
  <h1>{h1}</h1>
  <p class="lead">{lead}</p>
</div></div></section>
<div class="wrap" style="padding-bottom:4rem">{body}</div>
</main>"""
    return page(path, title, desc, main, active=active)


PLANNER_BOX = """<section class="planner" id="planner"><div class="pl-text">
<span class="eyebrow">Free download</span>
<h2>The CFA study planner (Excel)</h2>
<p>Type in your level, start date, exam date and the hours you can give each day. The workbook does the rest:</p>
<ul>
<li><b>A verdict on your plan</b>: comfortable, tight or short, with the buffer in hours.</li>
<li><b>Hours per topic</b>, weighted by how much each topic counts in the exam, with a "priority now" score that tells you what to practise next.</li>
<li><b>A week-by-week plan</b> in three phases (learn, practise, mocks) with a focus topic and an hours target for every week.</li>
<li><b>A daily log</b> that feeds a dashboard: hours done against plan, accuracy, mock scores.</li>
<li><b>A habit calendar and streak counter</b> built on a "never zero" daily minimum, plus time-management and discipline rules that work.</li>
</ul>
<p><a class="btn" href="cfa-study-planner.xlsx" download data-track="planner_download">Download the planner (.xlsx)</a></p>
<p class="small">Works in Microsoft Excel, Google Sheets (File, Import) and LibreOffice. Levels I, II and III. Free, no sign-up.</p>
</div><figure class="pl-fig"><div class="stage">{fig}</div></figure></section>"""


def how_to_prepare(cfa, blog):
    pick = {p["slug"]: p for p in blog + cfa}
    g = lambda *xs: [pick[x] for x in xs if x in pick]
    sections = [
        ("Start here: every level", "The method is the same at every level: a plan you can keep, the right materials, lots of questions and full mock exams at the end.",
         g("blog-ready-for-cfa-level-1", "blog-study-plan", "blog-cfa-study-order", "blog-cfa-self-study", "blog-choosing-prep-materials", "blog-first-principles-method"), "Every level"),
        ("Level I: breadth and speed", "180 multiple-choice questions across ten topics. Cover everything once, then drill questions until the formulas and the calculator are automatic.",
         g("cfa-level-1", "blog-level-1-strategy", "blog-cfa-level-1-formula-sheet", "blog-ba-ii-plus-calculator-guide"), "Level I"),
        ("Level II: valuation in vignettes", "Item sets: a long case with four questions. Practise reading the case first, and know the valuation models well enough to apply them, not just recognise them.",
         g("cfa-level-2", "blog-level-2-item-sets", "blog-cfa-level-2-formula-sheet", "blog-cfa-level-differences"), "Level II"),
        ("Level III: portfolios and written answers", "Half the exam is written. Practise answering in short, exact sentences under time, and choose a pathway that matches your career.",
         g("cfa-level-3", "blog-level-3-constructed-response", "blog-level-3-pathways", "blog-cfa-level-3-formula-sheet"), "Level III"),
        ("The final weeks", "Ethics deserves time at every level; mocks show where you stand; exam day is a skill you can rehearse.",
         g("blog-hardest-cfa-topics", "blog-ethics", "blog-mock-exams", "blog-exam-day", "blog-cfa-results", "blog-cfa-results-dates"), "Every level"),
    ]
    out = hub("how-to-prepare.html", "How to prepare for CFA Level I, II and III: plans and strategy by level | First Principles",
              "How to prepare for each CFA level: study plans, strategy for Level I multiple choice, Level II item sets and Level III written answers, mocks, ethics and a free Excel study planner.",
              "How to prepare", "Study plans by level", "How to prepare for the CFA exams",
              "A plan for each level, from first reading to exam day. Start with the method that works at every level, then go to your level.", sections, "how-to-prepare.html")
    html_ = (ROOT / out).read_text(encoding="utf-8")
    html_ = html_.replace('<div class="wrap" style="padding-bottom:4rem">', '<div class="wrap" style="padding-bottom:4rem">' + PLANNER_BOX.format(fig=figures.planner_phases()), 1)
    (ROOT / out).write_text(html_, encoding="utf-8")
    return out


def free_resources(blog, pre):
    pick = {p["slug"]: p for p in blog}
    tools = [pick[x] for x in ["blog-ba-ii-plus-calculator-guide", "blog-ready-for-cfa-level-1", "blog-cfa-level-1-formula-sheet", "blog-cfa-study-order"] if x in pick]
    sections = [("Free tools", "", tools, "Free tool"),
                ("Free lessons", f"All {len(pre)} prerequisite concepts are free, each with an animated diagram and a worked example. Start with these:", pre[:4], "Free lesson")]
    out = hub("free-resources.html", "Free CFA resources: study planner (Excel), online BA II Plus calculator, formula sheet | First Principles",
              "Free CFA study resources: an Excel study planner with time management and streaks, an online BA II Plus calculator, the Level I formula sheet, and the 50-lesson prerequisites course.",
              "Free resources", "Free, no sign-up", "Free CFA resources",
              "Tools and lessons you can use today: a study planner that keeps you on schedule, a calculator you can practise on in your browser, formula sheets and the foundations every level builds on.",
              sections, "free-resources.html")
    html_ = (ROOT / out).read_text(encoding="utf-8")
    html_ = html_.replace('<div class="wrap" style="padding-bottom:4rem">', '<div class="wrap" style="padding-bottom:4rem">' + PLANNER_BOX.format(fig=figures.planner_phases()), 1)
    (ROOT / out).write_text(html_, encoding="utf-8")
    return out


def most_searched(blog):
    top = sorted([p for p in blog if p.get("top")], key=lambda p: float(p["top"]))
    pick = {p["slug"]: p for p in blog}
    also = [pick[s] for s in ["blog-cfa-requirements", "blog-cfa-total-cost", "blog-how-long-cfa", "blog-is-cfa-worth-it", "blog-cfa-level-1-formula-sheet", "blog-cfa-results"] if s in pick]
    feats = "".join(card(p, f"Most searched #{i + 1}", "Flagship guide") for i, p in enumerate(top))
    main = f"""<main>
<section class="pagehead"><div class="wrap solo"><div>
  <p class="crumbs"><a href="index.html">Home</a> › Most searched</p>
  <span class="eyebrow">What candidates search for most</span>
  <h1>The most searched CFA questions, answered in depth</h1>
  <p class="lead">We track what CFA candidates around the world type into search engines, then write the deepest answer we can for the biggest questions: interactive where it helps, global rather than one-country, and in plain English.</p>
</div></div></section>
<div class="wrap" style="padding-bottom:4rem">
<section class="group"><h2>Flagship guides</h2><div class="grid big" style="margin-top:1.4rem">{feats}</div></section>
<section class="group"><h2>Also among the most searched</h2><div class="grid" style="margin-top:1.4rem">{''.join(card(p, "Study blog", p.get("group", "").split(":")[0]) for p in also)}</div></section>
</div>
</main>"""
    return page("most-searched.html", "Most searched CFA questions: calculator guide, salaries by country and more | First Principles",
                "In-depth answers to the CFA questions candidates search for most: an interactive BA II Plus calculator guide, CFA salaries by country, requirements, cost and more.",
                main, active="most-searched.html")


def glossary(items):
    terms = {}
    for p in items:
        for t in tags(p) + [p["title"]]:
            terms.setdefault(t.lower(), (t, []))[1].append(p)
    groups = {}
    for key in sorted(terms):
        t, ps = terms[key]
        letter = key[0].upper() if key[0].isalpha() else "#"
        links = ", ".join(f'<a href="{q["slug"]}.html">{q["title"]}</a>' for q in dict((q["slug"], q) for q in ps).values())
        groups.setdefault(letter, []).append(f'<li id="{slugify(t)}"><b>{t}</b><span>{links}</span></li>')
    nav = " ".join(f'<a href="#letter-{L}">{L}</a>' for L in groups)
    body = "".join(f'<section class="gl" id="letter-{L}"><h2>{L}</h2><ul>{"".join(v)}</ul></section>' for L, v in groups.items())
    main = f"""<main>
<section class="pagehead"><div class="wrap solo"><div>
  <p class="crumbs"><a href="index.html">Home</a> › Glossary</p>
  <span class="eyebrow">{len(terms)} terms</span>
  <h1>CFA glossary, A to Z</h1>
  <p class="lead">Every term, synonym and question covered on this site, with a link to the page that explains it from first principles: accounting, economics, exam format, pass rates and study strategy.</p>
</div></div></section>
<div class="wrap" style="padding-bottom:4rem"><p class="letters">{nav}</p>{body}</div>
</main>"""
    return page("glossary.html", "CFA glossary: financial statement analysis, economics and exam terms explained | First Principles",
                f"An A to Z of {len(terms)} CFA terms in financial statement analysis, economics, exam format and study strategy, each linked to a plain-English explanation.", main)


def home(cfa, blog, pre):
    pick = {p["slug"]: p for p in blog + cfa + pre}
    email = obfuscate(EMAIL)

    def pane(i, eyebrow, big, slug, label):
        p = pick[slug]
        return (f'<div class="pane" id="pane{i}" role="tabpanel" aria-labelledby="tab{i}"{"" if i == 0 else " hidden"}>'
                f'<div class="art"><img src="thumb-{slug}.svg" alt=""><span class="eyebrow">{eyebrow}</span><p class="big">{big}</p></div>'
                f'<div class="side"><h3>{p["title"]}</h3><p>{p["summary"]}</p><a class="btn" href="{slug}.html">{label}</a></div></div>')

    tabs = [("Prerequisites", "50 concepts, free", "Financial statements and economics, rebuilt from the basics.", "prereq-three-statements", "Start reading"),
            ("Study blog", "Strategy", "A plan for every level, from first reading to exam day.", "blog-study-plan", "Read the plan"),
            ("CFA guide", "2027 facts", "Exam windows, fees and pass rates in one place.", "cfa-dates-fees", "See dates and fees")]
    tab_btns = "".join(f'<button type="button" role="tab" id="tab{i}" aria-controls="pane{i}" aria-selected="{"true" if i == 0 else "false"}">{t[0]}</button>' for i, t in enumerate(tabs))
    panes = "".join(pane(i, *t[1:]) for i, t in enumerate(tabs))

    def row(title, href, items, chip, foot):
        cards = "".join(card(p, chip(p), foot(p), feat=(k == 0)) for k, p in enumerate(items))
        return f'<div class="rowhead"><h3><a href="{href}">{title}</a></h3></div><div class="row">{cards}</div>'

    blog_row = row("Study blog", "blog.html", [pick[s] for s in ["blog-ba-ii-plus-calculator-guide", "blog-cfa-salary", "blog-cfa-requirements", "blog-is-cfa-worth-it"]],
                   lambda p: "Study blog", lambda p: "Study strategy")
    pre_row = row("Prerequisite concepts", "prerequisites.html", [pick[s] for s in ["prereq-deferred-tax", "prereq-three-statements", "prereq-price-elasticity", "prereq-lifo-reserve"]],
                  lambda p: f'Concept {p["n"]:02d}', lambda p: p["topic"])
    cfa_row = row("CFA Program guide", "cfa-program.html", [pick[s] for s in ["cfa-pass-rates", "cfa-level-1", "cfa-level-2", "cfa-level-3"]],
                  lambda p: "CFA guide", lambda p: "CFA Program guide")

    def tile(cls, chip, name, text, rows, rate, href):
        dl = "".join(f"<dt>{a}</dt><dd>{b}</dd>" for a, b in rows)
        return (f'<div class="tile {cls}"><div class="chips"><span class="chip">{chip}</span><span class="chip fill">2027</span></div>'
                f'<h3>{name}</h3><p>{text}</p><dl><dt>Latest pass rate</dt><dd class="big">{rate}</dd>{dl}</dl><a class="more" href="{href}">In detail</a></div>')

    hhi = ('<svg viewBox="0 0 600 270" role="img" aria-label="Four squares with sides 40, 30, 20 and 10. Their areas, 1,600, 900, 400 and 100, add up to an HHI of 3,000.">'
           '<line x1="0" y1="240" x2="600" y2="240" stroke="#C9D2DE"/>'
           '<rect class="sq" x="10" y="24" width="216" height="216" fill="#1F5FD6"/>'
           '<rect class="sq s2" x="240" y="78" width="162" height="162" fill="#4F84E3"/>'
           '<rect class="sq s3" x="416" y="132" width="108" height="108" fill="#8DB0EE"/>'
           '<rect class="sq s4" x="538" y="186" width="54" height="54" fill="#BFD2F6"/>'
           '<text x="118" y="138" text-anchor="middle" font-size="22" font-weight="700" fill="#fff">40² = 1,600</text>'
           '<text x="321" y="165" text-anchor="middle" font-size="19" font-weight="700" fill="#fff">30² = 900</text>'
           '<text x="470" y="191" text-anchor="middle" font-size="15" font-weight="700" fill="#12233B">20² = 400</text>'
           '<text x="565" y="176" text-anchor="middle" font-size="13" font-weight="700" fill="#12233B">100</text>'
           '<text x="118" y="262" text-anchor="middle" font-size="14" fill="#5B6878">firm A, 40%</text>'
           '<text x="321" y="262" text-anchor="middle" font-size="14" fill="#5B6878">B, 30%</text>'
           '<text x="470" y="262" text-anchor="middle" font-size="14" fill="#5B6878">C, 20%</text>'
           '<text x="565" y="262" text-anchor="middle" font-size="14" fill="#5B6878">D, 10%</text></svg>')
    chain = ('<svg viewBox="0 0 760 210" role="img" aria-label="One principle, present value, feeds bond price and duration at Level I, swap valuation at Level II and liability immunisation at Level III">'
             '<rect x="270" y="8" width="220" height="52" rx="8" fill="#12233B"/>'
             '<text x="380" y="31" text-anchor="middle" font-size="15" font-weight="600" fill="#fff">Present value</text>'
             '<text x="380" y="49" text-anchor="middle" font-size="12" fill="#C9D3DF">money later is worth less today</text>'
             '<path d="M380 60 V88 M130 88 H630 M130 88 V112 M380 88 V112 M630 88 V112" fill="none" stroke="#9AA8B8" stroke-width="1.5"/>'
             '<rect x="20" y="112" width="220" height="86" rx="8" fill="#fff" stroke="#C9D2DE"/>'
             '<text x="130" y="138" text-anchor="middle" font-size="13" font-weight="700" fill="#3C6E9C">Level I</text>'
             '<text x="130" y="160" text-anchor="middle" font-size="14" fill="#12233B">bond price and duration</text>'
             '<text x="130" y="180" text-anchor="middle" font-size="12" fill="#5B6878">present value of the coupons</text>'
             '<rect x="270" y="112" width="220" height="86" rx="8" fill="#fff" stroke="#C9D2DE"/>'
             '<text x="380" y="138" text-anchor="middle" font-size="13" font-weight="700" fill="#3C6E9C">Level II</text>'
             '<text x="380" y="160" text-anchor="middle" font-size="14" fill="#12233B">value of a swap</text>'
             '<text x="380" y="180" text-anchor="middle" font-size="12" fill="#5B6878">one bond minus another</text>'
             '<rect x="520" y="112" width="220" height="86" rx="8" fill="#fff" stroke="#C9D2DE"/>'
             '<text x="630" y="138" text-anchor="middle" font-size="13" font-weight="700" fill="#3C6E9C">Level III</text>'
             '<text x="630" y="160" text-anchor="middle" font-size="14" fill="#12233B">immunising a liability</text>'
             '<text x="630" y="180" text-anchor="middle" font-size="12" fill="#5B6878">match present value and duration</text></svg>')
    hhi = ('<svg viewBox="0 0 600 270" role="img" aria-label="Four squares with sides 40, 30, 20 and 10. Their areas, 1,600, 900, 400 and 100, add up to an HHI of 3,000.">'
           '<line x1="0" y1="240" x2="600" y2="240" stroke="#C9D2DE"/>'
           '<rect class="sq" x="10" y="24" width="216" height="216" fill="#3C6E9C"/>'
           '<rect class="sq s2" x="240" y="78" width="162" height="162" fill="#6A93BA"/>'
           '<rect class="sq s3" x="416" y="132" width="108" height="108" fill="#A3BCD5"/>'
           '<rect class="sq s4" x="538" y="186" width="54" height="54" fill="#CBD8E6"/>'
           '<text x="118" y="138" text-anchor="middle" font-size="22" font-weight="700" fill="#fff">40² = 1,600</text>'
           '<text x="321" y="165" text-anchor="middle" font-size="19" font-weight="700" fill="#fff">30² = 900</text>'
           '<text x="470" y="191" text-anchor="middle" font-size="15" font-weight="700" fill="#12233B">20² = 400</text>'
           '<text x="565" y="176" text-anchor="middle" font-size="13" font-weight="700" fill="#12233B">100</text>'
           '<text x="118" y="262" text-anchor="middle" font-size="14" fill="#5B6878">firm A, 40%</text>'
           '<text x="321" y="262" text-anchor="middle" font-size="14" fill="#5B6878">firm B, 30%</text>'
           '<text x="470" y="262" text-anchor="middle" font-size="14" fill="#5B6878">firm C, 20%</text>'
           '<text x="565" y="262" text-anchor="middle" font-size="14" fill="#5B6878">D, 10%</text></svg>')
    main = f"""<main>
<section class="h5" aria-label="Introduction"><div class="wrap">
  <div>
    <h1>Understand the CFA. Then the formulas remember themselves.</h1>
    <p class="lead">First Principles teaches the CFA Program from the small number of ideas that the rest of the curriculum is built on. Each topic is reduced to those ideas, drawn, and rebuilt step by step, so that a formula is something you can derive and check rather than something you have to recall.</p>
    <div class="actions"><a class="btn" href="prerequisites.html">Start the prerequisites course</a><a class="btn line" href="#method">Read how the method works</a></div>
  </div>
  <figure class="hfig">
    <p class="ht">The Herfindahl–Hirschman Index, drawn instead of memorised</p>
    <p class="hs">The index is the sum of the squared market shares of the firms in a market.</p>
    {hhi}
    <p class="hx tot">A squared share is an area. The index is therefore the area the firms cover, and the picture shows at once why one large firm raises it far more than several small ones: here the two largest firms account for 2,500 of the 3,000 points.</p>
  </figure>
</div></section>

<section class="s5 prose5" id="method"><div class="wrap">
  <h2>What first-principles learning means</h2>
  <p>A first principle is a statement that cannot be derived from anything simpler within the subject: money available today is worth more than the same amount later; assets equal liabilities plus equity; two assets with identical cash flows must have the same price. Most of the CFA curriculum follows from a few statements of this kind. Learning from first principles means starting from them, deriving each result in turn, and only then giving the result its name and formula.</p>
  <p>The alternative, which most candidates fall into under time pressure, is to learn each formula as a separate fact. The two approaches can produce the same score on a Level I mock. They differ in what remains six months later, and in how much of Level I is still usable when Level II and Level III build on it.</p>

  <h2>What the research says about learning this way</h2>
  <div class="find">
    <div><h3>Meaning is retained; wording is not</h3><p>Memory depends on how deeply material is processed when it is learned: material processed for its meaning is retained far better than material processed for its surface form (Craik and Lockhart, 1972). In studies of text memory, readers lost the exact wording within days, while their understanding of the situation described showed little forgetting over the same period (Kintsch, Welsch, Schmalhofer and Zimny, 1990). A formula held as a string of symbols behaves like wording. A formula held as the consequence of an idea behaves like understanding.</p></div>
    <div><h3>Experts organise knowledge by principle</h3><p>Asked to sort physics problems, novices grouped them by surface features such as inclined planes or springs; experts grouped them by the principle that solves them, such as conservation of energy (Chi, Feltovich and Glaser, 1981). The CFA examinations reward the expert's organisation: a Level II item set rarely announces which model it needs, and a Level III case never does.</p></div>
    <div><h3>What you already know largely determines what you will know</h3><p>A meta-analysis of 493 studies found that prior knowledge correlates at about 0.53 with knowledge after further instruction (Simonsmeier, Flaig, Deiglmayr, Schalk and Schneider, 2021). The same study is a useful caution: prior knowledge does not by itself make the next gain larger. Its value lies in the starting point it gives you, which is why the quality of Level I learning matters so much for Levels II and III.</p></div>
    <div><h3>Relearning is faster than learning</h3><p>Ebbinghaus (1885) showed that material which can no longer be recalled is still relearned in markedly less time than it took to learn originally. Bjork and Bjork (1992) explain the effect by separating how well something is stored from how easily it can be retrieved at a given moment: well-stored knowledge returns quickly with a little practice. Most of the revision for Levels II and III is relearning Level I. How quickly it returns depends on how it was stored the first time.</p></div>
    <div><h3>Organised knowledge leaves room to think</h3><p>Working memory holds only a few items at once. Knowledge organised into schemas is handled as a single unit, leaving capacity for the problem itself (Sweller, 1988). In a Level II vignette that capacity goes to reading the case, rather than to reconstructing a formula from memory.</p></div>
  </div>
  <p class="caveat">No study has yet measured how many hours CFA candidates save by learning in one way rather than another, so we do not quote a figure. The research above explains the mechanism: knowledge stored as principles is retained longer, relearned faster and recognised in unfamiliar questions, and each of these reduces the time needed to prepare for the next level.</p>
</div></section>

<section class="s5 mist prose5"><div class="wrap">
  <h2>One principle, three levels</h2>
  <p>The clearest way to see the effect is to follow one principle, present value, through the three examinations. The same bond appears in each example below.</p>
  <figure class="chain">{chain}</figure>
  <div class="lvx">
    <div>
      <h3>Level I: the price and duration of a bond</h3>
      <p>A three-year bond pays an annual coupon of 5 per 100 of face value. At a yield of 4%, its price is the present value of its three payments:</p>
      <p class="eq">\\[ P = \\frac{{5}}{{1.04}} + \\frac{{5}}{{1.04^2}} + \\frac{{105}}{{1.04^3}} = 102.78 \\]</p>
      <p>Its Macaulay duration is the average time to each payment, weighted by that payment's share of the price, which gives 2.86 years. A candidate who has derived duration this way knows why it is shorter than the maturity, why it falls as the coupon rises, and why a longer bond is more sensitive to a change in yield. None of these needs to be memorised separately.</p>
    </div>
    <div>
      <h3>Level II: the value of an interest rate swap</h3>
      <p>Suppose the same 5% fixed rate was agreed on a three-year swap with a notional of 100, and rates have since fallen to 4%. Receiving fixed and paying floating is equivalent to holding a fixed-rate bond and having issued a floating-rate note. On a reset date the floating-rate note is worth par.</p>
      <p class="eq">\\[ V_{{\\text{{receive fixed}}}} = 102.78 - 100 = 2.78 \\]</p><p>per 100 of notional.</p>
      <p>The Level II reading adds terminology and the treatment of dates between resets, but no new principle. For a candidate who memorised the Level I bond formula, swap valuation is a new procedure to learn. For one who derived it, it is the same calculation applied to a different contract.</p>
    </div>
    <div>
      <h3>Level III: immunising a liability</h3>
      <p>A pension fund must pay 1,000,000 in three years. At a 4% yield the present value of that payment is 888,996. The fund holds bonds with a present value of 888,996, a Macaulay duration of three years and a convexity slightly above that of the liability.</p>
      <p>The condition works because of the Level I result: when yields change, the change in the bonds' price and the change in the income from reinvesting their coupons move in opposite directions and offset at the duration. The Level III question asks the candidate to recommend and justify a portfolio. A candidate who understands that offset can write the justification; one who has memorised "match the durations" can only repeat the rule.</p>
    </div>
  </div>
</div></section>

<section class="s5"><div class="wrap">
  <h2>Where to begin</h2>
  <div class="paths">
    <a href="prerequisites.html"><b>If you are new to finance</b><span>The prerequisites course covers the accounting and economics that the CFA Program assumes, one idea at a time, with a diagram and worked examples in each lesson.</span><em>Open the course</em></a>
    <a href="blog-cfa-level-differences.html"><b>If you are choosing when to start</b><span>How the three examinations differ in what they test, how they are set and how long candidates typically spend on each.</span><em>Compare the levels</em></a>
    <a href="cfa-dates-fees.html"><b>If you are about to register</b><span>Examination windows, fees and registration deadlines for 2027, as published by CFA Institute.</span><em>See dates and fees</em></a>
  </div>
</div></section>

<section class="s5 mist" id="about"><div class="wrap about5">
  <div>
    <h2>Who writes First Principles</h2>
    <p style="font-size:1.1rem;margin:.6rem 0 0">The lessons, diagrams and questions are written by {NAME}.</p>
    <ul>
      <li>MSc in Quantitative Finance, Frankfurt School of Finance &amp; Management</li>
      <li>Fixed income index management in Frankfurt</li>
      <li>CFA Level III candidate</li>
    </ul>
    <p style="margin-top:1rem">Questions and corrections are welcome at <a href="mailto:{email}">{email}</a>.</p>
  </div>
  <div class="checks">
    <div><b>Sources</b>Examination facts are taken from CFA Institute's published pages and were last checked on {CHECKED}. Other figures name their source and the date they were retrieved.</div>
    <div><b>Original material</b>Every explanation, diagram and question on this site is written here. No text is taken from the CFA Program curriculum.</div>
  </div>
</div></section>

<section class="s5 refs"><div class="wrap">
  <h2>References</h2>
  <ol>
    <li>Bjork, R. A., and Bjork, E. L. (1992). A new theory of disuse and an old theory of stimulus fluctuation. In A. Healy, S. Kosslyn and R. Shiffrin (eds.), <i>From Learning Processes to Cognitive Processes: Essays in Honor of William K. Estes</i>, vol. 2, 35–67. Erlbaum.</li>
    <li>Chi, M. T. H., Feltovich, P. J., and Glaser, R. (1981). Categorization and representation of physics problems by experts and novices. <i>Cognitive Science</i>, 5(2), 121–152.</li>
    <li>Craik, F. I. M., and Lockhart, R. S. (1972). Levels of processing: A framework for memory research. <i>Journal of Verbal Learning and Verbal Behavior</i>, 11(6), 671–684.</li>
    <li>Ebbinghaus, H. (1885). <i>Über das Gedächtnis</i>. Duncker &amp; Humblot. English translation: <i>Memory: A Contribution to Experimental Psychology</i> (1913).</li>
    <li>Kintsch, W., Welsch, D., Schmalhofer, F., and Zimny, S. (1990). Sentence memory: A theoretical analysis. <i>Journal of Memory and Language</i>, 29(2), 133–159.</li>
    <li>Simonsmeier, B. A., Flaig, M., Deiglmayr, A., Schalk, L., and Schneider, M. (2021). Domain-specific prior knowledge and learning: A meta-analysis. <i>Educational Psychologist</i>. doi:10.1080/00461520.2021.1939700</li>
    <li>Sweller, J. (1988). Cognitive load during problem solving: Effects on learning. <i>Cognitive Science</i>, 12(2), 257–285.</li>
  </ol>
</div></section>
</main>"""
    org = {"@context": "https://schema.org", "@graph": [
        {**PUBLISHER, "@id": f"{SITE}/#org", "founder": AUTHOR,
         "description": "CFA Program lessons built from first principles: free guides, practice questions, a prerequisites course and a video course opening in 2027."},
        {"@type": "WebSite", "@id": f"{SITE}/#site", "url": f"{SITE}/", "name": "First Principles", "publisher": {"@id": f"{SITE}/#org"}, "inLanguage": "en"}]}
    page("index.html", "First Principles: CFA Level I, II and III course, practice questions and free study guides",
         "A CFA course built from first principles: 100 free Level I practice questions, a 50-lesson prerequisites course, guides to every level, exam dates and fees, and country guides. Video lessons open in 2027.",
         main, active="index.html", image="hero-poster.jpg", extra_head='<script type="application/ld+json">' + json.dumps(org) + "</script>")


if __name__ == "__main__":
    build()
