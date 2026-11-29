"""The home-page scene that explains first-principles learning, driven by scrolling.

Macaulay duration is shown as a formula, broken into the three facts it rests on, rebuilt as a picture
(cash flows, discounted, balanced on a fulcrum), and written back as the formula. Every moving element
carries keyframes in data-k: "u,x,y,s,o,sy;..." where u is scroll progress through the section (0 to 1).
site.js interpolates between keyframes. Two layouts: wide (row of three boxes) and narrow (stacked)."""

INK, SOFT, DIM, RULE = "#E9EDF2", "#BAC4CF", "#8D98A5", "#3A4757"
TEAL, BLUE, CORAL = "#78C2AE", "#7AAED6", "#E07F73"

# time marks (scroll progress)
BREAK0, BREAK1 = 0.20, 0.36          # formula breaks into the three facts
GROW0, GROW1 = 0.44, 0.54            # cash flows appear
DISC0, DISC1 = 0.58, 0.66            # discounted to today
BAL0, BAL1 = 0.69, 0.77              # fulcrum finds the balance point
BACK0, BACK1 = 0.80, 0.88            # pieces return as the formula
REUSE0, REUSE1 = 0.88, 0.95          # each fact shown being reused at later levels

CF = [5, 5, 5, 5, 105]
Y = 0.05
PV = [c / (1 + Y) ** (t + 1) for t, c in enumerate(CF)]
D = sum((t + 1) * v for t, v in enumerate(PV)) / sum(PV)       # 4.55 years

LAYOUTS = {
    "wide": dict(W=1200, H=610, fc=(600, 250), fs=1.0, tf=21, rf=18,
                 bins=[(40, 440, 360, 160), (420, 440, 360, 160), (800, 440, 360, 160)],
                 ax=(230, 118, 370, 2.6), mini=(1060, 215, 0.36), lab=(40, 150, 230)),
    "narrow": dict(W=600, H=910, fc=(318, 210), fs=0.82, tf=27, rf=21,
                   bins=[(14, 470, 572, 136), (14, 618, 572, 136), (14, 766, 572, 136)],
                   ax=(50, 96, 360, 2.4), mini=(300, 52, 0.36), lab=(300, 416, 0)),
}

# (text, bin, dx, dy) relative to the formula centre, at formula size
TOKENS = [("D =", 2, -330, 18), ("Σ", 2, -205, -46), ("t", 2, -140, -46), ("×", 2, -95, -46), ("CFₜ", 0, -20, -46), ("÷ (1+y)ᵗ", 1, 165, -46),
          ("Σ", 2, -120, 78), ("CFₜ", 0, -40, 78), ("÷ (1+y)ᵗ", 1, 135, 78)]
BIN_TITLES = [("A bond is just a list", "of cash flows."), ("Money later is worth less", "than money today."), ("An average weights each value", "by its share of the total.")]
REUSE = ["Level II: a swap is two bonds' cash flows.", "Every level: every valuation discounts.", "Level III: match a liability's duration."]
BIN_COL = [TEAL, BLUE, CORAL]


def _k(frames):
    return ";".join(",".join(f"{v:.3f}".rstrip("0").rstrip(".") for v in f) for f in frames)


