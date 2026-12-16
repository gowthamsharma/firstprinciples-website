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
import subprocess
import pathlib
import re

import markdown

import figures
import thumbs
import scene
import library
import calcviz

ROOT = pathlib.Path(__file__).resolve().parent
SITE = "https://firstprinciples.courses"
TODAY = datetime.date.today().isoformat()
NAME, EMAIL = "Gowtham Kumar", "gkinba@gmail.com"
# 1-to-1 retake sessions: Google Apps Script web app (tools/booking_apps_script.gs) that stores requests and emails them.
BOOKING_ENDPOINT = "https://script.google.com/macros/s/AKfycbwquUJALMblqX-KFEehOaV0l7_CEOiJGb3Bnw-H8bFsCSdn79giW_QrqIAAtVNy0GeB4A/exec"
# Sign in with Google for the prerequisites courses: the first FREE_LESSONS lessons of each course are open;
# the rest ask visitors to sign in. Members are recorded by tools/members_apps_script.gs in a Google Sheet.
# The gate switches on only when both values are filled in.
GOOGLE_CLIENT_ID = "85594225552-9ldvuqcasveuigiooemodksvftaqcsap.apps.googleusercontent.com"   # OAuth 2.0 Web client ID, authorised JavaScript origin https://firstprinciples.courses
MEMBERS_ENDPOINT = "https://script.google.com/macros/s/AKfycbyFfIjq2nr76MZAfa7rPPw7_cTlohi0FOzg-FcGoy0cQHMqB89MxDDxGKjIGPLS3cWd/exec"   # web app URL of tools/members_apps_script.gs
FREE_LESSONS = 3
GATE_ON = bool(GOOGLE_CLIENT_ID and MEMBERS_ENDPOINT)
CLARITY_ID = "zf2slpx8uv"  # Microsoft Clarity project ID; loads only after the visitor accepts the banner
CF_BEACON = "a9877ea4bed648d990739f9b34199681"  # Cloudflare Web Analytics token (cookieless); empty = no tracking
CHECKED = "16 November 2026"
DEFAULT_UPDATED = "2026-11-17"   # pages without an `updated:` field were last changed on this date
LASTMOD = {}                     # page -> ISO date, for the sitemap
AUTHOR = {"@type": "Person", "name": NAME, "url": "https://firstprinciples.courses/about.html",
          "jobTitle": "Fixed income indexing professional, Frankfurt",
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
<label>Your result on page 1 of the score report<select name="result" required><option value="">Choose…</option><option>Confidence interval touches or crosses the minimum passing score</option><option>Confidence interval entirely below the minimum passing score</option><option>Not sure, or no score report</option></select></label>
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
    own = thumbs.picture(p["slug"])
    if own:
        name = f"thumb-{p['slug']}.svg"
        (ROOT / name).write_text(own, encoding="utf-8")
        return name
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
    body = body.replace("<p>[[book]]</p>", '<p class="book"><a class="btn" href="#book" data-track="tutor_cta">Choose a time</a><span>A 30-minute video call for €25, for Levels I and II, with weekend times up to six months ahead.</span></p>')
    body = body.replace("<p>[[retake]]</p>", RETAKE_BOX)
    body = body.replace("<p>[[booking]]</p>", BOOKING_FORM.replace("{endpoint}", BOOKING_ENDPOINT))
    body = body.replace("<p>[[waitlist]]</p>", f'<p class="waitlist"><a class="btn" href="mailto:{obfuscate(EMAIL)}?subject=First%20Principles%20course%20waitlist" data-track="waitlist_click">Email me when it opens</a><span>One email when the course opens. No newsletter, no sharing your address.</span></p>')
    return body


def words(p):
    return len(re.sub(r"<[^>]+>", " ", p["body_md"]).split())


def minutes(p):
    return max(2, round(words(p) / 200))


# ---- header menu: (label, hub page, columns); each column is (heading, [(text, href, note)])
def _latest_brief():
    fs = sorted((pathlib.Path(__file__).resolve().parent / "content" / "learning").glob("*.md"))
    if not fs:
        return "continued-learning.html"
    m = re.search(r"^slug:\s*(\S+)", fs[-1].read_text(encoding="utf-8"), re.M)
    return (m.group(1) if m else fs[-1].stem) + ".html"


LATEST_BRIEF = _latest_brief()
LEVEL_HUB = {"Level I": "cfa-level-1-all.html", "Level II": "cfa-level-2-all.html", "Level III": "cfa-level-3-all.html"}
MENU = [
    ("Most asked questions", "most-searched.html", [
        ("Flagship guides", [("BA II Plus calculator guide", "blog-ba-ii-plus-calculator-guide.html", ""),
                             ("CFA salary by country", "blog-cfa-salary.html", ""),
                             ("CFA salary by level", "blog-cfa-salary-by-level.html", ""),
                             ("CFA jobs and salaries", "blog-cfa-jobs-salaries.html", ""),
                             ("Is the CFA worth the money?", "blog-cfa-roi.html", ""),
                             ("How long it takes to pass", "blog-cfa-time-to-pass.html", "")]),
        ("Before you start", [("Are you ready for Level I?", "blog-ready-for-cfa-level-1.html", ""),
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
    ("CFA levels", "cfa-program.html", [
        ("Level I", [("Are you ready for Level I?", "blog-ready-for-cfa-level-1.html", ""), ("Level I: format and topics", "cfa-level-1.html", ""),
                     ("Level I strategy", "blog-level-1-strategy.html", ""), ("Level I exam-like questions", "cfa-level-1-practice-questions.html", ""),
                     ("Level I formula sheet", "blog-cfa-level-1-formula-sheet.html", ""), ("BA II Plus calculator guide", "blog-ba-ii-plus-calculator-guide.html", ""),
                     ("Failed Level I? What next", "blog-failed-cfa-level-1.html", ""), ("Analyse your result", "cfa-result-analyser.html", ""), ("Level I course", "cfa-level-1-course.html", ""), ("Everything on Level I", "cfa-level-1-all.html", "")]),
        ("Level II", [("Level II: format and topics", "cfa-level-2.html", ""), ("Item sets (vignettes)", "blog-level-2-item-sets.html", ""),
                      ("Level II formula sheet", "blog-cfa-level-2-formula-sheet.html", ""), ("Everything on Level II", "cfa-level-2-all.html", "")]),
        ("Level III", [("Level III: format and topics", "cfa-level-3.html", ""), ("Written (constructed response) answers", "blog-level-3-constructed-response.html", ""),
                       ("Choosing your pathway", "blog-level-3-pathways.html", ""), ("The last month before the exam", "blog-level-3-last-month.html", ""),
                       ("Level III formula sheet", "blog-cfa-level-3-formula-sheet.html", ""), ("Curriculum errata", "blog-cfa-level-3-errata.html", ""), ("Everything on Level III", "cfa-level-3-all.html", "")]),
        ("All three levels", [("How the levels differ", "blog-cfa-level-differences.html", ""), ("Pass rates by level", "cfa-pass-rates.html", ""),
                              ("Exam dates 2027 and fees", "cfa-dates-fees.html", ""), ("Results dates", "blog-cfa-results-dates.html", ""), ("Analyse your result", "cfa-result-analyser.html", "")])]),
    ("Prerequisites courses", "prerequisites.html", None),       # filled from the two prerequisite courses at build time
    ("Blog", "blog.html", [
        ("Start here", [("Are you ready? Self-check", "blog-ready-for-cfa-level-1.html", ""), ("Build your study plan", "blog-study-plan.html", ""),
                        ("Best order to study topics", "blog-cfa-study-order.html", ""), ("Study planner (Excel)", "free-resources.html#planner", ""),
                        ("Self-study without coaching", "blog-cfa-self-study.html", ""), ("Choosing prep materials", "blog-choosing-prep-materials.html", "")]),
        ("Level I", [("How to pass Level I", "blog-level-1-strategy.html", ""), ("Formula sheet", "blog-cfa-level-1-formula-sheet.html", ""),
                     ("Calculator guide", "blog-ba-ii-plus-calculator-guide.html", ""), ("Calculator settings", "blog-cfa-calculator-settings.html", ""),
                     ("Failed Level I? What next", "blog-failed-cfa-level-1.html", "")]),
        ("Level II and III", [("How to pass Level II", "blog-level-2-item-sets.html", ""), ("How to pass Level III", "blog-level-3-constructed-response.html", ""),
                              ("Pick your pathway", "blog-level-3-pathways.html", ""), ("The last four weeks", "blog-level-3-last-month.html", "")]),
        ("Every level", [("Most challenging topics", "blog-hardest-cfa-topics.html", ""), ("Ethics", "blog-ethics.html", ""), ("Mock exams", "blog-mock-exams.html", ""),
                         ("Exam day", "blog-exam-day.html", ""), ("How long the exam is", "blog-how-long-is-cfa-exam.html", ""), ("The first-principles method", "blog-first-principles-method.html", "")]),
        ("Continued learning", [("Trending research in finance", LATEST_BRIEF, ""), ("All research briefs", "continued-learning.html", "")]),
        ("About the charter", [("How long the CFA takes", "blog-how-long-cfa.html", ""), ("Why the CFA is prestigious", "blog-why-cfa-is-prestigious.html", ""),
                               ("History of the CFA", "blog-history-of-cfa.html", ""), ("All blog posts", "blog.html", "")])]),
    ("Failed an exam? Book a 1-to-1 session", "cfa-tutor.html", []),
]
MENU_HTML = ""
# posts labelled "Level I" on their own page (Level I is where most students start)
LEVEL1_POSTS = {"blog-ready-for-cfa-level-1", "blog-level-1-strategy", "blog-cfa-level-1-formula-sheet", "blog-failed-cfa-level-1", "blog-cfa-level-1-job"}
# shorter labels for medium-width screens, where the full labels do not fit on one line
SHORT = {"Most asked questions": "Most asked", "Prerequisites courses": "Prerequisites", "Failed an exam? Book a 1-to-1 session": "Book a 1-to-1"}

def nav_label(label):
    sh = SHORT.get(label)
    return f'<span class="ll">{label}</span><span class="ls" aria-hidden="true">{sh}</span>' if sh else label


# feature tiles on the right of each menu panel: (title, text, link)
PROMOS = {}


def menu_html(active):
    """The header menu. Desktop: a full-width panel opens on hover or keyboard focus, with link columns
    on the left and two feature tiles on the right. Phones: a drawer with tap-to-open sections."""
    out = ""
    for i, (label, hub, cols) in enumerate(MENU):
        links = [h for _, items in (cols or []) for _, h, _ in items]
        cur = ' aria-current="page"' if (active == hub or active in links) else ""
        if not cols:
            hl = " hl" if hub == "cfa-tutor.html" else ""
            out += f'<div class="mi{hl}"><a class="ml" href="{hub}"{cur}>{nav_label(label)}</a></div>'
            continue
        body = "".join(f'<div class="mc">' + (f'<p class="mh"><a href="{LEVEL_HUB[head]}">{head}</a></p>' if head in LEVEL_HUB else f'<p class="mh">{head}</p>' if head else '<p class="mh" aria-hidden="true">&nbsp;</p>') + '<ul>' + "".join(f'<li><a href="{h}">{t}</a></li>' for t, h, _ in items) + "</ul></div>"
                       for head, items in cols)
        tiles = "".join(f'<a class="mt mt{k}" href="{h}"><b>{t}</b><span>{x}</span><i aria-hidden="true"></i></a>'
                        for k, (t, x, h) in enumerate(PROMOS.get(label, [])))
        out += (f'<div class="mi has"><a class="ml" href="{hub}"{cur} aria-haspopup="true">{nav_label(label)}</a>'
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
    css = f'<link rel="stylesheet" href="vendor/katex/katex.min.css">'
    if _render_math(found):
        def sub(m):
            tex = html.unescape(m.group(1) if m.group(1) is not None else m.group(2)).strip()
            return _MATH_CACHE[(tex, m.group(1) is not None)]
        for i in range(0, len(parts), 2):
            parts[i] = _MATH_RE.sub(sub, parts[i])
        out = "".join(parts)
        return out.replace("</head>", css + "\n</head>", 1)
    js = (f'<script defer src="vendor/katex/katex.min.js"></script>'
          f'<script defer src="vendor/katex/contrib/auto-render.min.js" '
          'onload="renderMathInElement(document.body,{delimiters:[{left:\'\\\\[\',right:\'\\\\]\',display:true},{left:\'\\\\(\',right:\'\\\\)\',display:false}]})"></script>')
    return out.replace("</head>", css + js + "\n</head>", 1)


def page(path, title, desc, main, active="", extra_head="", image="intro-poster.jpg"):
    if path == "index.html":
        main = main.replace("</main>", '<div class="waitlist" style="text-align:center;padding:24px"><a class="ap-btn" href="mailto:gkinba@gmail.com?subject=First%20Principles%20course%20waitlist">Join the waitlist by email</a></div></main>')
    if 'class="waitlist"' in main:
        extra_head += '<link rel="stylesheet" href="waitlist.css"><script defer src="waitlist.js"></script>'
        main = main.replace(" If you would like to hear when the course opens, send an email:", "").replace(" To hear when they open:", "")
    main = re.sub(r"<main(?![^>]*\bid=)", '<main id="main"', main, count=1)
    beacon = (f"\n<script type=\"module\" src=\"https://static.cloudflareinsights.com/beacon.min.js\" data-cf-beacon='{{\"token\": \"{CF_BEACON}\"}}'></script>") if CF_BEACON else ""
    nav = menu_html(active)
    OBF = obfuscate(EMAIL)
    if image == "intro-poster.jpg" and og_image(path[:-5], title):
        image = og_image(path[:-5], title)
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
<meta property="og:image" content="{SITE}/{image}">{(chr(10) + '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">') if image.startswith("og/") else ""}
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="preload" href="fonts/public-sans-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/newsreader-latin-opsz-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="apple-touch-icon" href="apple-touch-icon.png"><link rel="icon" href="favicon-48.png" sizes="48x48" type="image/png"><link rel="manifest" href="site.webmanifest">
<link rel="alternate" type="application/rss+xml" title="First Principles: blog and research briefs" href="feed.xml">
<link rel="stylesheet" href="style.css?v=48">
<script>try{{var fpm=JSON.parse(localStorage.getItem("fp-member")||"null");if(fpm&&fpm.e)document.documentElement.classList.add("fp-member")}}catch(e){{}}</script>
{extra_head}
{('<meta name="fp-clarity" content="' + CLARITY_ID + '">') if CLARITY_ID else ""}
</head>
<body{' class="ap-preview"' if path == "index.html" else ""}>
<a class="skip" href="#main">Skip to the content</a>
<header class="top"><div class="wrap">
  <a class="brand" href="index.html"><span class="fp-wordmark">First Principles<span aria-hidden="true">.</span></span></a>
  <button type="button" class="burger" aria-expanded="false" aria-controls="mainnav" aria-label="Menu"><span></span></button>
  <nav aria-label="Main" id="mainnav">{nav}</nav>
</div></header>
{main}
<footer class="foot">
<div class="wrap flogo"><a href="./" class="fp-wordmark" aria-label="First Principles home">First Principles<span aria-hidden="true">.</span></a></div>
<div class="wrap fcols">
  <div><p class="fh">Courses</p><a href="prerequisites.html">All courses</a><a href="course-financial-statement-analysis.html">Financial statement analysis</a><a href="course-economics.html">Economics</a><a href="cfa-level-1-practice-questions.html">Level I exam-like questions</a></div>
  <div><p class="fh">CFA Program</p><a href="cfa-level-1-all.html">Level I</a><a href="cfa-level-2-all.html">Level II</a><a href="cfa-level-3-all.html">Level III</a><a href="cfa-dates-fees.html">Dates and fees for 2027</a><a href="cfa-pass-rates.html">Pass rates</a><a href="cfa-by-country.html">The CFA in your country</a></div>
  <div><p class="fh">Blog</p><a href="blog.html">All blog posts</a><a href="most-searched.html">Most asked questions</a><a href="blog-study-plan.html">A study plan</a><a href="blog-ba-ii-plus-calculator-guide.html">BA II Plus calculator guide</a><a href="free-resources.html#planner">Study planner (Excel)</a><a href="continued-learning.html">Continued learning</a><a href="cfa-tutor.html">1-to-1 sessions</a></div>
  <div><p class="fh">First Principles</p><a href="about.html">About</a><a href="mailto:{OBF}">Contact by email</a><a href="privacy.html">Privacy</a></div>
</div>
<div class="fbar"><div class="wrap">
  <p>{DISCLAIMER}</p>
  <p>Exam facts on this site were checked against CFA Institute's published pages on {CHECKED}. Dates, fees and policies change: always confirm on cfainstitute.org before you register. Explanations are original and are not taken from the CFA Program curriculum.</p>
  <p class="legal"><span>© 2026 {NAME}. Set in Public Sans (SIL Open Font License).</span><a href="privacy.html">Privacy</a><a href="#" data-consent-open>Cookie settings</a><a href="sitemap.xml">Sitemap</a></p>
</div></div>
</footer>
<script src="site.js?v=34" defer></script>{beacon}
</body>
</html>
"""
    out = mathify(out)
    # link the home page as "./" (its canonical address), never "index.html", so Google sees one address for it
    out = out.replace('href="index.html"', 'href="./"').replace('href="index.html#', 'href="./#')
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


PHOTOS = {}   # 30 Nov 2026: no photographs anywhere; share previews use our own diagrams (og_image)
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


def og_image(slug, title=""):
    """Share preview for a page (LinkedIn, WhatsApp, X): the page title beside its own diagram (thumb-<slug>.svg),
    as a 1200x630 PNG in og/, made with rsvg-convert. Every picture on the site is our own."""
    svg = ROOT / f"thumb-{slug}.svg"
    if not svg.exists():
        return None
    t = re.sub(r"\s*\|.*$", "", html.unescape(title)).strip()
    words, lines, cur = t.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > 22 and cur:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    if len(lines) > 5:
        lines = lines[:5]; lines[-1] = lines[-1].rstrip(",:;") + "…"
    size = 52 if len(lines) <= 3 else 44
    y0 = 315 - (len(lines) - 1) * size * 0.62
    txt = "".join(f'<text x="70" y="{y0 + i * size * 1.24:.0f}" font-family="Caladea, DejaVu Serif, serif" font-size="{size}" fill="#F1F4F8">{html.escape(l)}</text>' for i, l in enumerate(lines))
    inner = re.sub(r"^<svg[^>]*>|</svg>$", "", svg.read_text(encoding="utf-8"))
    out = (f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630"><rect width="1200" height="630" fill="#0F1D30"/>'
           f'<g transform="translate(600,160) scale(0.86)"><svg width="640" height="360" viewBox="0 0 640 360">{inner}</svg></g>'
           f'<text x="70" y="92" font-family="Inter, DejaVu Sans, sans-serif" font-size="26" font-weight="600" fill="#7AAED6">First Principles</text>'
           f'{txt}<text x="70" y="560" font-family="Inter, DejaVu Sans, sans-serif" font-size="22" fill="#95A3B4">firstprinciples.courses</text></svg>')
    png = ROOT / "og" / f"{slug}.png"
    key = ROOT / "og" / f"{slug}.svg.src"
    png.parent.mkdir(exist_ok=True)
    if png.exists() and key.exists() and key.read_text(encoding="utf-8") == out:
        return f"og/{slug}.png"
    try:
        subprocess.run(["rsvg-convert", "-w", "1200", "-h", "630", "-o", str(png)], input=out.encode(), check=True, capture_output=True)
        key.write_text(out, encoding="utf-8")
    except Exception:
        return None
    return f"og/{slug}.png"


def photo_style(key):
    return f' style="--ph:url(img/{key}.jpg);--pp:{PHOTOS[key].get("pos", "center 40%")}"' if key else ""


def credit(key):
    c = PHOTOS[key]
    return f'Photo: {html.escape(c["artist"] or "Unknown")}, <a href="{c["licurl"] or c["page"]}" rel="license noopener">{c["lic"]}</a>, <a href="{c["page"]}" rel="noopener">Wikimedia Commons</a>'


def card(p, chip, foot, feat=False):
    k = photo_key(p["slug"], p)
    src = f"img/{k}-s.jpg" if k else f'thumb-{p["slug"]}.svg'
    return (f'<a class="card{" feat" if feat else ""}{" photo" if k else ""}" href="{p["slug"]}.html">'
            f'<span class="thumb"><img src="{src}" alt="" loading="lazy" width="640" height="360"></span>'
            f'<span class="cb"><span class="cm">{foot}{", " if foot else ""}{minutes(p)} min read</span><h4>{p["title"]}</h4><p>{p.get("summary", "")}</p></span></a>')


PROMO = {
    "default": ("CFA study planner", "An Excel planner that builds your weekly plan, tracks every topic and keeps your streak.", "free-resources.html#planner", "Get the planner"),
    "prereq": ("The accounting and economics behind Level I", "Financial statements and economics, rebuilt from the basics, each with its own animated diagram.", "prerequisites.html", "Start reading"),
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
            f'<p class="lq-k">Lesson {p["n"]} of {total}: {p["module"]}</p><h2>Check your understanding</h2>'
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
    return (f'<section class="pq" id="questions" data-key="{key}"><div class="pq-head"><p class="pq-k">{len(items)} questions in the Level I format, about 15 to 20 minutes</p>'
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



from html.parser import HTMLParser as _HP
_FLOW = {"p", "ul", "ol", "h3", "blockquote", "dl"}
def _top_blocks(html):
    """Split rendered article HTML into its top-level elements (start, end offsets, tag)."""
    class P(_HP):
        def __init__(s):
            super().__init__(convert_charrefs=False); s.depth = 0; s.blocks = []; s.cur = None
        def _off(s):
            line, col = s.getpos(); return lines_start[line - 1] + col
        def handle_starttag(s, tag, attrs):
            if tag in ("br", "img", "hr", "input", "meta", "link", "source", "wbr", "col", "area", "base", "embed", "param", "track"):
                if s.depth == 0: s.blocks.append([s._off(), None, tag])
                return
            if s.depth == 0: s.cur = [s._off(), None, tag]
            s.depth += 1
        def handle_startendtag(s, tag, attrs):
            if s.depth == 0: s.blocks.append([s._off(), None, tag])
        def handle_endtag(s, tag):
            if tag in ("br", "img", "hr", "input"): return
            s.depth -= 1
            if s.depth == 0 and s.cur:
                end = html.find(">", s._off()) + 1; s.cur[1] = end; s.blocks.append(s.cur); s.cur = None
    lines_start = [0]
    for ln in html.split("\n")[:-1]: lines_start.append(lines_start[-1] + len(ln) + 1)
    p = P(); p.feed(html); p.close()
    out = []
    for b in p.blocks:
        if b[1] is None: b[1] = html.find(">", b[0]) + 1
        out.append(tuple(b))
    return out

def journalize(html):
    """Group runs of paragraphs and lists into column blocks sized by their length."""
    blocks = _top_blocks(html)
    if not blocks: return html
    res, run, pos = [], [], 0
    def flush():
        if not run: return
        chunk = "".join(html[a:b] for a, b, _ in run)
        n = len(re.sub(r"<[^>]+>", "", chunk))
        cols = 1 if n < 300 else (2 if n < 700 else 3)
        res.append(f'<div class="jc jc{cols}">{chunk}</div>')
        run.clear()
    first = True
    for a, b, tag in blocks:
        if first and tag == "p":
            res.append(html[a:b]); first = False; continue
        first = False
        if tag in _FLOW: run.append((a, b, tag))
        else:
            flush(); res.append(html[a:b])
    flush()
    return "\n".join(res)

def promo(kind):
    return ""  # Nov 2026: no promotional boxes at the end of articles
    t, x, h, b = PROMO[kind]
    return (f'<aside class="promo"><div><h3>{t}</h3><p>{x}</p></div>'
            f'<a class="go" href="{h}" data-track="promo_click"><span>{b}</span><i aria-hidden="true"></i></a></aside>')


RETAKE_SLUGS = {"cfa-level-1", "cfa-level-2", "cfa-pass-rates", "blog-study-plan", "blog-level-1-strategy", "blog-level-2-item-sets",
                "blog-mock-exams", "blog-cfa-results", "blog-why-cfa-is-hard", "blog-cfa-level-1-formula-sheet", "blog-cfa-level-2-formula-sheet",
                "blog-cfa-time-to-pass", "blog-hardest-cfa-topics", "blog-failed-cfa-level-1", "blog-cfa-results-dates", "blog-cfa-self-study",
                "blog-cfa-study-order", "cfa-level-1-practice-questions"}


def article(p, back, cat, eyebrow, pager="", keep="", suffix="First Principles", kind="default", extra="", head_extra="", extra_ld="", title_tag=None, side="", gated=False):
    url = f"{SITE}/{p['slug']}.html"
    if p["slug"] in RETAKE_SLUGS or p["slug"].startswith("cfa-level-1-practice-questions-"):
        kind = "retake"
    tg = tags(p)
    chips = (f'<aside class="tags"><span>Tags:</span>' + "".join(f'<span>{html.escape(t)}</span>' for t in tg) + "</aside>") if tg else ""
    k = photo_key(p["slug"], p)
    cred = f'<p class="credit">{credit(k)}</p>' if k else ""
    gate = gate_html() if gated else ""
    if gated:
        head_extra += gate_head()
        extra_ld += '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "WebPage", "url": url, "isAccessibleForFree": False,
                     "hasPart": {"@type": "WebPageElement", "isAccessibleForFree": False, "cssSelector": ".gated .body"}}) + "</script>"
    journal = (not side) and (not gated) and ("practice-questions" not in str(p.get("slug", "")))
    inner = f'<article class="post{" gated" if gated else ""}{" journal" if journal else ""}"><div class="body">{journalize(render_md(p)) if journal else render_md(p)}</div>{gate}{extra}{promo(kind) if not extra else ""}{chips}{cred}{pager}</article>'
    if p.get("layout") == "calc":
        dock = ('<aside id="ba2dock" aria-label="Calculator"><button type="button" class="dock-toggle" aria-expanded="false">Calculator</button>'
                '<div class="ba2-host"></div><p class="dock-note">Click the keys or type on your keyboard. Every grey box on this page plays its keystrokes here. '
                'This is our own replica of the BA II Plus key layout and logic, built for practice; check your exam answers on the real calculator.</p></aside>')
        body_block = f'<div class="wrap calcpage">{inner}{dock}</div>'
    elif side:
        body_block = f'<div class="wrap lessonwrap">{side}{inner}</div>'
    else:
        body_block = f'<div class="wrap">{inner}</div>'
    art = "" if k else f'<img class="hart" src="thumb-{p["slug"]}.svg" alt="" width="640" height="360">'
    head = f"""<header class="acard">
  <div class="ameta"><span class="rt">{minutes(p)} min read</span><span class="cat">{eyebrow}</span><span class="dt">Updated {show_date(upd(p))}</span></div>
  <h1>{p['title']}</h1>
  <div class="aby"><span>By <a href="about.html">{NAME}</a></span></div>
  <p class="lead">{p.get('summary', '')}</p>
</header>"""
    if side and p.get("layout") != "calc":
        body_block = f'<div class="wrap lessonwrap">{side}<div class="lmain">{head}{inner}</div></div>'
        head_block = ""
    else:
        head_block = f'<div class="wrap">{head}</div>'
    main = f"""<main>
<section class="ahead{' photo' if k else ''}"{photo_style(k)}>{art}<div class="wrap"><a class="back" href="{back[0]}">{back[1]}</a></div></section>
{head_block}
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


COURSES = {
    "Financial Statement Analysis": {
        "slug": "course-financial-statement-analysis", "thumb": "prereq-three-statements",
        "desc": "How the income statement, balance sheet and cash flow statement are built, how companies apply accounting choices, and how analysts adjust the figures so that companies can be compared.",
        "outcomes": ["Trace any transaction through all three financial statements",
                     "Explain how revenue recognition, inventory methods and depreciation change reported profit",
                     "Account for deferred taxes and long-term debt, and their effect on ratios",
                     "Adjust reported figures to compare two companies on the same basis"]},
    "Economics": {
        "slug": "course-economics", "thumb": "prereq-price-elasticity",
        "desc": "How prices form in markets, how firms behave under different market structures, how output, inflation and unemployment are measured, and how trade and exchange rates connect economies.",
        "outcomes": ["Use elasticity to predict how revenue responds to a price change",
                     "Find the profit-maximising output under competition and monopoly",
                     "Read GDP, inflation and unemployment figures and the links between them",
                     "Explain the balance of payments and what moves exchange rates"]},
}


def course_mods(items):
    mods = []
    for q in items:
        if q["module"] not in mods:
            mods.append(q["module"])
    return [(m, [q for q in items if q["module"] == m]) for m in mods]


def course_hours(items):
    return max(1, round(sum(minutes(q) + 12 for q in items) / 60))


def lesson_outline(p, items, curl):
    out = f'<aside class="outline" aria-label="Course outline"><a class="ohome" href="{curl}">{p["topic"]}</a>'
    for mi, (m, its) in enumerate(course_mods(items)):
        cur = any(q["slug"] == p["slug"] for q in its)
        lis = "".join(f'<li data-s="{q["slug"]}"{" aria-current=\"page\" class=\"on\"" if q["slug"] == p["slug"] else ""}><a href="{q["slug"]}.html">{q["title"]}</a></li>' for q in its)
        out += f'<details{" open" if cur else ""}><summary>{m}</summary><ol>{lis}</ol></details>'
    return out + "</aside>"


def course_card(topic, pre):
    c = COURSES[topic]; its = [q for q in pre if q["topic"] == topic]
    return (f'<article class="ccard"><a class="cc-img" href="{c["slug"]}.html" tabindex="-1" aria-hidden="true">{figures.course_art_fsa() if topic == "Financial Statement Analysis" else figures.course_art_econ()}</a>'
            f'<div class="cc-b"><h3><a href="{c["slug"]}.html">{topic}</a></h3><p>{c["desc"]}</p>'
            f'<p class="cmeta">{len(its)} lessons in {len(course_mods(its))} modules, about {course_hours(its)} hours.</p>'
            f'<div class="cprog" data-lessons="{",".join(q["slug"] for q in its)}"><div class="cp-bar"><i></i></div><p class="cp-t"><b>0</b> of {len(its)} lessons complete</p>'
            f'<a class="btn" href="{c["slug"]}.html">Open the course</a></div></div></article>')


def course_page(topic, items, n_all):
    c = COURSES[topic]
    mods = course_mods(items)
    order = ",".join(q["slug"] for q in items)
    syl = ""
    for mi, (m, its) in enumerate(mods):
        rows = "".join(f'<li data-s="{q["slug"]}"{' class="locked"' if GATE_ON and items.index(q) >= FREE_LESSONS else ""}><span class="cn">{q["n"]:02d}</span><a href="{q["slug"]}.html">{q["title"]}</a><span class="cm">{minutes(q) + 12} min</span><span class="cs" aria-label="status">Not started</span></li>' for q in its)
        syl += (f'<details class="cmod" id="{slugify(m)}"{" open" if mi == 0 else ""}><summary class="cmh"><h3><span class="mnum">Module {mi + 1}</span> {m}</h3>'
                f'<span class="cmp" data-n="{len(its)}">0 / {len(its)}</span></summary><ol>{rows}</ol></details>')
    outs = "".join(f"<li>{o}</li>" for o in c["outcomes"])
    main = f"""<main>
<section class="cohead"><div class="wrap">
  <p class="crumbs"><a href="index.html">Home</a> › <a href="prerequisites.html">Courses</a> › {topic}</p>
  <h1>{topic}</h1>
  <p class="lead">{c["desc"]}</p>
  <p class="cmeta">{len(items)} lessons in {len(mods)} modules, about {course_hours(items)} hours of study.</p>
  <div class="cprog" data-lessons="{order}">
    <div class="cp-bar"><i></i></div>
    <p class="cp-t"><b>0</b> of {len(items)} lessons complete</p>
    <a class="btn" data-cont href="{items[0]["slug"]}.html">Start the course</a>
  </div>
</div></section>
<div class="wrap cbody">
  <div class="cgrid">
    <div>
      <h2>What you will be able to do</h2>
      <ul class="outs">{outs}</ul>
      <h2>Syllabus</h2>
      {syl}
    </div>
    <aside class="chow">
      <h2>How the course works</h2>
      <p>Each lesson explains one idea from first principles, with an animated diagram and worked examples, and ends with five exam-style questions.</p>
      <p>Three correct answers complete a lesson. Your progress is kept in this browser.</p>
      {('<p>The first ' + str(FREE_LESSONS) + ' lessons are open to everyone. Sign in with Google to open the rest of the course.</p><p class="member-line" data-member hidden>Signed in as <b></b>. <button type="button" class="linkbtn" data-signout>Sign out</button></p>') if GATE_ON else ""}
      <p>When both courses are finished, a <a href="course-test.html">final test</a> of 25 questions covers all {n_all} lessons.</p>
    </aside>
  </div>
</div>
</main>"""
    return page(c["slug"] + ".html", f"{topic} for the CFA Program: a {len(items)}-lesson course | First Principles",
                f"A {len(items)}-lesson course in {topic.lower()} for CFA candidates: {c['desc']}", main, active="prerequisites.html",
                extra_head='<script src="course.js?v=20" defer></script>' + (gate_head() if GATE_ON else ""))


def gate_head():
    return (f'<script>window.FP_GATE={json.dumps({"id": GOOGLE_CLIENT_ID, "ep": MEMBERS_ENDPOINT})};</script>'
            '<script src="gate.js?v=2" defer></script>')


def gate_html():
    return f"""<section class="gate" aria-labelledby="gate-h">
  <h2 id="gate-h">Sign in to keep reading</h2>
  <p>The first {FREE_LESSONS} lessons of each course are open to everyone. Sign in with your Google account to read the rest of this lesson, its questions and the whole course.</p>
  <div class="gate-btn" id="gate-btn"><noscript>Sign-in needs JavaScript.</noscript></div>
  <label class="gate-ok"><input type="checkbox" id="gate-mkt"> Email me about new courses and discounts. You can unsubscribe at any time.</label>
  <p class="gate-note">We keep your name and email address to give you access to the courses. We do not share them. <a href="privacy.html#members">How we use them</a>.</p>
</section>"""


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
        pcols.append((topic, [("Course overview", COURSES[topic]["slug"] + ".html", "")] + [(m, f"{COURSES[topic]['slug']}.html#{slugify(m)}", "") for m in mods]))
    for k, m in enumerate(MENU):
        if m[0] == "Prerequisites courses":
            MENU[k] = (m[0], m[1], pcols)
    for p in cfa + blog + pre + countries + practice + courses:
        make_thumb(p)

    for i, p in enumerate(cfa):
        built.append(article(p, ("cfa-program.html", "CFA Program guide"), f"Facts checked {CHECKED}", "CFA Program", suffix="CFA Program guide | First Principles",
                             keep=keep_reading(nxt(cfa, i), lambda q: "CFA guide", lambda q: "CFA Program guide")))
    for i, p in enumerate(blog):
        built.append(article(p, ("blog.html", "Blog"), "Blog", ("Level I" if p["slug"] in LEVEL1_POSTS else "Most asked" if (p.get("group") or "").startswith("Most searched") else (p.get("group") or "Blog").split(":")[0]), kind=("default" if p.get("layout") == "calc" else "prereq"), suffix="CFA study blog | First Principles",
                             keep=keep_reading(nxt(blog, i), lambda q: "Study blog", lambda q: "Study strategy")))
    for i, p in enumerate(pre):
        prev_p, next_p = (pre[i - 1] if i else None), (pre[i + 1] if i + 1 < len(pre) else None)
        pager = '<nav class="pager">'
        pager += (f'<a href="{prev_p["slug"]}.html"><span>Previous lesson</span>{prev_p["title"]}</a>' if prev_p else "")
        pager += (f'<a class="next" href="{next_p["slug"]}.html"><span>Next lesson</span>{next_p["title"]}</a>' if next_p else "")
        pager += "</nav>"
        ctopic = [q for q in pre if q["topic"] == p["topic"]]
        curl = COURSES[p["topic"]]["slug"] + ".html"
        built.append(article(p, (curl, p["topic"]), f'Lesson {p["n"]} of {len(pre)}', p["module"], pager, kind="calc", suffix="CFA prerequisite explained",
                             extra=quiz_html(p, len(pre)), head_extra='<script src="course.js?v=20" defer></script>', side=lesson_outline(p, ctopic, curl),
                             gated=GATE_ON and ctopic.index(p) >= FREE_LESSONS))
    for topic in COURSES:
        built.append(course_page(topic, [q for q in pre if q["topic"] == topic], len(pre)))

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
        built.append(article(p, ("cfa-level-1-practice-questions.html", "Level I exam-like questions"), "Exam-like questions", "Level I", suffix="First Principles",
                             title_tag=f"{p['title']} | First Principles", extra_ld=practice_ld(p["pkey"], p),
                             keep=keep_reading(nxt(practice, i), lambda q: "Practice", lambda q: "Level I practice")))
    rows = "".join(f'<tr><td><a href="{p["slug"]}.html">{practice_bank.META[p["pkey"]][0]}</a></td><td>{practice_bank.META[p["pkey"]][1]}</td><td>{practice_bank.META[p["pkey"]][2]}</td><td>10</td></tr>' for p in practice)
    table = (f'<section class="group"><h2>All ten topics</h2><div class="tablewrap" style="margin-top:1.2rem"><table><thead><tr><th>Topic</th><th>2027 weight</th><th>What the questions cover</th><th>Questions</th></tr></thead>'
             f'<tbody>{rows}</tbody></table></div><p class="sub" style="margin-top:1rem">Every question is original, written for First Principles in the Level I format (a short stem and three options), with a worked explanation. None is taken from CFA Institute material.</p></section>')
    out = hub("cfa-level-1-practice-questions.html", "CFA Level I exam-like questions with worked answers | First Principles",
              "100 CFA Level I exam-like questions across all ten topics, in the exam's three-option format, each with a worked explanation. Ethics, quant, FSA, fixed income, equity and more.",
              "Level I exam-like questions", "Ten questions for each topic", "CFA Level I exam-like questions",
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

    # ---- prerequisites: the two courses as a catalogue
    main = f"""<main>
<section class="pagehead"><div class="wrap solo"><div>
  <p class="crumbs"><a href="index.html">Home</a> › Courses</p>
  <h1>Prerequisites courses</h1>
  <p class="lead">The accounting and economics that every CFA level assumes, taught from first principles in two short courses.</p>
</div></div></section>
<div class="wrap cwrap">
  <div class="ccards">{course_card("Financial Statement Analysis", pre)}{course_card("Economics", pre)}</div>
  <section class="cdash" data-total="{len(pre)}" aria-label="Your progress">
    <div class="cd-main">
      <p class="cd-k">Your progress across both courses</p>
      <p class="cd-big"><b data-k="done">0</b> of {len(pre)} lessons complete</p>
      <div class="cd-bar"><i data-k="bar"></i></div>
      <div class="cd-stats">
        <p><b data-k="avg">–</b><span>average score on lessons taken</span></p>
        <p><b data-k="test">–</b><span>best final test score</span></p>
        <p><b data-k="grade">–</b><span>course grade</span></p>
      </div>
    </div>
    <div class="cd-act">
      <a class="btn line" href="course-test.html">Take the final test</a>
      <button type="button" class="cd-reset" data-k="reset">Reset my progress</button>
    </div>
  </section>
  <details class="crules"><summary>How grading works</summary>
    <ul>
      <li>Each lesson ends with five exam-style questions. Three correct answers complete the lesson, and your best score counts.</li>
      <li>The final test has 25 questions drawn at random from all {len(pre)} lessons and takes about 40 minutes.</li>
      <li>The course grade is 70% from your best lesson scores (a lesson not taken counts as zero) and 30% from your best final test: A from 90%, B from 80%, C from 70%, D from 60%.</li>
      <li>Complete all {len(pre)} lessons and score at least 70% on the final test to unlock a printable completion record.</li>
      <li>Progress is stored only in this browser. Nothing is sent to us.</li>
    </ul>
  </details>
  <section class="crecord" data-k="record" hidden>
    <p class="cr-k">Course complete</p>
    <h2>Completion record</h2>
    <p class="cr-line">This records that <input type="text" data-k="name" placeholder="your name" aria-label="Your name"> completed all {len(pre)} lessons of the First Principles prerequisites courses in financial statement analysis and economics, with a course grade of <b data-k="grade2"></b> and a best final test score of <b data-k="test2"></b>, on <b data-k="date"></b>.</p>
    <p class="cr-note">A personal record from First Principles (firstprinciples.courses). It is not a CFA Institute credential and does not count towards the CFA Program.</p>
    <button type="button" class="btn" data-k="print">Print or save as PDF</button>
  </section>
</div>
</main>"""
    built.append(page("prerequisites.html", "Prerequisites courses for the CFA Program: financial statement analysis and economics | First Principles",
                      f"A {len(pre)}-lesson course in the financial statement analysis and economics behind CFA Levels I to III, with a graded quiz after every lesson, a final test and progress saved in your browser.",
                      main, active="prerequisites.html", extra_head='<script src="course.js?v=20" defer></script>'))

    # ---- final course test
    bank = []
    for q in pre:
        for qq, opts, c, x in quiz_items(q["slug"]):
            bank.append({"s": q["slug"], "t": q["title"], "m": q["module"], "p": 1 if q["topic"].startswith("Fin") else 2, "q": qq, "o": opts, "c": c, "x": x})
    main = f"""<main>
<section class="pagehead"><div class="wrap solo"><div>
  <p class="crumbs"><a href="index.html">Home</a> › <a href="prerequisites.html">Prerequisites course</a> › Final test</p>
  <span class="eyebrow">Final test: 25 questions, about 40 minutes</span>
  <h1>Prerequisites course: final test</h1>
  <p class="lead">Twenty-five questions drawn at random from all {len(pre)} lessons, so every attempt is different. Answer them all, then submit to see your score, your grade, a breakdown by part and a review of anything you missed.</p>
</div></div></section>
<div class="wrap cwrap"><section class="ctest" data-k="test"><p>Loading the test…</p></section></div>
<script type="application/json" id="bank">{json.dumps(bank, ensure_ascii=False).replace("</", "<\\/")}</script>
</main>"""
    built.append(page("course-test.html", "Final test: CFA prerequisites course | First Principles",
                      f"A 25-question final test on financial statement analysis and economics for CFA candidates, drawn at random from {len(bank)} questions, with instant grading and review.",
                      main, active="prerequisites.html", extra_head='<script src="course.js?v=20" defer></script>'))

    # ---- blog index
    order = ["Most searched: the guides candidates look for most", "Before you start: requirements, cost and careers", "The CFA compared", "How the exams work", "Strategy: how to tackle the exams", "Tools: formulas, calculator and self-study"]
    l1 = [p for s in ["blog-ready-for-cfa-level-1", "blog-level-1-strategy", "blog-cfa-level-1-formula-sheet", "blog-ba-ii-plus-calculator-guide",
                      "blog-cfa-calculator-settings", "blog-study-plan", "blog-cfa-study-order", "blog-hardest-cfa-topics", "blog-ethics",
                      "blog-mock-exams", "blog-exam-day", "blog-failed-cfa-level-1", "blog-cfa-level-1-job"] for p in blog if p["slug"] == s]
    l1_group = '<section class="group"><h2>Level I</h2><div class="grid" style="margin-top:1.4rem">' + "".join(card(p, "Blog", "Level I") for p in l1) + "</div></section>"
    blog_groups = l1_group + "".join(f'<section class="group"><h2>{g.replace("Most searched", "Most asked")}</h2><div class="grid" style="margin-top:1.4rem">' + "".join(card(p, "Blog", g.split(":")[0].replace("Most searched", "Most asked")) for p in blog if p.get("group") == g) + "</div></section>" for g in order)
    main = f"""<main>
<section class="pagehead"><div class="wrap solo"><div>
  <p class="crumbs"><a href="index.html">Home</a> › Blog</p>
  <h1>Blog</h1>
  <p class="lead">Requirements, cost, careers, study strategy and exam technique for all three levels.</p>
</div></div></section>
<div class="wrap" style="padding-bottom:4rem">
{blog_groups}
<section class="group"><h2>The CFA Program, in facts</h2><div class="grid" style="margin-top:1.4rem">{''.join(card(p, "CFA guide", "CFA Program guide") for p in cfa)}</div></section>
</div>
</main>"""
    built.append(page("blog.html", "CFA blog: requirements, cost, careers and strategy for Levels I, II and III | First Principles",
                      "Practical strategies for the CFA exams: study plans, Level II item sets, Level III constructed response, ethics, mock exams and exam day.",
                      main, active="blog.html"))

    built += learning_pages()
    built.append(most_searched(blog))
    built.append(how_to_prepare(cfa, blog))
    built += level_hubs(cfa, blog)
    built.append(free_resources(blog, pre))
    (ROOT / "glossary.html").write_text('<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex"><link rel="canonical" href="https://firstprinciples.courses/blog.html"><meta http-equiv="refresh" content="0; url=blog.html"><title>Moved</title><a href="blog.html">This page has moved to the study blog.</a>', encoding="utf-8")
    built.append(result_page())
    (ROOT / "photo-credits.html").write_text('<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex"><link rel="canonical" href="https://firstprinciples.courses/"><meta http-equiv="refresh" content="0; url=./"><title>Moved</title><a href="./">This page has been retired: every picture on First Principles is now our own.</a>', encoding="utf-8")
    built.append(privacy())
    built.append(about_page())
    home(cfa, blog, pre)

    page("404.html", "Page not found | First Principles", "This page does not exist.",
         '<main><section class="pagehead"><div class="wrap solo"><div><span class="eyebrow">404</span><h1>That page is not here</h1><p class="lead">Try the <a style="color:#3DBEF0" href="index.html">home page</a>, the <a style="color:#3DBEF0" href="prerequisites.html">prerequisite concepts</a> or the <a style="color:#3DBEF0" href="blog.html">study blog</a>.</p></div></div></section></main>')

    newest = max(LASTMOD.values()) if LASTMOD else DEFAULT_UPDATED
    urls = "".join(f"  <url><loc>{SITE}/{'' if b == 'index.html' else b}</loc><lastmod>{LASTMOD.get(b, newest)}</lastmod></url>\n" for b in sorted(set(built)))
    # ---- RSS feed: blog posts and research briefs, newest update first
    import email.utils as _eu
    items = []
    for p in blog + load("learning"):
        d = p.get("updated") or p.get("date") or "2026-11-16"
        try:
            dt = datetime.datetime.strptime(d[:10], "%Y-%m-%d").replace(tzinfo=datetime.timezone.utc)
        except ValueError:
            continue
        items.append((dt, p))
    items.sort(key=lambda x: x[0], reverse=True)
    rss = "".join(f"<item><title>{html.escape(p['title'])}</title><link>{SITE}/{p['slug']}.html</link><guid>{SITE}/{p['slug']}.html</guid>"
                  f"<pubDate>{_eu.format_datetime(dt)}</pubDate><description>{html.escape(p.get('summary', ''))}</description></item>\n" for dt, p in items[:40])
    (ROOT / "feed.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>First Principles</title>'
                                   f'<link>{SITE}/</link><description>CFA Program notes and weekly research briefs by {NAME}.</description><language>en-gb</language>\n{rss}</channel></rss>\n', encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n', encoding="utf-8")
    print(f"built {len(set(built))} pages + 404 + sitemap + {len(cfa + blog + pre)} thumbnails")


def result_page():
    import results
    path = "cfa-result-analyser.html"
    faq = [("Is there a pass mark for each topic?", "No. CFA Institute states that you cannot pass or fail a topic area. The decision rests on your total score against the minimum passing score."),
           ("What is the minimum passing score?", "On the scale used since February 2025 it is 1600 for Level I, 2600 for Level II and 3600 for Level III. CFA Institute does not publish the percentage of questions it corresponds to."),
           ("Does the 90th percentile mean I passed?", "No. Older reports showed the 10th and 90th percentiles of candidates for comparison only, and they have been removed. Only the minimum passing score decides the result."),
           ("Can my result be re-marked?", "No. CFA Institute does not offer retabulations.")]
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
    page(path, "Analyse your CFA result: how to read the score report | First Principles",
         "Read your CFA score report the way CFA Institute designed it: scale score, minimum passing score, confidence interval and topic scores, with a tool that ranks what to study for the retake.",
         results.page_main(), active="cfa-program.html",
         extra_head='<script type="application/ld+json">' + json.dumps(ld) + '</script><script src="results.js?v=3" defer></script>')
    return path


MEMBERS_PRIVACY = """<h2 id="waitlist">Course waitlist</h2><p>When you choose to join and confirm with Google, we use the course member record described below and save your signup date for the selected launch. We send one launch email. This does not sign you up for discounts or other marketing. You can also join by email. To leave before launch, <a href="mailto:gkinba@gmail.com?subject=Remove%20me%20from%20the%20waitlist">request removal</a>.</p>
<h2 id="members">Signing in to the courses</h2>
<p>Some prerequisites lessons ask you to sign in with Google. Google tells us your name, email address and Google account ID; we never see your password. We keep these in a Google Sheet, with the dates you signed in and whether you asked for course and discount emails, to give you access. We email you about courses and discounts only if you ticked that box, and every such email lets you unsubscribe. To see or delete your details, email us. Your sign-in is remembered in this browser until you sign out.</p>"""


LEARN_THUMB = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 360" width="640" height="360"><rect width="640" height="360" fill="#1A2532"/>'
               + "".join(f'<path d="M{x},0 V360" stroke="#fff" stroke-opacity=".04"/>' for x in range(40, 640, 40))
               + "".join(f'<path d="M0,{y} H640" stroke="#fff" stroke-opacity=".04"/>' for y in range(40, 360, 40))
               + '<g fill="#22324A" stroke="#7AAED6" stroke-width="2"><rect x="150" y="70" width="170" height="220" rx="6" transform="rotate(-6 235 180)"/>'
               '<rect x="235" y="62" width="170" height="220" rx="6"/></g>'
               '<g stroke="#BAC4CF" stroke-width="5" stroke-linecap="round" opacity=".7"><path d="M260 100h120M260 125h120M260 150h90"/></g>'
               '<path d="M262 250 L295 228 L325 238 L355 200 L385 186" fill="none" stroke="#78C2AE" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
               '<circle cx="470" cy="120" r="44" fill="none" stroke="#E07F73" stroke-width="5"/><path d="M501 151 L540 190" stroke="#E07F73" stroke-width="7" stroke-linecap="round"/></svg>')


def learning_pages():
    """Continued learning: a weekly brief summarising recent research in asset and portfolio management,
    with a PDF of the brief (tools/learning_pdf.js) and links to the original papers."""
    briefs = sorted(load("learning"), key=lambda p: p["slug"], reverse=True)
    out = []
    for i, p in enumerate(briefs):
        (ROOT / f"thumb-{p['slug']}.svg").write_text(LEARN_THUMB, encoding="utf-8")
        day = show_date(p["date"])
        pdf = f"pdf/{p['slug']}.pdf"
        box = (f'<aside class="lbox"><p><b>Keep this brief.</b> <a href="{pdf}" download data-track="learning_pdf">Download it as a PDF</a>. '
               f'The original papers are linked under each summary.</p></aside>')
        older = [q for q in briefs if q is not p][:3]
        keep = keep_reading(older, lambda q: "Continued learning", lambda q: "Research brief") if older else ""
        out.append(article(p, ("continued-learning.html", "Continued learning"), f"Research brief, {day}", "Continued learning",
                           suffix="Continued learning | First Principles", extra=box, keep=keep))
    latest, rest = briefs[:1], briefs[1:]
    secs = [("Trending research in finance", "", latest, "Continued learning")] + ([("Earlier briefs", "", rest, "Continued learning")] if rest else [])
    out.append(hub("continued-learning.html", "Continued learning: weekly research briefs on asset and portfolio management | First Principles",
                   "Every week, a short brief on recent research in asset and portfolio management: what the papers ask, what they find, why it matters for the CFA Program, with a PDF to keep.",
                   "Continued learning", "Continued learning", "Continued learning",
                   "Every week, a short brief on recent working papers in asset and portfolio management: what each paper asks, what it finds, where it fits in the CFA Program and what to read with care. Each brief links to the original papers and comes as a PDF to keep.",
                   secs, "blog.html"))
    return out


def privacy():
    main = f"""<main>
<section class="pagehead"><div class="wrap solo"><div>
  <p class="crumbs"><a href="index.html">Home</a> › Privacy</p>
  <span class="eyebrow">Privacy</span>
  <h1>Privacy and cookies</h1>
  <p class="lead">What this site measures, why, and how to change your choice.</p>
</div></div></section>
<div class="wrap"><article class="post"><div class="body">
{MEMBERS_PRIVACY if GATE_ON else ""}<h2>Visit counts (always on, no cookies)</h2>
<p>We use Cloudflare Web Analytics to count page views. It sets no cookies and does not track you across sites; it tells us which pages are read, where visitors come from (country, referring site) and which devices they use.</p>
<h2>Usage insights (only if you accept)</h2>
<p>If you click <b>Accept</b> on the banner, we load Microsoft Clarity. It records how pages are used: clicks, scrolling, time on page and anonymised session replays, so we can see which explanations work and redesign the ones that do not. Text you type into forms is masked. Clarity sets cookies and is provided by Microsoft; see the <a href="https://privacy.microsoft.com/privacystatement" rel="noopener">Microsoft privacy statement</a> and <a href="https://learn.microsoft.com/clarity/setup-and-installation/cookie-list" rel="noopener">Clarity's cookie list</a>.</p>
<p>If you click <b>Decline</b>, Clarity is never loaded. You can change your choice at any time with <a href="#" data-consent-open>cookie settings</a>.</p>
<h2>Your course progress</h2>
<p>Quiz scores and course progress are stored only in your own browser (local storage). They are never sent to us, and you can erase them from the course page.</p>
<h2 id="sessions">1-to-1 session requests</h2>
<p>If you add your CFA score report to <a href="cfa-result-analyser.html">Analyse your CFA result</a>, the PDF is read by a program that runs in your browser. It is not uploaded to us or to anyone else, nothing from it is stored, and your name and CFA Institute ID are not read. Closing or reloading the page clears it.</p>
<p>If you request a <a href="cfa-tutor.html">1-to-1 session</a>, the details you enter (name, email, country, time zone, level, exam window, result, how you prepared and what you want from the session) and the time you pick are sent to a Google Sheet and by email to Gowtham Kumar through Google (Google Apps Script and Gmail). They are used only to arrange and run your session, are never shared or used for marketing, and are deleted within 12 months of the session. Payment is handled by the card provider or PayPal you choose; we never see your card details. To see or delete your details, email us.</p>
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
<span class="eyebrow">Download</span>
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
<p class="small">Works in Microsoft Excel, Google Sheets (File, Import) and LibreOffice. Levels I, II and III.</p>
</div><figure class="pl-fig"><div class="stage">{fig}</div></figure></section>"""


LEVEL_PAT = {1: r"level (1|i)\b", 2: r"level (2|ii)\b", 3: r"level (3|iii)\b"}
ROMAN = {1: "I", 2: "II", 3: "III"}


def level_hubs(cfa, blog):
    """One page per level listing everything on the site that concerns it (all Level I/II/III links point here)."""
    import library
    pages = cfa + blog
    out = []
    for n in (1, 2, 3):
        guide = [p for p in cfa if p["slug"] == f"cfa-level-{n}"]
        own_slugs = {1: ["blog-ready-for-cfa-level-1", "blog-level-1-strategy", "blog-cfa-level-1-formula-sheet", "blog-ba-ii-plus-calculator-guide",
                         "blog-cfa-calculator-settings", "blog-failed-cfa-level-1", "blog-cfa-level-1-job"],
                     2: ["blog-level-2-item-sets", "blog-cfa-level-2-formula-sheet"],
                     3: ["blog-level-3-constructed-response", "blog-level-3-pathways", "blog-level-3-last-month", "blog-cfa-level-3-formula-sheet",
                         "blog-cfa-level-3-errata"]}[n]
        bys = {p["slug"]: p for p in pages}
        own = [bys[x] for x in own_slugs if x in bys]
        shared = []
        for p in pages:
            sl = p["slug"]
            if sl == f"cfa-level-{n}" or sl in own_slugs:
                continue
            if any((f"level-{m}" in sl) for m in (1, 2, 3) if m != n):
                continue
            head = " ".join(str(p.get(k, "")) for k in ("title", "slug", "tags", "summary", "meta", "seo_title")).lower()
            body = p.get("body_md", "").lower()
            listed = any(code == f"l{n}" and sl in slugs for code, _, slugs in library.TOPICS)
            if listed or re.search(LEVEL_PAT[n], head) or len(re.findall(LEVEL_PAT[n], body)) >= 3:
                shared.append(p)
        tools = {1: [("Level I exam-like questions with worked answers", "cfa-level-1-practice-questions.html"),
                     ("Prerequisites courses: financial statement analysis and economics", "prerequisites.html"),
                     ("Analyse your CFA result", "cfa-result-analyser.html")],
                 2: [("Analyse your CFA result", "cfa-result-analyser.html")],
                 3: []}[n]
        r = ROMAN[n]
        sections = ""
        if guide:
            sections += f'<section class="group"><h2>The Level {r} guide</h2><div class="grid" style="margin-top:1.4rem">{card(guide[0], "CFA guide", "CFA Program guide")}</div></section>'
        if own:
            sections += f'<section class="group"><h2>Written for Level {r}</h2><div class="grid" style="margin-top:1.4rem">' + "".join(card(p, "Blog", f"Level {r}") for p in own) + "</div></section>"
        if tools:
            sections += f'<section class="group"><h2>Practice and tools</h2><ul class="lv-tools">' + "".join(f'<li><a href="{h}">{t}</a></li>' for t, h in tools) + "</ul></section>"
        if shared:
            sections += f'<section class="group"><h2>Also useful at Level {r}</h2><div class="grid" style="margin-top:1.4rem">' + "".join(card(p, "Blog", "Every level") for p in shared) + "</div></section>"
        main = f"""<main>
<section class="pagehead"><div class="wrap solo"><div>
  <p class="crumbs"><a href="index.html">Home</a> › CFA Level {r}</p>
  <h1>Everything on CFA Level {r}</h1>
  <p class="lead">Every page on this site about Level {r}: the guide to the exam, the posts written for it, and the general ones that apply to it as well.</p>
</div></div></section>
<div class="wrap" style="padding-bottom:4rem">{sections}</div>
</main>"""
        path = f"cfa-level-{n}-all.html"
        out.append(page(path, f"Everything on CFA Level {r}: guide, strategy, formulas and practice | First Principles",
                        f"All First Principles pages about CFA Level {r}: the exam guide, study strategy, formula sheet, practice and results, in one list.",
                        main, active="cfa-levels"))
    return out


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
              "How to prepare for each CFA level: study plans, strategy for Level I multiple choice, Level II item sets and Level III written answers, mocks, ethics and an Excel study planner.",
              "How to prepare", "Study plans by level", "How to prepare for the CFA exams",
              "A plan for each level, from first reading to exam day. Start with the method that works at every level, then go to your level.", sections, "how-to-prepare.html")
    html_ = (ROOT / out).read_text(encoding="utf-8")
    html_ = html_.replace('<div class="wrap" style="padding-bottom:4rem">', '<div class="wrap" style="padding-bottom:4rem">' + PLANNER_BOX.format(fig=figures.planner_phases()), 1)
    (ROOT / out).write_text(html_, encoding="utf-8")
    return out


def free_resources(blog, pre):
    pick = {p["slug"]: p for p in blog}
    tools = [pick[x] for x in ["blog-ba-ii-plus-calculator-guide", "blog-ready-for-cfa-level-1", "blog-cfa-level-1-formula-sheet", "blog-cfa-study-order"] if x in pick]
    sections = [("Tools", "", tools, "Tool")]
    out = hub("free-resources.html", "CFA study tools: study planner (Excel), BA II Plus calculator guide, formula sheets | First Principles",
              "CFA study tools: an Excel study planner with time management and streaks, an online BA II Plus calculator, the Level I formula sheet, and the 50-lesson prerequisites course.",
              "Study tools", "Tools", "Study tools",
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
    feats = "".join(card(p, "Most asked", "Flagship guide") for i, p in enumerate(top))
    main = f"""<main>
<section class="pagehead"><div class="wrap solo"><div>
  <p class="crumbs"><a href="index.html">Home</a> › Most asked questions</p>
  <h1>The most asked CFA questions</h1>
  <p class="lead">The questions CFA candidates search for most, each answered in depth.</p>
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
    stack = ('<svg viewBox="0 0 560 380" role="img" aria-label="Three first principles at the base support Level I tools, which support Level II valuation, which supports Level III portfolio management">'
             '<g class="st s4"><rect x="160" y="20" width="240" height="64" rx="8" fill="#C7D6E6"/><text x="280" y="48" text-anchor="middle" font-size="16" font-weight="600" fill="#12233B">Level III</text><text x="280" y="68" text-anchor="middle" font-size="13" fill="#33445A">portfolio decisions for a client</text></g>'
             '<g class="st s3"><rect x="110" y="96" width="340" height="64" rx="8" fill="#8FAED0"/><text x="280" y="124" text-anchor="middle" font-size="16" font-weight="600" fill="#12233B">Level II</text><text x="280" y="144" text-anchor="middle" font-size="13" fill="#12233B">valuing companies, bonds and derivatives</text></g>'
             '<g class="st s2"><rect x="60" y="172" width="440" height="64" rx="8" fill="#4F7FAD"/><text x="280" y="200" text-anchor="middle" font-size="16" font-weight="600" fill="#fff">Level I</text><text x="280" y="220" text-anchor="middle" font-size="13" fill="#E8EEF6">the tools: accounts, statistics, bond maths, economics</text></g>'
             '<g class="st s1"><rect x="10" y="256" width="172" height="104" rx="8" fill="#12233B"/><text x="96" y="296" text-anchor="middle" font-size="14" fill="#fff">Money today is</text><text x="96" y="316" text-anchor="middle" font-size="14" fill="#fff">worth more than</text><text x="96" y="336" text-anchor="middle" font-size="14" fill="#fff">money later</text>'
             '<rect x="194" y="256" width="172" height="104" rx="8" fill="#12233B"/><text x="280" y="306" text-anchor="middle" font-size="14" fill="#fff">Assets = liabilities</text><text x="280" y="326" text-anchor="middle" font-size="14" fill="#fff">+ equity</text>'
             '<rect x="378" y="256" width="172" height="104" rx="8" fill="#12233B"/><text x="464" y="296" text-anchor="middle" font-size="14" fill="#fff">Identical cash</text><text x="464" y="316" text-anchor="middle" font-size="14" fill="#fff">flows have one</text><text x="464" y="336" text-anchor="middle" font-size="14" fill="#fff">price</text></g></svg>')
    looks = [("Level I", "The tools", figures.look_l1(), "A bond's price falls as its yield rises. Duration is the slope of that curve, and convexity is how much it bends."),
             ("Level II", "Valuation", figures.look_l2(), "A swap that receives a fixed rate is a fixed-rate bond minus a floating-rate note. Value each, and subtract."),
             ("Level III", "Portfolio management", figures.look_l3(), "An immunised portfolio matches the liability's value and duration, so it stays fully funded when yields move.")]
    look_steps = "".join(f'<li class="sy-step{" on" if i == 0 else ""}" data-i="{i}"><b>{lv}: {name}</b><span>{cap}</span></li>' for i, (lv, name, svg, cap) in enumerate(looks))
    look_figs = "".join(f'<figure class="sy-fig{" on" if i == 0 else ""}" data-i="{i}"><div class="stage">{svg}</div></figure>' for i, (lv, name, svg, cap) in enumerate(looks))
    main = f"""<main>
<section class="ap-hero" aria-label="Introduction"><div class="ap-inner"><p class="ap-brand">A different way to learn finance</p><h1>First Principles.</h1><p class="ap-tagline">Understand more. Remember longer.</p><p class="ap-lead">Learn the CFA Program by understanding the ideas behind every formula.</p><div class="ap-actions"><a class="ap-btn" href="prerequisites.html">See the courses</a><a href="#method">How the method works ↓</a></div><a class="ap-scroll" href="#method" aria-label="Explore the learning method">↓</a></div></section><section class="ap-path"><div class="ap-inner"><p class="ap-label">THE CFA PROGRAM</p><h2>One foundation.<br>Three levels.</h2><div class="ap-levels"><a href="cfa-level-1-all.html"><small>01</small><strong>Level I</strong><span>Explore Level I ↗</span></a><a href="cfa-level-2-all.html"><small>02</small><strong>Level II</strong><span>Explore Level II ↗</span></a><a href="cfa-level-3-all.html"><small>03</small><strong>Level III</strong><span>Explore Level III ↗</span></a></div></div></section>

{scene.scene_html()}


{library.section()}

<section class="ap-philosophy" id="why" aria-labelledby="ap-why-title"><div class="ap-inner"><p class="ap-label">A DIFFERENT WAY TO LEARN</p><h2 id="ap-why-title">Even if you forget the formula,<br><span>you know where to begin.</span></h2><p class="ap-philosophy-copy">First-principles learning begins with a simple question: what must be true for this idea to work? Instead of treating a formula as a rule to memorise, you break it into basic facts, connect them through reasoning, and rebuild the result yourself. You then practise recalling that reasoning and applying it to unfamiliar problems. Over time, you build a network of connected ideas rather than a collection of isolated answers.</p><div class="ap-principles"><div><small>01 / QUESTION</small><h3>Find the foundations.</h3><p>Identify what you already know and what you still need to understand.</p></div><div><small>02 / REBUILD</small><h3>Make the connection.</h3><p>Follow the logic until you can explain the result in your own words.</p></div><div><small>03 / APPLY</small><h3>Make it yours.</h3><p>Recall it without notes, revisit it later and use it in a different problem.</p></div></div><a class="ap-btn" href="prerequisites.html">Start with the foundations ↗</a></div></section>

</main>"""
    org = {"@context": "https://schema.org", "@graph": [
        {**PUBLISHER, "@id": f"{SITE}/#org", "founder": AUTHOR,
         "description": "CFA Program lessons built from first principles: prerequisites courses, exam-like questions and guides to every level."},
        {"@type": "WebSite", "@id": f"{SITE}/#site", "url": f"{SITE}/", "name": "First Principles", "publisher": {"@id": f"{SITE}/#org"}, "inLanguage": "en"}]}
    page("index.html", "First Principles: the CFA Program taught from first principles",
         "CFA Level I, II and III taught from the few ideas each topic is built on: courses in financial statement analysis and economics, exam-like questions and guides to every level.",
         main, active="index.html", image="hero-poster.jpg", extra_head='<script type="application/ld+json">' + json.dumps(org) + '</script><script src="course.js?v=20" defer></script><script src="library.js?v=3" defer></script>')


def about_page():
    email = obfuscate(EMAIL)
    main = f"""<main>
<section class="pagehead"><div class="wrap solo"><div>
  <p class="crumbs"><a href="index.html">Home</a> › About</p>
  <h1>Who writes First Principles</h1>
  <p class="lead" style="margin-bottom:1rem">{NAME} works in fixed income indexing in Frankfurt, after three years at Deutsche Börse, the German stock exchange. He holds an MSc in Quantitative Finance from the Frankfurt School of Finance &amp; Management, where his thesis was on factor investing in fixed income. He writes the lessons and draws the diagrams himself.</p>
  <p class="lead" style="margin-bottom:1rem">Facts about the exams (dates, fees, pass rates and rules) are checked against CFA Institute's own pages, and each page shows when it was last updated and lists its sources. The explanations are original and are not taken from the CFA Program curriculum. First Principles is independent and is not affiliated with CFA Institute.</p>
  <p class="lead">Corrections and questions are welcome at <a href="mailto:{email}">{email}</a>.</p>
</div></div></section>

</main>"""
    return page("about.html", "About First Principles and its author | First Principles",
                "Who writes First Principles: Gowtham Kumar, who works in fixed income indexing in Frankfurt, and how the pages are checked against CFA Institute's own sources.",
                main, active="about.html")


if __name__ == "__main__":
    build()
