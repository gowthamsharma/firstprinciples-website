"""The home-page scene that explains first-principles learning.

Macaulay duration is typeset as a formula, broken into the three facts it rests on, rebuilt as a picture
(cash flows, discounted, balanced on a fulcrum), and written back as the formula. Every moving element
carries keyframes in data-k: "u,x,y,s,o,sy;..." where u is the scene's progress (0 to 1). Scrolling chooses
one of the rest points in data-rest; site.js then plays the movement to that point (it never stops halfway).
Two layouts: wide (row of three boxes) and narrow (stacked). The formula uses KaTeX's fonts (fp-math)."""

INK, SOFT, DIM, RULE = "#E9EDF2", "#BAC4CF", "#8D98A5", "#3A4757"
TEAL, BLUE, CORAL = "#78C2AE", "#7AAED6", "#E07F73"

# progress marks
BREAK0, BREAK1 = 0.05, 0.20          # formula breaks into the three facts (boxes sit high)
GROW0, GROW1 = 0.31, 0.41            # boxes drop to the bottom; cash flows appear
DISC0, DISC1 = 0.45, 0.54            # discounted to today
BAL0, BAL1 = 0.57, 0.67              # fulcrum finds the balance point
BACK0, BACK1 = 0.71, 0.81            # pieces return as the formula
REUSE0, REUSE1 = 0.81, 0.88          # each fact shown being reused at later levels
REST = [0, BREAK1, GROW1, DISC1, BAL1, 1]

CF = [5, 5, 5, 5, 105]
Y = 0.05
PV = [c / (1 + Y) ** (t + 1) for t, c in enumerate(CF)]
D = sum((t + 1) * v for t, v in enumerate(PV)) / sum(PV)       # 4.55 years (Macaulay duration)
P5 = sum(PV)
P6 = sum(c / 1.06 ** (t + 1) for t, c in enumerate(CF))
import math
CROSS = math.log(P5 / P6) / math.log(1.06 / 1.05)          # 4.54 years: where the coupon effect has offset the capital effect

LAYOUTS = {
    "wide": dict(W=1200, H=610, fc=(560, 250), fs=0.95, tf=19, rf=17, up=265,
                 bins=[(40, 440, 360, 160), (420, 440, 360, 160), (800, 440, 360, 160)],
                 ax=(270, 108, 120, 52), mini=(1075, 215, 0.42), lab=(30, 52, 230), lf=19),
    "narrow": dict(W=600, H=1000, fc=(330, 210), fs=0.9, tf=27, rf=21, up=250,
                   bins=[(14, 470, 572, 166), (14, 648, 572, 166), (14, 826, 572, 166)],
                   ax=(70, 92, 120, 48), mini=(300, 56, 0.42), lab=(300, 380, 0), lf=22),
}

F = 40                                 # formula font size (before the layout scale)
M = 'font-family="fp-math-main, KaTeX_Main, \'Times New Roman\', serif"'
I = 'font-family="fp-math-italic, KaTeX_Math, \'Times New Roman\', serif" font-style="italic"'
S2 = 'font-family="fp-math-size2, KaTeX_Size2, \'Times New Roman\', serif"'


def _cf(col):
    return (f'<text x="0" y="0" text-anchor="middle" dominant-baseline="central" font-size="{F}" fill="{col}" {I}>CF'
            f'<tspan font-size="{F * .65:.0f}" dy="{F * .28:.0f}">t</tspan></text>')


def _disc(col):
    """The discount factor's lower half: a fraction bar over (1+y)^t. Its numerator is the CF above it."""
    return (f'<line x1="-58" y1="0" x2="58" y2="0" stroke="{col}" stroke-width="1.8"/>'
            f'<text x="0" y="{F * .62:.0f}" text-anchor="middle" dominant-baseline="central" font-size="{F}" fill="{col}" {M}>(1+'
            f'<tspan {I}>y</tspan>)<tspan font-size="{F * .65:.0f}" dy="{-F * .38:.0f}" {I}>t</tspan></text>')


def _one(col):
    return f'<text x="0" y="{-F * .58:.0f}" text-anchor="middle" dominant-baseline="central" font-size="{F}" fill="{col}" {M}>1</text>'