def scene_svg(name):
    L = LAYOUTS[name]
    W, H = L["W"], L["H"]
    cx, cy = L["fc"]
    fs = L["fs"]
    mx, my, ms = L["mini"]
    out = [f'<svg class="fps-svg fps-{name}" viewBox="0 0 {W} {H}" role="img" aria-label="Macaulay duration broken into three facts: '
           f'a bond is a list of cash flows, money later is worth less, and an average weights each value. Rebuilt as a picture, the discounted '
           f'cash flows balance at 4.55 years, which is the duration.">']
    # boxes for the three facts
    for b, (x, y, w, h) in enumerate(L["bins"]):
        col = BIN_COL[b]
        t1, t2 = BIN_TITLES[b]
        out.append(f'<g data-k="{_k([(0, 0, 0, 1, 0, 1), (BREAK0 + .04, 0, 0, 1, 0, 1), (BREAK0 + .10, 0, 0, 1, 1, 1), (1, 0, 0, 1, 1, 1)])}">'
                   f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#18263A" stroke="{col}" stroke-opacity=".55"/>'
                   f'<rect x="{x}" y="{y}" width="6" height="{h}" rx="3" fill="{col}"/>'
                   f'<text x="{x + 24}" y="{y + 40}" font-size="{L["tf"]}" font-weight="700" fill="{INK}">{t1}</text>'
                   f'<text x="{x + 24}" y="{y + 40 + L["tf"] * 1.25:.0f}" font-size="{L["tf"]}" font-weight="700" fill="{INK}">{t2}</text></g>')
        out.append(f'<text data-k="{_k([(0, 0, 0, 1, 0, 1), (REUSE0, 0, 0, 1, 0, 1), (REUSE1, 0, 0, 1, 1, 1), (1, 0, 0, 1, 1, 1)])}" '
                   f'x="{x + 24}" y="{y + h - 32}" font-size="{L["rf"]}" font-style="italic" fill="{col}">{REUSE[b]}</text>')
    # bars: the picture
    x0, step, ay, unit = L["ax"]
    X = lambda t: x0 + t * step
    vis = lambda a, b_: [(0, 0, 0, 1, 0, 1), (a, 0, 0, 1, 0, 1), (b_, 0, 0, 1, 1, 1), (1, 0, 0, 1, 1, 1)]
    out.append(f'<g data-k="{_k(vis(GROW0 - .05, GROW0))}"><line x1="{x0 - 10}" y1="{ay}" x2="{X(5) + 40}" y2="{ay}" stroke="{SOFT}" stroke-width="2"/>'
               + "".join(f'<text x="{X(t)}" y="{ay + 26}" text-anchor="middle" font-size="16" fill="{DIM}">year {t}</text>' for t in range(1, 6)) + '</g>')
    for t in range(5):
        h = CF[t] * unit
        r = PV[t] / CF[t]
        bx = X(t + 1)
        # ghost of the undiscounted cash flow
        out.append(f'<rect data-k="{_k(vis(DISC0, DISC0 + .03))}" x="{bx - 22}" y="{ay - h}" width="44" height="{h}" fill="none" stroke="{TEAL}" stroke-opacity=".45" stroke-dasharray="5 5"/>')
        out.append(f'<g data-k="{_k([(0, bx, ay, 1, 0, 0), (GROW0 - .005, bx, ay, 1, 0, 0), (GROW0, bx, ay, 1, 1, 0.001), (GROW1, bx, ay, 1, 1, 1), (DISC0, bx, ay, 1, 1, 1), (DISC1, bx, ay, 1, 1, r), (1, bx, ay, 1, 1, r)])}">'
                   f'<rect x="-22" y="{-h}" width="44" height="{h}" rx="3" fill="{TEAL}"/></g>')
    # fulcrum
    xd = X(D)
    out.append(f'<g data-k="{_k([(0, X(0.4), ay, 1, 0, 1), (BAL0, X(0.4), ay, 1, 0, 1), (BAL0 + .02, X(0.4), ay, 1, 1, 1), (BAL1, xd, ay, 1, 1, 1), (1, xd, ay, 1, 1, 1)])}">'
               f'<path d="M0 2 L-16 30 L16 30 Z" fill="{CORAL}"/></g>')
    # one label slot, three captions in turn
    lx, ly, lw = L["lab"]
    anchor = "start" if lw else "middle"
    labs = [(GROW0, DISC0, ["Cash flows:", "5, 5, 5, 5 and 105"]), (DISC0, BAL0, ["Worth today at a", "5% yield: 4.8 … 82.3"]),
            (BAL0, 1.01, [f"Balance point: {D:.2f} years.", "That is the duration."])]
    for a, b_, lines in labs:
        out.append(f'<g data-k="{_k([(0, 0, 0, 1, 0, 1), (a, 0, 0, 1, 0, 1), (a + .03, 0, 0, 1, 1, 1), (b_ - .02, 0, 0, 1, 1, 1), (min(b_, 1), 0, 0, 1, 0 if b_ <= 1 else 1, 1)])}">'
                   + "".join(f'<text x="{lx}" y="{ly + i * 28}" text-anchor="{anchor}" font-size="21" font-weight="700" fill="{INK if i == 0 else SOFT}">{s}</text>' for i, s in enumerate(lines)) + '</g>')
    # fraction bar
    fb = lambda xx, yy, s, o: (xx, yy, s, o)
    out.append(f'<g data-k="{_k([(0, cx, cy, fs, 1, 1), (BREAK0, cx, cy, fs, 1, 1), (BREAK0 + .06, cx, cy, fs, 0, 1), (BACK0 + .04, mx, my, fs * ms, 0, 1), (BACK1, mx, my, fs * ms, 1, 1), (1, mx, my, fs * ms, 1, 1)])}">'
               f'<rect x="-250" y="4" width="500" height="4" rx="2" fill="{SOFT}"/></g>')
    # the tokens
    counts = [0, 0, 0]
    per_bin = [sum(1 for t in TOKENS if t[1] == b) for b in range(3)]
    for text, b, dx, dy in TOKENS:
        bx_, by_, bw, bh = L["bins"][b]
        k = counts[b]
        counts[b] += 1
        n = per_bin[b]
        slot = bw - 60
        tx = bx_ + 30 + slot * (k + 0.5) / n
        ty = by_ + bh - 38
        bs = 0.48 if b == 1 else 0.6
        fx, fy = cx + dx * fs, cy + dy * fs
        mxx, myy = mx + dx * fs * ms, my + dy * fs * ms
        col = BIN_COL[b]
        out.append(f'<g data-k="{_k([(0, fx, fy, fs, 1, 1), (BREAK0, fx, fy, fs, 1, 1), (BREAK1, tx, ty, bs, 1, 1), (BACK0, tx, ty, bs, 1, 1), (BACK1, mxx, myy, fs * ms, 1, 1), (1, mxx, myy, fs * ms, 1, 1)])}">'
                   f'<text x="0" y="0" text-anchor="middle" dominant-baseline="middle" font-size="62" font-weight="700" fill="{col}">{text}</text></g>')
    out.append("</svg>")
    return "".join(out)


