"""Charts for the Continued learning briefs. Unlike the teaching diagrams, these plot numbers reported in the papers
themselves; each caption names the table or exhibit they come from."""
from figures import S, BLUE, TEAL, INK, SOFT, DIM, RULE, RED


def _hbars(s, rows, x0, x1, y0, gap, vmax, fmt, note=None):
    """rows: (label, value, colour, side note)"""
    X = lambda v: x0 + (x1 - x0) * v / vmax
    for i, (lab, v, col, side) in enumerate(rows):
        y = y0 + i * gap
        s.text(lab, x0 - 10, y + 15, 13, SOFT, "end", t=0.1 * i)
        s.rect(x0, y, X(v) - x0, 22, col, 0.85, t=0.2 + 0.15 * i, cls="gx")
        s.text(fmt(v), X(v) + 8, y + 16, 13, INK, t=0.5 + 0.15 * i)
        if side:
            s.text(side, x1 + 62, y + 16, 12, DIM, t=0.6 + 0.15 * i)
    return X


def learn_tpa():
    s = S(680, 250, "Compound annual return of four policies held to a similar one-year drawdown: the passive 70/30 benchmark 8.89%, "
                    "a forced de-risking rule 5.59%, a drawdown floor 10.48%, and the floor with recovery timing 11.2%")
    rows = [("Passive 70/30 benchmark", 8.89, DIM, "drawdown about 38%"),
            ("Forced to 30/70 after a 20% loss", 5.59, RED, "drawdown 30%"),
            ("Drawdown floor, no forecast", 10.48, BLUE, "drawdown about 38%"),
            ("Floor plus recovery timing", 11.2, TEAL, "drawdown about 38%")]
    s.text("Compound annual return, 2004 to 2026", 250, 26, 13, DIM, italic=True, cls="")
    _hbars(s, rows, 250, 470, 48, 46, 12, lambda v: f"{v:.2f}%".replace(".20%", ".2%"))
    return s.svg()


def learn_gold():
    s = S(680, 330, "Sharpe ratio and maximum drawdown, 2006 to 2026: 60/40 0.56 and 33.7%; 50/30/20 0.70 and 27.1%; 60/40 with volatility "
                    "control 0.71 and 16.9%; 50/30/20 with volatility control 0.82 and 15.9%; simple Markowitz 0.91 and 15.8%; Markowitz 1.08 and 18.1%")
    rows = [("60/40, fixed", 0.56, DIM, "max drawdown 33.7%"),
            ("50/30/20 with gold, fixed", 0.70, DIM, "max drawdown 27.1%"),
            ("60/40, volatility control", 0.71, BLUE, "max drawdown 16.9%"),
            ("50/30/20, volatility control", 0.82, BLUE, "max drawdown 15.9%"),
            ("Optimised, trailing-average forecast", 0.91, TEAL, "max drawdown 15.8%"),
            ("Optimised, economic-data forecast", 1.08, TEAL, "max drawdown 18.1%")]
    s.text("Sharpe ratio, net of trading costs", 260, 26, 13, DIM, italic=True, cls="")
    _hbars(s, rows, 260, 470, 46, 46, 1.2, lambda v: f"{v:.2f}")
    return s.svg()


def learn_crowd():
    s = S(680, 300, "As the penalty on the common trade rises from 0 to 0.75, maximum drawdown falls from 23.6% to 14.1%; "
                    "stronger penalties raise drawdown again and cut the Sharpe ratio")
    phi = [0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5]
    mdd = [23.60, 19.30, 16.39, 14.14, 16.78, 20.32, 18.70]
    shp = [0.664, 0.646, 0.730, 0.667, 0.564, 0.362, 0.276]
    for k, (title, ys, lo, hi, col, fmt, ox) in enumerate([("Maximum drawdown (%)", mdd, 10, 26, RED, "{:.1f}", 60),
                                                          ("Sharpe ratio", shp, 0.2, 0.8, BLUE, "{:.2f}", 380)]):
        x0, x1, y0, y1 = ox, ox + 250, 250, 60
        X = lambda v: x0 + (x1 - x0) * v / 1.5
        Y = lambda v: y0 - (y0 - y1) * (v - lo) / (hi - lo)
        s.line([(x0, y0), (x1, y0)], RULE, 1.2, cls="")
        s.text(title, x0, 40, 13, DIM, italic=True, cls="")
        for v in phi:
            s.text(f"{v:g}", X(v), y0 + 18, 11, DIM, "middle", cls="")
        s.text("penalty strength", (x0 + x1) / 2, y0 + 36, 12, DIM, "middle", True, cls="")
        s.line([(X(p), Y(v)) for p, v in zip(phi, ys)], col, 2.6, t=0.3 + k * 0.4)
        for i, (p, v) in enumerate(zip(phi, ys)):
            s.dot(X(p), Y(v), 4.5 if p != 0.75 else 6.5, TEAL if p == 0.75 else col, t=0.5 + k * 0.4 + 0.08 * i)
            if p in (0, 0.75, 1.5):
                s.text(fmt.format(v), X(p), Y(v) - 12, 12, INK, "middle", t=0.9 + k * 0.4)
    return s.svg()