def _sym(s, col, font=M, size=F):
    return f'<text x="0" y="0" text-anchor="middle" dominant-baseline="central" font-size="{size}" fill="{col}" {font}>{s}</text>'


# (markup, bin, dx, dy) at formula size, relative to the formula centre; the main fraction bar is at y=0
def tokens():
    c = [TEAL, BLUE, CORAL]
    num_y, den_y = -62, 52
    return [
        (_sym('<tspan ' + I + '>D</tspan> =', CORAL), 2, -250, 0),
        (_sym("∑", CORAL, S2, F * 1.25), 2, -124, num_y + 6),
        (_sym("t", CORAL, I), 2, -84, num_y),
        (_sym("·", CORAL), 2, -62, num_y),
        (_cf(TEAL), 0, 10, num_y - 24),
        (_disc(BLUE), 1, 10, num_y),
        (_sym("∑", CORAL, S2, F * 1.25), 2, -56, den_y + 30),
        (_cf(TEAL), 0, 40, den_y),
        (_disc(BLUE), 1, 40, den_y + 24),
    ]


BIN_TITLES = [("A bond is coupons along the way", "and the principal at the end."), ("When yields rise, money later", "is worth less: the price falls."), ("Coupons reinvested at a higher", "yield earn more every year.")]
REUSE = ["Level II: a swap is two bonds' cash flows.", "Every level: price change ≈ −duration × Δy.", "Level III: hold for the duration to immunise."]
BIN_COL = [TEAL, BLUE, CORAL]


def _k(frames):
    return ";".join(",".join(f"{v:.3f}".rstrip("0").rstrip(".") for v in f) for f in frames)