STEPS = [(0.0, "Memorise", "Most students memorise this formula.", "Macaulay duration, from Level I fixed income. Learned by heart, it is gone in a few weeks."),
         (BREAK0, "Break down", "Break it into facts you know are true.", "Three plain facts, each one you could explain to a friend."),
         (GROW0, "Rebuild", "Rebuild it from those facts, one step at a time.", "Lay out the cash flows, discount them, and find where they balance."),
         (BACK0, "Reuse", "Now the formula is just the picture, written down.", "The same three facts carry you through Level II and Level III.")]


def scene_html():
    caps = "".join(f'<div class="fps-cap{" on" if i == 0 else ""}" data-u="{u}"><p class="fps-big">{big}</p><p class="fps-small">{small}</p></div>'
                   for i, (u, lab, big, small) in enumerate(STEPS))
    steps = "".join(f'<li data-u="{u}"{" class=on" if i == 0 else ""}>{lab}</li>' for i, (u, lab, big, small) in enumerate(STEPS))
    return f"""<section class="fps" id="method" aria-labelledby="fps-h" data-rest="0,{BREAK1},{GROW1},{DISC1},{BAL1},1"><div class="fps-pin"><div class="wrap fps-in">
  <div class="fps-head">
    <h2 id="fps-h"><span>First-principles learning</span> means breaking an idea down to what is certainly true, then rebuilding it yourself.</h2>
    <ol class="fps-steps">{steps}</ol>
  </div>
  <div class="fps-body">
    <div class="fps-caps">{caps}</div>
    <div class="fps-stage">{scene_svg("wide")}{scene_svg("narrow")}</div>
  </div>
</div></div></section>"""
