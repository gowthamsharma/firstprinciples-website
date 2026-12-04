"""Card pictures for blog posts: one small drawing per post that shows what the post is about.

Each picture is our own drawing (no third-party images). Large type, few elements, so it reads on a 250 px card.
The top-left corner (about 170 x 80) stays clear for the "Blog" badge. Figures that depict facts use the
numbers stated in the post; invented examples are marked "Illustrative".
"""
from html import escape as _e

F = "Figtree, 'Public Sans', Arial, sans-serif"
BG = ('<defs><linearGradient id="tb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#22344F"/>'
      '<stop offset="1" stop-color="#18263B"/></linearGradient></defs><rect width="640" height="360" fill="url(#tb)"/>')
INK, MUTED, DIM, PANEL, EDGE = "#E6EEF7", "#A9BBD3", "#7F95B5", "#2E4566", "#4B6A92"
SKY, GOLD, GREEN, CORAL, LILAC = "#58C4DD", "#E8C95A", "#7BC8A4", "#E58C7A", "#A99CE0"


def _svg(body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 360" width="640" height="360" role="img" '
            f'aria-label="{_e(label)}">{BG}<g font-family="{F}">{body}</g></svg>')


def _t(x, y, s, size=24, fill=INK, w=400, anchor="start", extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{anchor}"{extra}>{_e(str(s))}</text>'


def _panel(x, y, w, h, fill=PANEL, stroke=EDGE, r=12, op=1):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" fill-opacity="{op}" stroke="{stroke}"/>'


def _note(s):
    return _t(620, 346, s, 15, DIM, anchor="end")


# ---------------------------------------------------------------- scenes
def bars(title, items, unit="", note="", label=""):
    """Horizontal bars: items = [(name, value, shown, colour)]."""
    mx = max(v for _, v, _, _ in items)
    n = len(items)
    top, gap = 108, min(52, 220 // n)
    b = _t(190, 58, title, 26, INK, 600)
    for i, (name, v, shown, col) in enumerate(items):
        y = top + i * gap
        w = 300 * v / mx
        w = 230 * v / mx
        b += _t(252, y + 22, name, 22, MUTED, anchor="end")
        b += f'<rect x="266" y="{y + 2}" width="{w:.0f}" height="{gap - 16}" rx="5" fill="{col}"/>'
        b += _t(276 + w, y + 24, shown, 22, INK, 600)
    return _svg(b + (_note(note) if note else ""), label or title)


def doc(kicker, title, rows, hi=None, call=None, note="", label=""):
    """A document page with a table; rows = [(left, right)]; hi = highlighted row index; call = (label, value, colour)."""
    w = 380 if call else 440
    b = _panel(150, 22, w, 316, r=8)
    b += _t(172, 58, kicker, 15, MUTED, extra=' letter-spacing="1.5"')
    b += _t(172, 92, title, 25 if len(title) < 24 else 21, "#F2F6FB", 600)
    y = 134
    for i, (l, r) in enumerate(rows):
        if i == hi:
            b += f'<rect x="160" y="{y - 26}" width="{w - 20}" height="36" rx="5" fill="{GOLD}" fill-opacity=".24"/>'
        b += _t(172, y, l, 22, INK)
        b += _t(150 + w - 22, y, r, 22, INK, 600, "end")
        b += f'<line x1="164" y1="{y + 12}" x2="{150 + w - 14}" y2="{y + 12}" stroke="{EDGE}" stroke-width="1"/>'
        y += 44
    if call:
        cl, cv, cc = call
        b += _panel(538, 136, 94, 84, "#1B2A40", cc, 10)
        b += _t(585, 166, cl, 15, MUTED, anchor="middle") + _t(585, 200, cv, 24, cc, 700, "middle")
    return _svg(b + (_note(note) if note else ""), label or f"{kicker}: {title}")


def checklist(title, items, note="", label=""):
    b = _panel(150, 22, 470, 316, r=10)
    b += _t(176, 66, title, 26, "#F2F6FB", 600)
    y = 116
    for it in items:
        b += f'<rect x="178" y="{y - 22}" width="28" height="28" rx="6" fill="{GREEN}" fill-opacity=".22" stroke="{GREEN}"/>'
        b += f'<path d="M184 {y - 8} l6 7 l12 -14" fill="none" stroke="{GREEN}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>'
        b += _t(222, y, it, 23, INK)
        y += 52
    return _svg(b + (_note(note) if note else ""), label or f"{title}: " + ", ".join(items))


def versus(left, right, rows, label=""):
    """Two cards side by side; left/right = (name, colour); rows = [(left value, right value)]."""
    b = ""
    for k, ((name, col), x) in enumerate(((left, 150), (right, 400))):
        b += _panel(x, 24, 220, 312, r=12)
        b += f'<rect x="{x}" y="24" width="220" height="64" rx="12" fill="{col}" fill-opacity=".28"/>'
        b += _t(x + 110, 68, name, 32, col, 700, "middle")
        y = 134
        for r in rows:
            b += _t(x + 110, y, r[k], 22, INK, 500, "middle")
            y += 50
    b += f'<circle cx="385" cy="56" r="22" fill="#18263B" stroke="{EDGE}"/>' + _t(385, 63, "vs", 18, MUTED, 600, "middle")
    return _svg(b, label or f"{left[0]} versus {right[0]}")


def calendar(month, days_in, first_wd, marks, title="", note="", label=""):
    """A month grid; marks = {day: (text, colour)}; first_wd 0 = Monday."""
    x0, y0, cw, ch = 270, 92, 50, 40
    b = _panel(252, 20, 376, 320, r=12)
    b += _t(440, 62, month, 28, "#F2F6FB", 600, "middle")
    for i, d in enumerate("MTWTFSS"):
        b += _t(x0 + i * cw + 22, y0 + 6, d, 17, DIM, 600, "middle")
    for d in range(1, days_in + 1):
        c = (first_wd + d - 1) % 7
        r = (first_wd + d - 1) // 7
        x, y = x0 + c * cw, y0 + 22 + r * ch
        if d in marks:
            txt, col = marks[d]
            b += f'<rect x="{x - 4}" y="{y}" width="46" height="{ch - 4}" rx="7" fill="{col}" fill-opacity=".9"/>'
            b += _t(x + 22, y + 26, d, 20, "#14213A", 700, "middle")
        else:
            b += _t(x + 22, y + 26, d, 18, MUTED, 400, "middle")
    ly = 130
    for d, (txt, col) in marks.items():
        if not txt:
            continue
        b += f'<rect x="20" y="{ly - 19}" width="22" height="22" rx="5" fill="{col}"/>'
        for j, part in enumerate(txt.split("|")):
            b += _t(52, ly + j * 28, part, 22, INK, 600)
        ly += 36 + 28 * txt.count("|")
    if title:
        b += _t(20, 316, title, 20, MUTED)
    return _svg(b + (_note(note) if note else ""), label or month)


def calculator(screen, sub, keys, note="", label=""):
    b = _panel(200, 14, 240, 334, "#1F2C40", "#5B7397", 22)
    b += f'<rect x="222" y="40" width="196" height="74" rx="8" fill="#B9C9B0"/>'
    b += _t(408, 90, screen, 30, "#1D2A1D", 600, "end", ' font-family="Consolas, Menlo, monospace"')
    b += _t(230, 58, sub, 15, "#3B4A3B", 600, extra=' font-family="Consolas, Menlo, monospace"')
    kx, ky = 226, 138
    for i, (k, col) in enumerate(keys):
        x, y = kx + (i % 4) * 48, ky + (i // 4) * 46
        b += f'<rect x="{x}" y="{y}" width="40" height="34" rx="7" fill="{col}"/>'
        b += _t(x + 20, y + 23, k, 14, "#0F1A2A" if col != "#33445E" else INK, 700, "middle")
    return _svg(b + (_note(note) if note else ""), label or f"Calculator showing {screen}")


def formulas(title, lines, label=""):
    b = _panel(150, 26, 460, 308, r=12)
    b += _t(176, 72, title, 24, MUTED, 600, extra=' letter-spacing="1"')
    y = 132
    for f, col in lines:
        b += f'<rect x="168" y="{y - 34}" width="6" height="46" rx="3" fill="{col}"/>'
        b += _t(188, y, f, 30, INK, 500, extra=' font-family="Cambria Math, STIX Two Math, Times New Roman, serif"')
        y += 72
    return _svg(b, label or title)


def steps(items, title="", note="", label=""):
    """Boxes left to right joined by arrows; items = [(big, small, colour)]."""
    n = len(items)
    w = min(150, (600 - (n - 1) * 26) // n)
    x = (640 - (n * w + (n - 1) * 26)) / 2
    b = _t(320, 100, title, 26, INK, 600, "middle") if title else ""
    for i, (big, small, col) in enumerate(items):
        b += _panel(x, 136, w, 130, col, col, 12, .22)
        b += f'<rect x="{x}" y="136" width="{w}" height="130" rx="12" fill="none" stroke="{col}"/>'
        fs = min(28, int((w - 14) / (len(big) * .6)))
        b += _t(x + w / 2, 196, big, fs, col, 700, "middle")
        for j, part in enumerate(small.split("|")):
            b += _t(x + w / 2, 234 + j * 22, part, 18, INK, 400, "middle")
        if i < n - 1:
            ax = x + w + 4
            b += f'<path d="M{ax} 201 h16 m-7 -7 l7 7 l-7 7" fill="none" stroke="{MUTED}" stroke-width="2.4"/>'
        x += w + 26
    return _svg(b + (_note(note) if note else ""), label or " then ".join(i[0] for i in items))


def timeline(points, title="", label=""):
    """points = [(year, text, colour)] along a horizontal line."""
    n = len(points)
    b = f'<line x1="60" y1="210" x2="590" y2="210" stroke="{EDGE}" stroke-width="4" stroke-linecap="round"/>'
    if title:
        b += _t(190, 62, title, 26, INK, 600)
    for i, (yr, txt, col) in enumerate(points):
        x = 80 + i * (490 / max(1, n - 1))
        b += f'<circle cx="{x:.0f}" cy="210" r="11" fill="{col}"/>'
        b += _t(x, 180, yr, 26, col, 700, "middle")
        for j, part in enumerate(txt.split("|")):
            b += _t(x, 248 + j * 24, part, 18, INK, 400, "middle")
    return _svg(b, label or title)


def scorebars(title, rows, note="", label=""):
    """A score-report style chart: rows = [(topic, low, high)] in 0..100 with a pass line at 70."""
    b = _t(190, 58, title, 26, INK, 600)
    x0, x1 = 230, 600
    px = x0 + (x1 - x0) * .7
    y = 100
    for name, lo, hi in rows:
        b += _t(216, y + 21, name, 21, MUTED, anchor="end")
        b += f'<rect x="{x0}" y="{y + 6}" width="{x1 - x0}" height="20" rx="4" fill="{PANEL}"/>'
        col = GREEN if (lo + hi) / 2 >= 70 else (GOLD if (lo + hi) / 2 >= 50 else CORAL)
        b += f'<rect x="{x0 + (x1 - x0) * lo / 100:.0f}" y="{y + 6}" width="{(x1 - x0) * (hi - lo) / 100:.0f}" height="20" rx="4" fill="{col}"/>'
        y += 44
    b += f'<line x1="{px:.0f}" y1="92" x2="{px:.0f}" y2="{y + 4}" stroke="{INK}" stroke-dasharray="5 4" stroke-width="1.6"/>'
    b += _t(px, y + 26, "strong", 16, DIM, anchor="middle")
    return _svg(b + (_note(note) if note else ""), label or title)


def linechart(title, xs, series, callout=None, ymin=0, ymax=100, unit="%", note="", label=""):
    """series = [(name, values, colour)]; callout = (x index, value, text, colour)."""
    x0, x1, yt, yb = 110, 600, 100, 300
    X = lambda i: x0 + i * (x1 - x0) / (len(xs) - 1)
    Y = lambda v: yb - (v - ymin) * (yb - yt) / (ymax - ymin)
    b = _t(190, 58, title, 26, INK, 600)
    for v in range(ymin, ymax + 1, (ymax - ymin) // 4):
        b += f'<line x1="{x0}" y1="{Y(v):.0f}" x2="{x1}" y2="{Y(v):.0f}" stroke="{EDGE}" stroke-width=".8"/>'
        b += _t(x0 - 10, Y(v) + 7, f"{v}{unit}", 19, DIM, anchor="end")
    for i, xl in enumerate(xs):
        if xl:
            b += _t(X(i), yb + 30, xl, 19, DIM, anchor="middle")
    for name, vals, col in series:
        pts = " ".join(f"{X(i):.0f},{Y(v):.0f}" for i, v in enumerate(vals))
        b += f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="4.5" stroke-linejoin="round" stroke-linecap="round"/>'
    if callout:
        i, v, txt, col = callout
        b += f'<circle cx="{X(i):.0f}" cy="{Y(v):.0f}" r="8" fill="{col}"/>' + _t(X(i) - 14, Y(v) - 18, txt, 24, col, 700, "end")
    return _svg(b + (_note(note) if note else ""), label or title)


def quadrant(title, xl, yl, pts, label=""):
    """A 2x2: pts = [(x 0..1, y 0..1, text, colour)]."""
    x0, y0, w, h = 200, 80, 380, 230
    b = _t(190, 58, title, 26, INK, 600)
    b += f'<rect x="{x0 + w / 2}" y="{y0}" width="{w / 2}" height="{h / 2}" fill="{CORAL}" fill-opacity=".14"/>'
    b += f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="none" stroke="{EDGE}"/>'
    b += f'<line x1="{x0 + w / 2}" y1="{y0}" x2="{x0 + w / 2}" y2="{y0 + h}" stroke="{EDGE}"/><line x1="{x0}" y1="{y0 + h / 2}" x2="{x0 + w}" y2="{y0 + h / 2}" stroke="{EDGE}"/>'
    b += _t(x0 + w / 2, y0 + h + 34, xl, 20, MUTED, anchor="middle")
    b += f'<text x="{x0 - 16}" y="{y0 + h / 2}" font-size="20" fill="{MUTED}" text-anchor="middle" transform="rotate(-90 {x0 - 16} {y0 + h / 2})">{_e(yl)}</text>'
    for px, py, txt, col in pts:
        cx, cy = x0 + px * w, y0 + (1 - py) * h
        b += f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="9" fill="{col}"/>' + _t(cx + 14, cy + 7, txt, 20, INK, 600)
    return _svg(b, label or title)


def cards3(title, items, label=""):
    """Three option cards; items = [(name, line, colour)]."""
    b = _t(320, 70, title, 26, INK, 600, "middle") if title else ""
    for i, (name, line, col) in enumerate(items):
        x = 40 + i * 194
        b += _panel(x, 104, 174, 200, r=12)
        b += f'<rect x="{x}" y="104" width="174" height="10" rx="4" fill="{col}"/>'
        for j, part in enumerate(name.split("|")):
            b += _t(x + 87, 162 + j * 30, part, 24, col, 700, "middle")
        for j, part in enumerate(line.split("|")):
            b += _t(x + 87, 248 + j * 26, part, 18, INK, 400, "middle")
    return _svg(b, label or title)


def week_plan(title, weeks, label=""):
    """A planner strip: weeks = [(label, fraction study, fraction practice)] as stacked columns."""
    b = _t(190, 58, title, 26, INK, 600)
    n = len(weeks)
    w = 440 / n
    for i, (lab, a, p) in enumerate(weeks):
        x = 170 + i * w
        ha, hp = 200 * a, 200 * p
        b += f'<rect x="{x + 6:.0f}" y="{300 - ha - hp:.0f}" width="{w - 12:.0f}" height="{hp:.0f}" rx="3" fill="{GOLD}"/>'
        b += f'<rect x="{x + 6:.0f}" y="{300 - ha:.0f}" width="{w - 12:.0f}" height="{ha:.0f}" rx="3" fill="{SKY}"/>'
        if lab:
            b += _t(x + w / 2, 328, lab, 17, DIM, anchor="middle")
    b += f'<rect x="20" y="110" width="20" height="20" rx="4" fill="{SKY}"/>' + _t(48, 127, "Learn", 20, INK)
    b += f'<rect x="20" y="146" width="20" height="20" rx="4" fill="{GOLD}"/>' + _t(48, 163, "Practise", 20, INK)
    return _svg(b, label or title)


# ---------------------------------------------------------------- one picture per post
SPEC = {
    "blog-study-plan": lambda: week_plan("300 hours, planned backwards", [("wk 1", .45, .05), ("", .5, .05), ("", .55, .08), ("", .55, .1), ("", .5, .15), ("", .45, .2), ("", .35, .3), ("", .25, .45), ("", .15, .55), ("exam", .08, .65)],
                                         label="A study plan: learning time falls and practice time rises towards exam day."),
    "blog-level-1-strategy": lambda: doc("LEVEL I · 180 QUESTIONS", "Pace yourself", [("Questions per session", "90"), ("Minutes per session", "135"), ("Time per question", "≈ 90 s")], 2,
                                         label="Level I pacing: 90 questions in 135 minutes per session, about 90 seconds a question."),
    "blog-level-2-item-sets": lambda: doc("LEVEL II · ITEM SET", "Vignette: Harlow Capital", [("Q1  FCFE growth", "A  B  C"), ("Q2  Required return", "A  B  C"), ("Q3  Intrinsic value", "A  B  C"), ("Q4  Sensitivity", "A  B  C")], 2,
                                          note="Illustrative vignette", label="A Level II item set: one case study followed by four multiple-choice questions."),
    "blog-level-3-constructed-response": lambda: doc("LEVEL III · WRITTEN ANSWER", "Justify your answer", [("Command word", "Justify"), ("Answer", "Increase bonds"), ("Reason 1", "Lower risk need"), ("Reason 2", "Shorter horizon")], 0,
                                                     note="Illustrative answer", label="A Level III constructed-response answer: the command word, the answer and two short reasons."),
    "blog-level-3-pathways": lambda: cards3("Level III: choose one pathway", [("Portfolio|Management", "same charter", SKY), ("Private|Markets", "same charter", GOLD), ("Private|Wealth", "same charter", GREEN)],
                                            label="The three Level III pathways: Portfolio Management, Private Markets and Private Wealth, all leading to the same charter."),
    "blog-ethics": lambda: doc("ETHICS · 10–15% OF EVERY LEVEL", "The Standards", [("I", "Professionalism"), ("II", "Integrity of capital markets"), ("III", "Duties to clients"), ("IV", "Duties to employers")], 2,
                                label="The first four groups of the Standards of Professional Conduct; ethics is 10 to 15 per cent of every level."),
    "blog-mock-exams": lambda: doc("MOCK EXAM · ERROR LOG", "Why each mark was lost", [("Q14  FSA", "misread"), ("Q31  Fixed income", "formula"), ("Q52  Ethics", "rushed"), ("Q77  Derivatives", "concept")], 3,
                                    note="Illustrative log", label="An error log after a mock exam: each wrong answer with the reason it was missed."),
    "blog-choosing-prep-materials": lambda: checklist("Before you buy", ["Know your weakest topic", "Enough practice questions", "At least two full mocks", "Fits your schedule"],
                                                      label="A checklist for choosing study materials: start from your weakest topic, enough practice questions, full mocks and a schedule you can keep."),
    "blog-exam-day": lambda: checklist("Exam day checklist", ["Passport", "Approved calculator", "Clear water bottle", "Phone in the locker"],
                                       label="Exam day checklist: passport, approved calculator, clear water bottle, phone in the locker."),
    "blog-first-principles-method": lambda: linechart("What you still know", ["exam", "", "3 mo", "", "6 mo"], [("Memorised", [100, 62, 44, 36, 30], CORAL), ("Understood", [100, 92, 88, 85, 84], SKY)],
                                                      (4, 84, "understood", SKY), note="Illustrative", label="Illustrative forgetting curves: memorised material fades within months, understood material stays."),
    "blog-cfa-requirements": lambda: checklist("Who can register", ["Bachelor's degree, or", "≤ 23 months to graduation, or", "4,000 hours work + study", "International passport"],
                                               label="CFA requirements: a bachelor's degree, being within 23 months of graduating, or 4,000 hours of work and study, plus an international passport."),
    "blog-cfa-salary": lambda: bars("CFA salary by country (US$)", [("Switzerland", 158, "158k", GOLD), ("United States", 110, "110k", SKY), ("Hong Kong", 101, "101k", SKY), ("Singapore", 89, "89k", SKY), ("United Kingdom", 81, "81k", SKY)],
                                    note="PayScale average base, Nov 2026", label="Average base salary of people with the CFA: Switzerland 158,000, US 110,000, Hong Kong 101,000, Singapore 89,000, UK 81,000 US dollars."),
    "blog-cfa-total-cost": lambda: doc("CFA PROGRAM · EXAM FEES (USD)", "Early registration", [("Level I", "1,140"), ("Level II", "1,140"), ("Level III", "1,240"), ("Total, three exams", "3,520")], 3, ("Standard", "4,570", SKY),
                                       label="CFA exam fees at early registration: 1,140, 1,140 and 1,240 US dollars, 3,520 in total; 4,570 at the standard rate."),
    "blog-how-long-cfa": lambda: steps([("Level I", "~300 hours", SKY), ("Level II", "~300 hours", SKY), ("Level III", "~300 hours", SKY), ("Charter", "4,000 h work", GOLD)], "Most candidates: 2 to 4 years",
                                       label="The route to the charter: three exams of about 300 study hours each, then 4,000 hours of work experience; most candidates take two to four years."),
    "blog-cfa-results": lambda: scorebars("Your score report", [("Ethics", 62, 82), ("Quant", 48, 70), ("FSA", 30, 52), ("Fixed income", 55, 78), ("Equity", 60, 85)],
                                          note="Illustrative result", label="An illustrative CFA score report: performance range by topic against a strong-performance line."),
    "blog-is-cfa-worth-it": lambda: checklist("Worth it if you want", ["A research or portfolio role", "Credibility in any country", "To keep working while studying", "Depth in investing"],
                                              label="The CFA is worth it if you want a research or portfolio role, credibility across countries, to keep working while studying, and depth in investing."),
    "blog-why-cfa-is-hard": lambda: bars("Pass rates, August 2026", [("Level I", 43, "43%", CORAL), ("Level II", 45, "45%", GOLD), ("Level III", 47, "47%", SKY)],
                                         note="Source: CFA Institute", label="CFA pass rates in August 2026: Level I 43 per cent, Level II 45 per cent, Level III 47 per cent."),
    "blog-cfa-level-differences": lambda: cards3("Three levels, three skills", [("Level I", "tools|180 questions", SKY), ("Level II", "valuation|item sets", GOLD), ("Level III", "portfolios|written answers", GREEN)],
                                                 label="How the three CFA levels differ: Level I tests tools, Level II valuation in item sets, Level III portfolios with written answers."),
    "blog-cfa-vs-frm": lambda: versus(("CFA", SKY), ("FRM", CORAL), [("3 exams", "2 exams"), ("~900 hours", "~480 hours"), ("investments", "risk")],
                                      label="CFA versus FRM: three exams and about 900 study hours for investments, against two exams and about 480 hours for risk."),
    "blog-cfa-vs-mba": lambda: versus(("CFA", SKY), ("MBA", GOLD), [("deep: investing", "broad: business"), ("keep working", "career reset"), ("exam fees", "tuition")],
                                      label="CFA versus MBA: depth in investing while you keep working, against a broad business degree, a network and a career reset."),
    "blog-cfa-vs-cpa-cfp-acca": lambda: doc("QUALIFICATIONS COMPARED", "What each one is for", [("CFA", "investments"), ("CPA / CA", "accounting, audit"), ("ACCA", "accounting, audit"), ("CFP", "personal planning")], 0,
                                             label="What each qualification is for: CFA investments, CPA and CA accounting and audit, ACCA accounting and audit, CFP personal financial planning."),
    "blog-cfa-level-1-formula-sheet": lambda: formulas("LEVEL I FORMULA SHEET", [("PV = FV / (1 + r)ⁿ", SKY), ("ROE = NI/S × S/A × A/E", GOLD), ("%ΔP ≈ −D × Δy", GREEN)],
                                                       label="Level I formulas: present value, the DuPont formula for return on equity, and the duration price change."),
    "blog-cfa-calculator-settings": lambda: calculator("DEC = 9", "FORMAT", [("N", SKY), ("I/Y", SKY), ("PV", SKY), ("PMT", SKY), ("FV", SKY), ("CPT", GOLD), ("2ND", GOLD), ("ENTER", "#33445E"), ("7", "#33445E"), ("8", "#33445E"), ("9", "#33445E"), ("÷", "#33445E")],
                                                       label="A financial calculator set to nine decimal places for the CFA exam."),
    "blog-cfa-self-study": lambda: checklist("Studying on your own", ["A week-by-week plan", "Many practice questions", "Full mock exams", "A way to get unstuck"],
                                             label="What self-study needs: a plan, practice questions, full mock exams and a way to get unstuck."),
    "blog-ba-ii-plus-calculator-guide": lambda: calculator("−783.53", "PV", [("N", SKY), ("I/Y", SKY), ("PV", GOLD), ("PMT", SKY), ("FV", SKY), ("CPT", GOLD), ("2ND", GOLD), ("ENTER", "#33445E"), ("5", "#33445E"), ("0", "#33445E"), ("+/-", "#33445E"), ("=", "#33445E")],
                                                           note="N = 5, I/Y = 5, FV = 1,000", label="A financial calculator computing the present value of 1,000 in five years at 5 per cent: minus 783.53."),
    "blog-cfa-jobs-salaries": lambda: bars("US median base pay", [("CIO", 190, "190k", GOLD), ("Investment manager", 119, "119k", SKY), ("Portfolio manager", 107, "107k", SKY), ("Investment analyst", 80, "80k", SKY), ("Credit analyst", 64, "64k", SKY)],
                                           note="PayScale, Nov 2026", label="US median base pay by role: chief investment officer 190,000, investment manager 119,000, portfolio manager 107,000, investment analyst 80,000, credit analyst 64,000 dollars."),
    "blog-cfa-roi": lambda: bars("Exam fees in months of pay", [("US analyst", .5, "≈ 2 weeks", SKY), ("India analyst", 5, "≈ 5 months", GOLD), ("India, charterholder", 1.1, "≈ 1 month", GREEN)],
                                 label="The 3,520 dollars of exam fees in pay: about two weeks for a US analyst, about five months for an Indian analyst, just over a month for a new Indian charterholder."),
    "blog-cfa-time-to-pass": lambda: steps([("18–24 mo", "well prepared", GREEN), ("3 years", "half of all|candidates", GOLD), ("Longer", "with retakes", CORAL)], "Time to pass all three exams",
                                           label="Time to pass all three exams: 18 to 24 months when well prepared; half of candidates finish within three years."),
    "blog-hardest-cfa-topics": lambda: quadrant("Where marks are lost", "weight in the exam", "difficulty", [(.86, .86, "FSA", CORAL), (.6, .62, "Fixed income", CORAL), (.3, .7, "Derivatives", GOLD), (.75, .3, "Ethics", SKY), (.25, .25, "Economics", GREEN)],
                                                label="Level I topics placed by weight and difficulty: financial statements and fixed income are both heavy and hard."),
    "blog-ready-for-cfa-level-1": lambda: scorebars("Your self-check", [("Statistics", 55, 80), ("Compounding", 70, 92), ("Accounting", 35, 58), ("Economics", 50, 72), ("Markets", 62, 84)],
                                                    note="Illustrative score", label="A self-check score by area before Level I: statistics, compounding, accounting, economics and markets."),
    "blog-cfa-for-engineers": lambda: bars("Where an engineer starts", [("Quant", 90, "strong", GREEN), ("Derivatives", 70, "good", SKY), ("Economics", 40, "new", GOLD), ("Accounting", 25, "new", CORAL)],
                                           note="Typical starting point", label="Where an engineer usually starts: strong in quantitative methods, newest to economics and accounting."),
    "blog-cfa-any-background": lambda: cards3("Any degree qualifies", [("Commerce", "accounting first", SKY), ("Science", "markets first", GOLD), ("Law · Arts", "maths first", GREEN)],
                                              label="Any background qualifies for the CFA: what commerce, science, law and arts graduates usually need to study first."),
    "blog-cfa-level-1-job": lambda: doc("CURRICULUM VITAE", "Certifications", [("CFA Program", "Level I passed"), ("Year", "2026"), ("Next", "Level II candidate"), ("Skills", "Excel · Python")], 0,
                                        note="Illustrative CV", label="A CV line showing CFA Program Level I passed, the correct way to describe it."),
    "blog-cipm-and-cfa-institute-programs": lambda: cards3("CFA Institute programs", [("CFA", "3 exams|investment analysis", SKY), ("CIPM", "2 exams|performance", GOLD), ("Certificates", "short courses|one topic", GREEN)],
                                                           label="CFA Institute programs: the CFA charter with three exams, the CIPM with two exams on performance measurement, and short certificates."),
    "blog-cfa-study-order": lambda: steps([("Quant", "first", SKY), ("Economics", "then", SKY), ("FSA", "then", GOLD), ("Equity · FI", "build on it", GREEN)], "Level I: study in this order",
                                          label="A Level I study order: quantitative methods and economics first, then financial statements, then equity and fixed income."),
    "blog-history-of-cfa": lambda: timeline([("1945", "the idea|is proposed", DIM), ("1963", "first exam|284 candidates", GOLD), ("2021", "computer-|based tests", SKY), ("2026", "global|standard", GREEN)], "",
                                            label="CFA history: proposed in 1945, first exam in 1963 with 284 candidates, computer-based testing from 2021."),
    "blog-why-cfa-is-prestigious": lambda: checklist("Why it is respected", ["Fewer than half pass", "Broad and deep syllabus", "Ethics pledge every year", "Master's level in 12 markets"],
                                                     label="Why the charter is respected: under half pass each exam, a broad syllabus, a yearly ethics pledge and master's-level recognition in twelve markets."),
    "blog-failed-cfa-level-1": lambda: steps([("Diagnose", "score|report", CORAL), ("Re-learn", "weak|topics", GOLD), ("Practise", "mixed|questions", SKY), ("Mocks", "exam|timing", GREEN)], "Retake plan",
                                             label="A retake plan after failing Level I: diagnose with the score report, re-learn weak topics, practise mixed questions, sit mocks."),
    "blog-level-3-last-month": lambda: calendar("February 2027", 28, 0, {18: ("Level III|exam window|18–21 Feb", GOLD), 19: ("", GOLD), 20: ("", GOLD), 21: ("", GOLD)},
                                                label="February 2027 calendar: the Level III exam window runs from 18 to 21 February."),
    "blog-cfa-level-2-formula-sheet": lambda: formulas("LEVEL II FORMULA SHEET", [("V₀ = D₁ / (r − g)", SKY), ("FCFE = FCFF − Int(1 − t) + NB", GOLD), ("V₀ = B₀ + Σ RIₜ / (1 + r)ᵗ", GREEN)],
                                                       label="Level II formulas: the Gordon growth model, free cash flow to equity, and residual income valuation."),
    "blog-cfa-level-3-formula-sheet": lambda: formulas("LEVEL III FORMULA SHEET", [("Sharpe = (Rₚ − Rf) / σₚ", SKY), ("Uₘ = E(Rₘ) − 0.005λσ²ₘ", GOLD), ("FV = (1 + r)ⁿ(1 − tₙ)", GREEN)],
                                                       label="Level III formulas: the Sharpe ratio, risk-adjusted utility for asset allocation, and after-tax growth in a tax-deferred account."),
    "blog-cfa-results-dates": lambda: calendar("January 2027", 31, 4, {12: ("Level I results", SKY), 14: ("Level II results", GOLD)}, "November 2026 exams",
                                               label="January 2027 calendar: Level I results on 12 January and Level II results on 14 January."),
    "blog-how-long-is-cfa-exam": lambda: steps([("135 min", "session 1", SKY), ("31 min", "optional break", DIM), ("135 min", "session 2", SKY)], "Level I on exam day",
                                               label="Level I on exam day: a 135-minute session, an optional 31-minute break, and a second 135-minute session."),
    "blog-cfa-salary-by-level": lambda: bars("United States, median base", [("Level I–II roles", 80, "$64k–80k", SKY), ("Level III roles", 107, "$102k–107k", GOLD), ("Senior charterholder", 119, "$119k+", GREEN)],
                                             note="PayScale, Nov 2026", label="US median base pay by CFA stage: 64,000 to 80,000 dollars in analyst roles, 102,000 to 107,000 in manager roles, 119,000 and more for investment managers."),
    "blog-cfa-level-3-errata": lambda: checklist("LEVEL III ERRATA, 2027", ["Find the notice for your level", "Check new entries every month", "Rework corrected solutions", "Report an error you find"],
                                               label="A checklist for the CFA Level III errata: find the notice for your level, check new entries every month, rework corrected solutions, and report an error you find."),
}


def picture(slug):
    f = SPEC.get(slug)
    return f() if f else None