def scene_svg(name):
    L = LAYOUTS[name]
    W, H = L["W"], L["H"]
    cx, cy = L["fc"]
    fs = L["fs"]
    mx, my, ms = L["mini"]
    up = L["up"]                      # how far the boxes sit above their final place while the picture is empty
    lift0, lift1 = GROW0 - .07, GROW0 - .005
    out = [f'<svg class="fps-svg fps-{name}" viewBox="0 0 {W} {H}" role="img" aria-label="Macaulay duration broken into three facts: '
           f'when yields rise from 5% to 6% the price of a 5-year 5% bond falls 4.2 today, and the higher coupon income reinvested at 6% '
           f'wins the loss back; the two effects cancel after 4.55 years, which is the duration.">']
    # the three facts
    for b, (x, y, w, h) in enumerate(L["bins"]):
        col = BIN_COL[b]
        t1, t2 = BIN_TITLES[b]
        out.append(f'<g data-k="{_k([(0, 0, -up, 1, 0, 1), (BREAK0 + .03, 0, -up, 1, 0, 1), (BREAK0 + .10, 0, -up, 1, 1, 1), (lift0, 0, -up, 1, 1, 1), (lift1, 0, 0, 1, 1, 1), (1, 0, 0, 1, 1, 1)])}">'
                   f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#18263A" stroke="{col}" stroke-opacity=".55"/>'
                   f'<rect x="{x}" y="{y}" width="6" height="{h}" rx="3" fill="{col}"/>'
                   f'<text x="{x + 24}" y="{y + 40}" font-size="{L["tf"]}" font-weight="700" fill="{INK}">{t1}</text>'
                   f'<text x="{x + 24}" y="{y + 40 + L["tf"] * 1.25:.0f}" font-size="{L["tf"]}" font-weight="700" fill="{INK}">{t2}</text></g>')
        out.append(f'<text data-k="{_k([(0, 0, 0, 1, 0, 1), (REUSE0, 0, 0, 1, 0, 1), (REUSE1, 0, 0, 1, 1, 1), (1, 0, 0, 1, 1, 1)])}" '
                   f'x="{x + 24}" y="{y + h - 32}" font-size="{L["rf"]}" font-style="italic" fill="{col}">{REUSE[b]}</text>')
    # the picture: yields rise 5% -> 6%. Net gain or loss against no change, held for H years:
    # the price falls today (capital effect); higher coupon income claws it back (coupon effect); they cancel at the duration.
    x0, step, y0, unit = L["ax"]
    X = lambda t: x0 + t * step
    vis = lambda a, b_: [(0, 0, 0, 1, 0, 1), (a, 0, 0, 1, 0, 1), (b_, 0, 0, 1, 1, 1), (1, 0, 0, 1, 1, 1)]
    ly_years = y0 + 4.4 * unit + 26
    out.append(f'<g data-k="{_k(vis(GROW0 - .03, GROW0 + .01))}"><line x1="{X(0) - 30}" y1="{y0}" x2="{X(5) + 30}" y2="{y0}" stroke="{SOFT}" stroke-width="2"/>'
               f'<text x="{X(0) - 30}" y="{y0 - 10}" text-anchor="start" font-size="14" fill="{DIM}">0 = no change in yields</text>'
               + "".join(f'<text x="{X(t)}" y="{ly_years:.0f}" text-anchor="middle" font-size="15" fill="{DIM}">{"today" if t == 0 else f"year {t}"}</text>' for t in range(0, 6)) + '</g>')
    bw = step * .3
    for i in range(11):
        hz = i / 2
        net = P6 * 1.06 ** hz - P5 * 1.05 ** hz
        hgt = abs(net) * unit
        col = CORAL if net < 0 else TEAL
        a0 = GROW0 if i == 0 else DISC0 + (i - 1) * .0075
        a1 = (GROW1 - .02) if i == 0 else a0 + .025
        rect = (f'<rect x="{-bw / 2:.1f}" y="0" width="{bw:.1f}" height="{hgt:.1f}" rx="2" fill="{col}"/>' if net < 0 else
                f'<rect x="{-bw / 2:.1f}" y="{-hgt:.1f}" width="{bw:.1f}" height="{hgt:.1f}" rx="2" fill="{col}"/>')
        out.append(f'<g data-k="{_k([(0, X(hz), y0, 1, 0, 0), (a0 - .002, X(hz), y0, 1, 0, 0), (a0, X(hz), y0, 1, 1, .001), (a1, X(hz), y0, 1, 1, 1), (1, X(hz), y0, 1, 1, 1)])}">{rect}</g>')
    xd = X(CROSS)
    out.append(f'<g data-k="{_k([(0, X(0), y0, 1, 0, 1), (BAL0, X(0), y0, 1, 0, 1), (BAL0 + .02, X(0), y0, 1, 1, 1), (BAL1, xd, y0, 1, 1, 1), (1, xd, y0, 1, 1, 1)])}">'
               f'<path d="M0 3 L-13 26 L13 26 Z" fill="{INK}"/></g>')
    out.append(f'<line data-k="{_k(vis(BAL1 - .01, BAL1 + .02))}" x1="{xd:.1f}" y1="{y0 - 40}" x2="{xd:.1f}" y2="{ly_years - 18:.0f}" stroke="{INK}" stroke-opacity=".5" stroke-dasharray="4 5"/>')
    lx, ly, lw = L["lab"]
    anchor = "start" if lw else "middle"
    labs = [(GROW0, DISC0, ["Yields rise from 5% to 6%.", "The price falls 4.2 today."]),
            (DISC0, BAL0, ["Higher coupons, reinvested", "at 6%, claw the loss back."]),
            (BAL0, 1.01, [f"The two cancel after {D:.2f} years.", "That is the duration."])]
    for a, b_, lines in labs:
        out.append(f'<g data-k="{_k([(0, 0, 0, 1, 0, 1), (a, 0, 0, 1, 0, 1), (a + .03, 0, 0, 1, 1, 1), (b_ - .02, 0, 0, 1, 1, 1), (min(b_, 1), 0, 0, 1, 0 if b_ <= 1 else 1, 1)])}">'
                   + "".join(f'<text x="{lx}" y="{ly + i * 27}" text-anchor="{anchor}" font-size="{L["lf"]}" font-weight="700" fill="{INK if i == 0 else SOFT}">{t}</text>' for i, t in enumerate(lines)) + '</g>')
    # main fraction bar
    out.append(f'<g data-k="{_k([(0, cx, cy, fs, 1, 1), (BREAK0, cx, cy, fs, 1, 1), (BREAK0 + .06, cx, cy, fs, 0, 1), (BACK0 + .04, mx, my, fs * ms, 0, 1), (BACK1, mx, my, fs * ms, 1, 1), (1, mx, my, fs * ms, 1, 1)])}">'
               f'<line x1="-170" y1="0" x2="160" y2="0" stroke="{SOFT}" stroke-width="2"/></g>')
    # the pieces of the formula
    toks = tokens()
    counts = [0, 0, 0]
    per_bin = [sum(1 for t in toks if t[1] == b) for b in range(3)]
    for markup, b, dx, dy in toks:
        bx_, by_, bw, bh = L["bins"][b]
        k = counts[b]
        counts[b] += 1
        tx = bx_ + 30 + (bw - 60) * (k + 0.5) / per_bin[b]
        ty = by_ + bh - 42 - (8 if b == 1 else 0)
        bs = 0.62 if b == 1 else 0.72
        fx, fy = cx + dx * fs, cy + dy * fs
        mxx, myy = mx + dx * fs * ms, my + dy * fs * ms
        frames = [(0, fx, fy, fs, 1, 1), (BREAK0, fx, fy, fs, 1, 1), (BREAK1, tx, ty - up, bs, 1, 1), (lift0, tx, ty - up, bs, 1, 1),
                  (lift1, tx, ty, bs, 1, 1), (BACK0, tx, ty, bs, 1, 1), (BACK1, mxx, myy, fs * ms, 1, 1), (1, mxx, myy, fs * ms, 1, 1)]
        out.append(f'<g data-k="{_k(frames)}">{markup}</g>')
        if b == 1:   # inside its box the discount factor reads 1/(1+y)^t, so a "1" appears above the bar
            ones = [(0, fx, fy, fs, 0, 1), (BREAK0 + .08, (fx + tx) / 2, (fy + ty - up) / 2, (fs + bs) / 2, 0, 1)] + \
                   [(BREAK1, tx, ty - up, bs, 1, 1), (lift0, tx, ty - up, bs, 1, 1), (lift1, tx, ty, bs, 1, 1), (BACK0, tx, ty, bs, 1, 1),
                    (BACK0 + .03, tx + (mxx - tx) * .3, ty + (myy - ty) * .3, bs, 0, 1), (1, mxx, myy, fs * ms, 0, 1)]
            out.append(f'<g data-k="{_k(ones)}">{_one(BLUE)}</g>')
    out.append("</svg>")
    return "".join(out)


STEPS = [(0.0, "Memorise", "Most students memorise this formula.", "Macaulay duration, from Level I fixed income. Learned by heart, it is gone in a few weeks."),
         (BREAK0, "Break down", "Break it into facts you know are true.", "Three plain facts, each one you could explain to a friend."),
         (GROW0, "Rebuild", "Rebuild it from those facts, one step at a time.", "Yields rise: the price falls today, and higher coupon income wins it back. Where the two cancel is the duration."),
         (BACK0, "Reuse", "Now the formula is just the picture, written down.", "The same three facts carry you through Level II and Level III.")]


def scene_html():
    caps = "".join(f'<div class="fps-cap{" on" if i == 0 else ""}" data-u="{u}"><p class="fps-big">{big}</p><p class="fps-small">{small}</p></div>'
                   for i, (u, lab, big, small) in enumerate(STEPS))
    steps = "".join(f'<li data-u="{u}"{" class=on" if i == 0 else ""}>{lab}</li>' for i, (u, lab, big, small) in enumerate(STEPS))
    rest = ",".join(f"{r:g}" for r in REST)
    return f"""<section class="fps" id="method" aria-labelledby="fps-h" data-rest="{rest}"><div class="fps-pin"><div class="wrap fps-in">
  <div class="fps-head">
    <h2 id="fps-h">See first-principles learning in action.</h2>
    <ol class="fps-steps">{steps}</ol>
  </div>
  <div class="fps-body">
    <div class="fps-caps">{caps}</div>
    <div class="fps-stage">{scene_svg("wide")}{scene_svg("narrow")}</div>
  </div>
</div></div><div class="fps-explain"><h3>From a formula to an idea.</h3><p>Macaulay duration is the weighted-average time until a bond's cash flows arrive. The weights are their present values divided by the bond price. Instead of memorising the formula, understand these three building blocks and reconstruct it yourself.</p><div class="method-steps"><div><strong>01 — Cash flows</strong><span>Identify what the bond pays and when.</span></div><div><strong>02 — Present value</strong><span>Discount each payment to today.</span></div><div><strong>03 — Weighted time</strong><span>Weight each payment date by its share of the bond's price.</span></div></div></div></section>"""
