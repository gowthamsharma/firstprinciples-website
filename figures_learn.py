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


def learn_20261130_a():
    s = S(680, 400, "Maximum drawdown of seven ETF portfolios, 2022 to 2024, before and after 20 basis points of trading cost: "
                    "equal weight 20.0% and 20.1%; long-only minimum variance 17.9% and 18.4%; long-only CVaR 95% 19.2% and 20.3%; "
                    "long-only CVaR 99% 16.5% and 18.1%; long-short minimum variance 9.1% and 14.0%; long-short CVaR 95% 9.7% and 31.5%; "
                    "long-short CVaR 99% 11.4% and 48.8%")
    rows = [("Equal weight", 20.006, 20.144), ("Long-only, minimum variance", 17.880, 18.395),
            ("Long-only, minimum CVaR 95%", 19.228, 20.256), ("Long-only, minimum CVaR 99%", 16.492, 18.149),
            ("Long-short, minimum variance", 9.146, 13.999), ("Long-short, minimum CVaR 95%", 9.711, 31.503),
            ("Long-short, minimum CVaR 99%", 11.371, 48.754)]
    x0, x1 = 250, 600
    X = lambda v: x0 + (x1 - x0) * v / 50
    s.text("Maximum drawdown (%)", x0, 24, 13, DIM, italic=True, cls="")
    s.rect(x0, 34, 14, 10, BLUE, 0.85, cls="f"); s.text("no trading cost", x0 + 20, 44, 12, SOFT, cls="")
    s.rect(x0 + 140, 34, 14, 10, RED, 0.85, cls="f"); s.text("20 basis points per trade", x0 + 160, 44, 12, SOFT, cls="")
    for i, (lab, a, b) in enumerate(rows):
        y = 64 + i * 46
        s.text(lab, x0 - 10, y + 17, 13, SOFT, "end", t=0.1 * i)
        s.rect(x0, y, X(a) - x0, 15, BLUE, 0.85, t=0.2 + 0.12 * i, cls="gx")
        s.text(f"{a:.1f}", X(a) + 6, y + 12, 12, INK, t=0.5 + 0.12 * i)
        s.rect(x0, y + 18, X(b) - x0, 15, RED, 0.8, t=0.3 + 0.12 * i, cls="gx")
        s.text(f"{b:.1f}", X(b) + 6, y + 30, 12, INK, t=0.6 + 0.12 * i)
    return s.svg()


def learn_20261130_b():
    s = S(680, 330, "Out-of-sample Sharpe ratio on Dow Jones stocks, 2010 to 2026, net of costs: minimum risk 0.774 with variance and "
                    "0.767 with semivolatility; maximum reward-to-risk 0.885 and 0.860; risk parity 1.040 and 1.039; most diversified "
                    "1.028 and 1.071; equal weight 1.049")
    rows = [("Minimum risk", 0.774, 0.767), ("Maximum reward-to-risk", 0.885, 0.860),
            ("Risk parity", 1.040, 1.039), ("Most diversified", 1.028, 1.071)]
    x0, x1 = 230, 560
    X = lambda v: x0 + (x1 - x0) * v / 1.2
    s.text("Sharpe ratio, Dow Jones stocks", x0, 24, 13, DIM, italic=True, cls="")
    s.rect(x0, 34, 14, 10, BLUE, 0.85, cls="f"); s.text("variance or volatility", x0 + 20, 44, 12, SOFT, cls="")
    s.rect(x0 + 170, 34, 14, 10, TEAL, 0.85, cls="f"); s.text("semivolatility (downside only)", x0 + 190, 44, 12, SOFT, cls="")
    for i, (lab, a, b) in enumerate(rows):
        y = 64 + i * 52
        s.text(lab, x0 - 10, y + 20, 13, SOFT, "end", t=0.1 * i)
        s.rect(x0, y, X(a) - x0, 17, BLUE, 0.85, t=0.2 + 0.12 * i, cls="gx")
        s.text(f"{a:.3f}", X(a) + 6, y + 13, 12, INK, t=0.5 + 0.12 * i)
        s.rect(x0, y + 20, X(b) - x0, 17, TEAL, 0.85, t=0.3 + 0.12 * i, cls="gx")
        s.text(f"{b:.3f}", X(b) + 6, y + 33, 12, INK, t=0.6 + 0.12 * i)
    y = 64 + 4 * 52
    s.text("Equal weight", x0 - 10, y + 14, 13, SOFT, "end", t=0.5)
    s.rect(x0, y, X(1.049) - x0, 17, DIM, 0.7, t=0.7, cls="gx")
    s.text("1.049", X(1.049) + 6, y + 13, 12, INK, t=0.9)
    return s.svg()


def learn_20261130_c():
    s = S(680, 320, "Relative out-of-sample error for 50 US stocks with 100-day estimation windows (0 is perfect, 1 equals forecasting zero): "
                    "cokurtosis 3.048 sample, 1.685 cross-validated, 0.783 oracle filter; portfolio volatility 0.202, 0.190 and 0.101; "
                    "portfolio kurtosis 0.339, 0.259 and 0.148")
    groups = [("Cokurtosis tensor", [3.048, 1.685, 0.783]), ("Portfolio volatility", [0.202, 0.190, 0.101]),
              ("Portfolio kurtosis", [0.339, 0.259, 0.148])]
    cols = [DIM, BLUE, TEAL]
    names = ["sample estimate", "cross-validated filter", "historical oracle filter"]
    x0, x1 = 200, 600
    X = lambda v: x0 + (x1 - x0) * v / 3.2
    s.text("Relative out-of-sample error (lower is better)", x0, 24, 13, DIM, italic=True, cls="")
    for k, n in enumerate(names):
        ox = (0, 128, 290)[k]
        s.rect(x0 + ox, 34, 14, 10, cols[k], 0.85, cls="f"); s.text(n, x0 + ox + 20, 44, 12, SOFT, cls="")
    s.line([(X(1), 56), (X(1), 300)], RULE, 1, dash="3 4", cls="f")
    s.text("error of forecasting zero", X(1) + 4, 300, 11, DIM, italic=True, cls="")
    for i, (lab, vals) in enumerate(groups):
        y = 64 + i * 76
        s.text(lab, x0 - 10, y + 28, 13, SOFT, "end", t=0.1 * i)
        for k, v in enumerate(vals):
            s.rect(x0, y + k * 19, X(v) - x0, 16, cols[k], 0.85, t=0.2 + 0.1 * (i * 3 + k), cls="gx")
            s.text(f"{v:.3f}", X(v) + 6, y + k * 19 + 13, 12, INK, t=0.5 + 0.1 * (i * 3 + k))
    return s.svg()


def learn_20261204_a():
    s = S(680, 360, "CAPM alpha of the best minus the worst construction choices, before and after trading costs at the quoted half-spread, "
                    "1994 to 2025, in percent a year: all construction choices 3.5 before and minus 1.6 after; holding choices 3.3 and "
                    "minus 4.0; timing choices 2.2 and minus 0.1; timing choices for fast-changing characteristics 3.9 and minus 2.3; "
                    "timing choices for slow-changing characteristics 0.8 and 0.6")
    rows = [("All construction choices", 3.5, -1.6), ("Holding choices (stocks, weights)", 3.3, -4.0),
            ("Timing choices (lag, rebalancing)", 2.2, -0.1), ("Timing, fast-changing signals", 3.9, -2.3),
            ("Timing, slow-changing signals", 0.8, 0.6)]
    x0, x1 = 260, 620
    X = lambda v: x0 + (x1 - x0) * (v + 5) / 10
    s.text("CAPM alpha, best minus worst (% a year)", x0, 24, 13, DIM, italic=True, cls="")
    s.rect(x0, 34, 14, 10, BLUE, 0.85, cls="f"); s.text("before costs", x0 + 20, 44, 12, SOFT, cls="")
    s.rect(x0 + 120, 34, 14, 10, RED, 0.85, cls="f"); s.text("after costs", x0 + 140, 44, 12, SOFT, cls="")
    s.line([(X(0), 58), (X(0), 312)], DIM, 1.2, cls="f", opacity=0.7)
    for v in (-4, -2, 0, 2, 4):
        s.text(f"{v:g}", X(v), 330, 11, DIM, "middle", cls="")
    for i, (lab, a, b) in enumerate(rows):
        y = 64 + i * 50
        s.text(lab, x0 - 10, y + 19, 13, SOFT, "end", t=0.1 * i)
        for k, (v, col) in enumerate(((a, BLUE), (b, RED))):
            lo, hi = sorted((X(0), X(v)))
            yy = y + k * 19
            s.rect(lo, yy, max(hi - lo, 1.5), 16, col, 0.85, t=0.2 + 0.12 * i + 0.06 * k, cls="gx")
            lx, anc = (X(v) + 6, "start") if v >= 0 else (X(v) - 6, "end")
            s.text(f"{v:+.1f}".replace("+", "") if v >= 0 else f"−{abs(v):.1f}", lx, yy + 13, 12, INK, anc, t=0.5 + 0.12 * i)
    return s.svg()


def learn_20261204_b():
    s = S(680, 380, "Annualised high-minus-low return of the convolutional network, 2021 to 2025, before costs: candlestick prices alone 38%; "
                    "volume alone 20%; trend 27%; momentum 26%; volatility 17%; prices plus volume 39%; plus trend 33%; plus momentum 32%; "
                    "plus volatility 35%; all inputs 38%")
    rows = [("Candlestick prices only", 38, TEAL, ""), ("Volume only", 20, DIM, ""), ("Trend indicators only", 27, DIM, ""),
            ("Momentum indicators only", 26, DIM, ""), ("Volatility indicators only", 17, DIM, ""),
            ("Prices plus volume", 39, BLUE, ""), ("Prices plus trend", 33, BLUE, ""), ("Prices plus momentum", 32, BLUE, ""),
            ("Prices plus volatility", 35, BLUE, ""), ("Prices plus all inputs", 38, BLUE, "")]
    s.text("High-minus-low return, % a year, before costs", 230, 24, 13, DIM, italic=True, cls="")
    _hbars(s, rows, 230, 560, 42, 32, 45, lambda v: f"{v:.0f}%")
    return s.svg()


def learn_20261204_c():
    s = S(680, 300, "Accuracy and balanced accuracy on the three-class market-impact label, both stocks pooled: always predicting neutral "
                    "74.4% and 33.3%; headline sentiment sign rule 29.0% and 30.8%; logistic regression on technical inputs 40.3% and 35.5%; "
                    "logistic regression with sentiment added 41.1% and 37.2%. Chance balanced accuracy is 33.3%")
    rows = [("Always predict neutral", 74.4, 33.3), ("Sentiment sign rule", 29.0, 30.8),
            ("Logistic, technical inputs", 40.3, 35.5), ("Logistic, plus sentiment", 41.1, 37.2)]
    x0, x1 = 230, 600
    X = lambda v: x0 + (x1 - x0) * v / 80
    s.text("Share of test days classified correctly (%)", x0, 24, 13, DIM, italic=True, cls="")
    s.rect(x0, 34, 14, 10, DIM, 0.85, cls="f"); s.text("accuracy", x0 + 20, 44, 12, SOFT, cls="")
    s.rect(x0 + 100, 34, 14, 10, TEAL, 0.85, cls="f"); s.text("balanced accuracy (average across the three classes)", x0 + 120, 44, 12, SOFT, cls="")
    s.line([(X(33.3), 58), (X(33.3), 268)], SOFT, 1.2, dash="4 4", cls="f", opacity=0.8)
    s.text("chance for three classes", X(33.3) + 4, 284, 11, DIM, italic=True, cls="")
    for i, (lab, a, b) in enumerate(rows):
        y = 64 + i * 52
        s.text(lab, x0 - 10, y + 20, 13, SOFT, "end", t=0.1 * i)
        s.rect(x0, y, X(a) - x0, 17, DIM, 0.85, t=0.2 + 0.12 * i, cls="gx")
        s.text(f"{a:.1f}", X(a) + 6, y + 13, 12, INK, t=0.5 + 0.12 * i)
        s.rect(x0, y + 20, X(b) - x0, 17, TEAL, 0.85, t=0.3 + 0.12 * i, cls="gx")
        s.text(f"{b:.1f}", X(b) + 6, y + 33, 12, INK, t=0.6 + 0.12 * i)
    return s.svg()


def learn_20261207_a():
    s = S(680, 300, "Annualised information ratio net of costs, July 2018 to September 2026, 5% turnover cap: against the cap-weighted "
                    "sector benchmark, reinforcement-learning agent 0.692 and mean-variance optimiser 0.204; against SPY, 0.587 and 0.078; "
                    "against the equal-weighted sector benchmark, 0.686 and minus 0.098")
    rows = [("Cap-weighted sector benchmark", 0.692, 0.204), ("SPY total return", 0.587, 0.078),
            ("Equal-weighted sector benchmark", 0.686, -0.098)]
    x0, x1 = 250, 600
    X = lambda v: x0 + (x1 - x0) * (v + 0.2) / 1.0
    s.text("Information ratio, net of costs (annualised)", x0, 24, 13, DIM, italic=True, cls="")
    s.rect(x0, 34, 14, 10, TEAL, 0.85, cls="f"); s.text("reinforcement-learning agent", x0 + 20, 44, 12, SOFT, cls="")
    s.rect(x0 + 200, 34, 14, 10, DIM, 0.85, cls="f"); s.text("mean-variance optimiser", x0 + 220, 44, 12, SOFT, cls="")
    s.line([(X(0), 58), (X(0), 262)], SOFT, 1.2, cls="f", opacity=0.7)
    for v in (-0.2, 0, 0.2, 0.4, 0.6, 0.8):
        s.text(f"{v:.1f}".replace("-", "−"), X(v), 282, 11, DIM, "middle", cls="")
    for i, (lab, a, b) in enumerate(rows):
        y = 66 + i * 64
        s.text(lab, x0 - 10, y + 22, 13, SOFT, "end", t=0.1 * i)
        for k, (v, col) in enumerate(((a, TEAL), (b, DIM))):
            lo, hi = sorted((X(0), X(v)))
            yy = y + k * 21
            s.rect(lo, yy, max(hi - lo, 1.5), 18, col, 0.85, t=0.2 + 0.12 * i + 0.06 * k, cls="gx")
            lx = X(v) + 6 if v >= 0 else X(0) + 6
            s.text(f"{v:.3f}" if v >= 0 else f"−{abs(v):.3f}", lx, yy + 14, 12, INK, t=0.5 + 0.12 * i)
    return s.svg()


def learn_20261207_b():
    s = S(680, 330, "Annualised realised volatility of minimum-variance portfolios of the 1,000 largest US stocks, 2000 to 2025, "
                    "by how the covariance network was trained, for long-short and long-only portfolios: trained without "
                    "constraints 8.16% and 10.45%; trained long-only 9.31% and 10.50%; long-only then fine-tuned with up to 5% "
                    "short exposure 8.74% and 10.55%; linear shrinkage, no network, 9.79% and 11.54%")
    rows = [("Trained without constraints", 8.16, 10.45), ("Trained long-only", 9.31, 10.50),
            ("Long-only, then 5% short allowed", 8.74, 10.55), ("Linear shrinkage (no network)", 9.79, 11.54)]
    x0, x1 = 250, 590
    X = lambda v: x0 + (x1 - x0) * v / 13
    s.text("Realised volatility, % a year (lower is better)", x0, 24, 13, DIM, italic=True, cls="")
    s.rect(x0, 34, 14, 10, BLUE, 0.85, cls="f"); s.text("long-short portfolio", x0 + 20, 44, 12, SOFT, cls="")
    s.rect(x0 + 160, 34, 14, 10, TEAL, 0.85, cls="f"); s.text("long-only portfolio", x0 + 180, 44, 12, SOFT, cls="")
    for i, (lab, a, b) in enumerate(rows):
        y = 64 + i * 64
        s.text(lab, x0 - 10, y + 22, 13, SOFT, "end", t=0.1 * i)
        for k, (v, col) in enumerate(((a, BLUE), (b, TEAL))):
            yy = y + k * 21
            s.rect(x0, yy, X(v) - x0, 18, col, 0.85, t=0.2 + 0.12 * i + 0.06 * k, cls="gx")
            s.text(f"{v:.2f}%", X(v) + 6, yy + 14, 12, INK, t=0.5 + 0.12 * i)
    s.text("Equal weighting: 19.29% in both cases (not drawn)", x0, 318, 11, DIM, italic=True, cls="")
    return s.svg()


def learn_20261207_c():
    s = S(680, 380, "Seven-asset portfolios, January 1990 to April 2026, net of costs: US equities compound growth 11.07% a year, "
                    "maximum drawdown 50.95%, Sharpe 0.79; seven assets equal weight 6.01%, 24.49%, 0.93; regime model with "
                    "anchored labels, low growth setting 5.94%, 7.26%, 1.25; medium 8.10%, 29.40%, 0.87; high 7.74%, 35.62%, 0.73")
    rows = [("US equities, buy and hold", 11.07, 50.95, "Sharpe 0.79"), ("Seven assets, equal weight", 6.01, 24.49, "Sharpe 0.93"),
            ("Regime model, low growth", 5.94, 7.26, "Sharpe 1.25"), ("Regime model, medium growth", 8.10, 29.40, "Sharpe 0.87"),
            ("Regime model, high growth", 7.74, 35.62, "Sharpe 0.73")]
    x0, x1 = 240, 540
    X = lambda v: x0 + (x1 - x0) * v / 55
    s.text("Per cent, January 1990 to April 2026", x0, 24, 13, DIM, italic=True, cls="")
    s.rect(x0, 34, 14, 10, BLUE, 0.85, cls="f"); s.text("compound growth a year", x0 + 20, 44, 12, SOFT, cls="")
    s.rect(x0 + 175, 34, 14, 10, RED, 0.85, cls="f"); s.text("maximum drawdown", x0 + 195, 44, 12, SOFT, cls="")
    for i, (lab, g, d, side) in enumerate(rows):
        y = 64 + i * 62
        s.text(lab, x0 - 10, y + 22, 13, SOFT, "end", t=0.1 * i)
        for k, (v, col) in enumerate(((g, BLUE), (d, RED))):
            yy = y + k * 21
            s.rect(x0, yy, X(v) - x0, 18, col, 0.85, t=0.2 + 0.12 * i + 0.06 * k, cls="gx")
            s.text(f"{v:.2f}%", X(v) + 6, yy + 14, 12, INK, t=0.5 + 0.12 * i)
        s.text(side, 668, y + 22, 12, DIM, "end", t=0.6 + 0.12 * i)
    return s.svg()


def learn_20261214_a():
    s = S(680, 420, "Annualised Sharpe ratio of equal-weighted long-short news portfolios, 2004 to March 2026, gross with daily "
                    "rebalancing and net of trading costs with half the portfolio rebalanced each day: regularised interpretable "
                    "embeddings 5.98 and 1.66; LLaMA3 4.47 and 0.81; ChatGPT 3.82 and 0.54; RoBERTa 3.55 and minus 0.04; "
                    "BERT 3.02 and minus 0.55; Word2vec 2.58 and minus 1.03; LMMD dictionary 2.09 and minus 1.96")
    rows = [("Interpretable embeddings", 5.98, 1.66), ("LLaMA3 embeddings", 4.47, 0.81), ("ChatGPT embeddings", 3.82, 0.54),
            ("RoBERTa embeddings", 3.55, -0.04), ("BERT embeddings", 3.02, -0.55), ("Word2vec (word-based)", 2.58, -1.03),
            ("LMMD dictionary (word-based)", 2.09, -1.96)]
    x0, x1 = 250, 640
    X = lambda v: x0 + (x1 - x0) * (v + 2.5) / 9
    s.text("Annualised Sharpe ratio, long-short, equal-weighted", x0, 24, 13, DIM, italic=True, cls="")
    s.rect(x0, 34, 14, 10, BLUE, 0.85, cls="f"); s.text("gross, rebalanced daily", x0 + 20, 44, 12, SOFT, cls="")
    s.rect(x0 + 170, 34, 14, 10, RED, 0.85, cls="f"); s.text("net of costs, half rebalanced daily", x0 + 190, 44, 12, SOFT, cls="")
    s.line([(X(0), 58), (X(0), 384)], SOFT, 1.2, cls="f", opacity=0.7)
    for v in (-2, 0, 2, 4, 6):
        s.text(f"{v:g}".replace("-", "−"), X(v), 402, 11, DIM, "middle", cls="")
    for i, (lab, a, b) in enumerate(rows):
        y = 64 + i * 46
        s.text(lab, x0 - 10, y + 19, 13, SOFT, "end", t=0.1 * i)
        for k, (v, col) in enumerate(((a, BLUE), (b, RED))):
            lo, hi = sorted((X(0), X(v)))
            yy = y + k * 18
            s.rect(lo, yy, max(hi - lo, 1.5), 15, col, 0.85, t=0.2 + 0.12 * i + 0.06 * k, cls="gx")
            lx = X(v) + 6 if v >= 0 else X(0) + 6
            s.text(f"{v:.2f}" if v >= 0 else f"−{abs(v):.2f}", lx, yy + 12, 12, INK, t=0.5 + 0.12 * i)
    return s.svg()


def learn_20261214_b():
    s = S(680, 360, "Directional accuracy of one-day-ahead S&P 500 forecasts, every trading day from January 2000 to July 2024: "
                    "a model asked to recall the closing price, Gemma 3 with 1 billion parameters 49.1%, 4 billion 53.9%, "
                    "12 billion 54.5%, 27 billion 57.8%, Gemma 4 with 31 billion 58.1%; time-series benchmarks, historical "
                    "mean 53.5% and AR(2) 51.2%")
    rows = [("Gemma 3, 1 billion", 49.093, BLUE, "error 64.6%"), ("Gemma 3, 4 billion", 53.907, BLUE, "error 16.9%"),
            ("Gemma 3, 12 billion", 54.457, BLUE, "error 4.0%"), ("Gemma 3, 27 billion", 57.847, BLUE, "error 4.2%"),
            ("Gemma 4, 31 billion", 58.139, BLUE, "error 2.6%"), ("Historical mean", 53.519, DIM, "error 0.8%"),
            ("AR(2) model", 51.189, DIM, "error 0.8%")]
    x0, x1 = 230, 540
    X = lambda v: x0 + (x1 - x0) * (v - 46) / 14
    s.text("Share of days with the right direction (%)", x0, 24, 13, DIM, italic=True, cls="")
    s.text("mean absolute error", 668, 24, 12, DIM, "end", True, cls="")
    y_top, y_bot = 44, 44 + 7 * 40
    for v in (46, 50, 54, 58):
        s.line([(X(v), y_top), (X(v), y_bot)], DIM if v != 50 else SOFT, 1, dash="3 4", cls="f", opacity=0.6)
        s.text(f"{v}", X(v), y_bot + 18, 11, DIM, "middle", cls="")
    s.text("coin toss", X(50) + 4, y_bot + 34, 11, DIM, italic=True, cls="")
    for i, (lab, v, col, side) in enumerate(rows):
        y = 50 + i * 40 + (10 if i >= 5 else 0)
        s.text(lab, x0 - 10, y + 15, 13, SOFT, "end", t=0.1 * i)
        s.line([(X(46), y + 10), (X(v), y + 10)], col, 1.6, t=0.2 + 0.1 * i, cls="d", opacity=0.6)
        s.dot(X(v), y + 10, 6, col, t=0.3 + 0.1 * i)
        s.text(f"{v:.1f}", X(v) + 10, y + 15, 12, INK, t=0.5 + 0.1 * i)
        s.text(side, 668, y + 15, 12, DIM, "end", t=0.6 + 0.1 * i)
    return s.svg()


def learn_20261214_c():
    s = S(680, 360, "Share of realised Nasdaq-100 closes inside each model's stated 80% interval, September 2025 to November 2026, "
                    "one day and 21 trading days ahead: GPT-5 mini 74% and 58%; Gemini 2.5 Flash 67% and 60%; GLM-4.5-Air 66% and 58%; "
                    "Qwen3-235B 64% and 51%; DeepSeek-V3.1 55% and 58%. A calibrated interval would cover 80%")
    rows = [("GPT-5 mini", 74, 58), ("Gemini 2.5 Flash", 67, 60), ("GLM-4.5-Air", 66, 58),
            ("Qwen3-235B Instruct", 64, 51), ("DeepSeek-V3.1", 55, 58)]
    x0, x1 = 220, 600
    X = lambda v: x0 + (x1 - x0) * v / 100
    s.text("Share of closes inside the 80% interval (%)", x0, 24, 13, DIM, italic=True, cls="")
    s.rect(x0, 34, 14, 10, BLUE, 0.85, cls="f"); s.text("1 day ahead", x0 + 20, 44, 12, SOFT, cls="")
    s.rect(x0 + 120, 34, 14, 10, TEAL, 0.85, cls="f"); s.text("21 trading days ahead", x0 + 140, 44, 12, SOFT, cls="")
    s.line([(X(80), 56), (X(80), 318)], SOFT, 1.2, dash="4 4", cls="f", opacity=0.8)
    s.text("80% target", X(80), 334, 11, SOFT, "middle", italic=True, cls="")
    for v in (0, 20, 40, 60, 100):
        s.text(f"{v}", X(v), 334, 11, DIM, "middle", cls="")
    for i, (lab, a, b) in enumerate(rows):
        y = 64 + i * 52
        s.text(lab, x0 - 10, y + 20, 13, SOFT, "end", t=0.1 * i)
        s.rect(x0, y, X(a) - x0, 17, BLUE, 0.85, t=0.2 + 0.12 * i, cls="gx")
        s.text(f"{a}%", X(a) - 6, y + 13, 12, "#1E2B3A", "end", t=0.5 + 0.12 * i)
        s.rect(x0, y + 20, X(b) - x0, 17, TEAL, 0.85, t=0.3 + 0.12 * i, cls="gx")
        s.text(f"{b}%", X(b) - 6, y + 33, 12, "#1E2B3A", "end", t=0.6 + 0.12 * i)
    return s.svg()


def learn_20261221_a():
    s = S(680, 400, "Average share of the portfolio traded each day by a risk parity rule with a 120-day estimation window, "
                    "May 2005 to May 2026, by risk measure, S&P 500 sectors (10 assets) and Nikkei 225 stocks (187 assets): "
                    "standard deviation 0.32% and 0.63%; historical VaR 95% 0.64% and 1.61%; historical VaR 99% 0.51% and 1.79%; "
                    "historical expected shortfall 95% 0.32% and 0.73%; expected shortfall 99% 0.34% and 0.83%; expectile 95% 0.44% and 1.00%")
    rows = [("Standard deviation", 0.32, 0.63), ("Value at risk, 95%", 0.64, 1.61), ("Value at risk, 99%", 0.51, 1.79),
            ("Expected shortfall, 95%", 0.32, 0.73), ("Expected shortfall, 99%", 0.34, 0.83), ("Expectile, 95%", 0.44, 1.00)]
    x0, x1 = 230, 600
    X = lambda v: x0 + (x1 - x0) * v / 2.0
    s.text("Average daily reallocation, share of the portfolio (%)", x0, 24, 13, DIM, italic=True, cls="")
    s.rect(x0, 34, 14, 10, BLUE, 0.85, cls="f"); s.text("S&P 500 sectors, 10 assets", x0 + 20, 44, 12, SOFT, cls="")
    s.rect(x0 + 200, 34, 14, 10, TEAL, 0.85, cls="f"); s.text("Nikkei 225, 187 stocks", x0 + 220, 44, 12, SOFT, cls="")
    for v in (0, 0.5, 1.0, 1.5, 2.0):
        s.line([(X(v), 58), (X(v), 352)], DIM, 1, dash="3 4", cls="f", opacity=0.45)
        s.text(f"{v:.1f}", X(v), 370, 11, DIM, "middle", cls="")
    for i, (lab, a, b) in enumerate(rows):
        y = 64 + i * 48
        s.text(lab, x0 - 10, y + 20, 13, SOFT, "end", t=0.1 * i)
        s.rect(x0, y, X(a) - x0, 17, BLUE, 0.85, t=0.2 + 0.12 * i, cls="gx")
        s.text(f"{a:.2f}%", X(a) + 6, y + 13, 12, INK, t=0.5 + 0.12 * i)
        s.rect(x0, y + 20, X(b) - x0, 17, TEAL, 0.85, t=0.3 + 0.12 * i, cls="gx")
        s.text(f"{b:.2f}%", X(b) + 6, y + 33, 12, INK, t=0.6 + 0.12 * i)
    return s.svg()


def learn_20261221_b():
    s = S(680, 330, "Sharpe ratio relative to Mean-Variance and effective number of bets in the paper's 12-asset worked example "
                    "without the lead-lag term: Mean-Variance 1.000 with 2.3 bets; Isotropic-Mean on the three leading modes 0.963 "
                    "with 3.0 bets; Isotropy-Regularised Mean-Variance with at least six bets 0.839 with 6.0 bets; Isotropic-Mean, "
                    "equal to Eigenrisk Parity, Geometric-Mean and principal exposure portfolios here, 0.533 with 12.0 bets; "
                    "Agnostic Risk Parity 0.502 with 4.3 bets")
    rows = [("Mean-Variance", 1.000, BLUE, "2.3 bets"),
            ("Isotropic-Mean, three modes", 0.963, BLUE, "3.0 bets"),
            ("Regularised, at least 6 bets", 0.839, TEAL, "6.0 bets"),
            ("Isotropic-Mean (and ERP)", 0.533, TEAL, "12.0 bets"),
            ("Agnostic Risk Parity", 0.502, DIM, "4.3 bets")]
    s.text("Sharpe ratio relative to Mean-Variance", 250, 24, 13, DIM, italic=True, cls="")
    s.text("effective number of bets", 668, 24, 12, DIM, "end", True, cls="")
    x0, x1 = 250, 540
    X = lambda v: x0 + (x1 - x0) * v / 1.0
    for i, (lab, v, col, side) in enumerate(rows):
        y = 44 + i * 52
        s.text(lab, x0 - 10, y + 16, 13, SOFT, "end", t=0.1 * i)
        s.rect(x0, y, X(v) - x0, 22, col, 0.85, t=0.2 + 0.15 * i, cls="gx")
        s.text(f"{v:.3f}", X(v) + 8, y + 16, 13, INK, t=0.5 + 0.15 * i)
        s.text(side, 668, y + 16, 12, DIM, "end", t=0.6 + 0.15 * i)
    for v in (0, 0.5, 1.0):
        s.text(f"{v:.1f}", X(v), 316, 11, DIM, "middle", cls="")
    return s.svg()


def learn_20261221_c():
    s = S(680, 300, "Relative loss of return on risk-adjusted capital after one Markowitz step, in the paper's five-line insurance "
                    "example, by the matrix used: benchmark-implied tail correlations 0.077%; fundamental matrix at the current "
                    "portfolio 0.59%; Pearson correlation matrix 1.51%; identity matrix, ignoring correlation, 5.28%. "
                    "Second-order predictions 0.088%, 0.26%, 1.44% and 3.39%")
    rows = [("Benchmark-implied matrix", 0.077, TEAL, "predicted 0.088%"),
            ("Fundamental matrix, today", 0.59, BLUE, "predicted 0.26%"),
            ("Pearson correlations", 1.51, BLUE, "predicted 1.44%"),
            ("Identity (no correlation)", 5.28, RED, "predicted 3.39%")]
    s.text("Return on capital forgone after one step (% of the optimum)", 250, 24, 13, DIM, italic=True, cls="")
    x0, x1 = 250, 520
    X = lambda v: x0 + (x1 - x0) * v / 6.0
    for i, (lab, v, col, side) in enumerate(rows):
        y = 48 + i * 52
        s.text(lab, x0 - 10, y + 16, 13, SOFT, "end", t=0.1 * i)
        s.rect(x0, y, max(X(v) - x0, 2), 22, col, 0.85, t=0.2 + 0.15 * i, cls="gx")
        s.text(f"{v:.3f}%" if v < 0.1 else f"{v:.2f}%", max(X(v), x0 + 2) + 8, y + 16, 13, INK, t=0.5 + 0.15 * i)
        s.text(side, 668, y + 16, 12, DIM, "end", t=0.6 + 0.15 * i)
    for v in (0, 2, 4, 6):
        s.text(f"{v}", X(v), 276, 11, DIM, "middle", cls="")
    return s.svg()


def learn_20261228_a():
    s = S(680, 300, "Share of peer comparisons ordered correctly by later size-and-industry holdings overlap, held-out fund families, "
                    "first quarter of 2026: partial membership model 71.42% (Spearman 0.562); long-only Sharpe style weights 65.95% "
                    "(0.430); historical return correlation 62.32% (0.320); Sharpe style with signed weights 54.39% (0.126); "
                    "random ranking 50.00% (0.000)")
    rows = [("Partial membership (PM)", 71.42, TEAL, "Spearman 0.562"),
            ("Sharpe style, long-only", 65.95, BLUE, "Spearman 0.430"),
            ("Return correlation", 62.32, BLUE, "Spearman 0.320"),
            ("Sharpe style, signed weights", 54.39, BLUE, "Spearman 0.126"),
            ("Random ranking", 50.00, DIM, "Spearman 0.000")]
    s.text("Peer comparisons ordered correctly (%), 2026 Q1", 250, 24, 13, DIM, italic=True, cls="")
    x0, x1 = 250, 520
    X = lambda v: x0 + (x1 - x0) * v / 100.0
    for v in (0, 25, 50, 75, 100):
        s.line([(X(v), 40), (X(v), 272)], DIM, 1, dash="3 4", cls="f", opacity=0.4)
        s.text(f"{v}", X(v), 288, 11, DIM, "middle", cls="")
    for i, (lab, v, col, side) in enumerate(rows):
        y = 44 + i * 46
        s.text(lab, x0 - 10, y + 16, 13, SOFT, "end", t=0.1 * i)
        s.rect(x0, y, X(v) - x0, 22, col, 0.85, t=0.2 + 0.15 * i, cls="gx")
        s.text(f"{v:.2f}%", X(v) - 6, y + 16, 12, "#1E2B3A", "end", t=0.5 + 0.15 * i)
        s.text(side, 668, y + 16, 12, DIM, "end", t=0.6 + 0.15 * i)
    return s.svg()


def learn_20261228_b():
    s = S(680, 300, "Simulated daily traders with modest forecasting ability (information coefficient 0.01) and a 0.05% round-trip cost, "
                    "10,000 accounts: after one month 50.8% of accounts grew and 46.4% beat holding; after one year 52.9% grew and 35.7% "
                    "beat holding; after five years 58.8% grew and 22.1% beat holding. Median pay per hour of trading: minus 0.39, "
                    "minus 0.44 and minus 0.75 US dollars")
    rows = [("After one month", 50.8, 46.4, "median pay −$0.39 an hour"),
            ("After one year", 52.9, 35.7, "median pay −$0.44 an hour"),
            ("After five years", 58.8, 22.1, "median pay −$0.75 an hour")]
    x0, x1 = 160, 470
    X = lambda v: x0 + (x1 - x0) * v / 80.0
    s.text("Share of the 10,000 simulated accounts (%)", x0, 24, 13, DIM, italic=True, cls="")
    s.rect(x0, 34, 14, 10, BLUE, 0.85, cls="f"); s.text("account grew", x0 + 20, 44, 12, SOFT, cls="")
    s.rect(x0 + 140, 34, 14, 10, TEAL, 0.85, cls="f"); s.text("beat leaving it alone", x0 + 160, 44, 12, SOFT, cls="")
    for v in (0, 20, 40, 60, 80):
        s.line([(X(v), 58), (X(v), 262)], DIM, 1, dash="3 4", cls="f", opacity=0.4)
        s.text(f"{v}", X(v), 278, 11, DIM, "middle", cls="")
    for i, (lab, a, b, side) in enumerate(rows):
        y = 66 + i * 66
        s.text(lab, x0 - 10, y + 26, 13, SOFT, "end", t=0.1 * i)
        s.rect(x0, y, X(a) - x0, 20, BLUE, 0.85, t=0.2 + 0.15 * i, cls="gx")
        s.text(f"{a:.1f}%", X(a) + 6, y + 15, 12, INK, t=0.5 + 0.15 * i)
        s.rect(x0, y + 24, X(b) - x0, 20, TEAL, 0.85, t=0.3 + 0.15 * i, cls="gx")
        s.text(f"{b:.1f}%", X(b) + 6, y + 39, 12, INK, t=0.6 + 0.15 * i)
        s.text(side, 668, y + 27, 12, DIM, "end", t=0.7 + 0.15 * i)
    return s.svg()


def learn_20261228_c():
    s = S(680, 250, "Share of simulated managers still running the fund at the end of the first one-year evaluation period, stress "
                    "calibration, rebalancing cost 0.01: resignation pays the liquidation level 53.85% (expected tenure 0.960 years); "
                    "resignation keeps 95% of accrued gains 18.76% (0.357 years); resignation keeps all accrued gains 8.02% (0.169 years)")
    rows = [("Exit pays the liquidation level", 53.85, BLUE, "tenure 0.96 years"),
            ("Exit keeps 95% of the gains", 18.76, TEAL, "tenure 0.36 years"),
            ("Exit keeps all the gains", 8.02, RED, "tenure 0.17 years")]
    s.text("Managers still in place after the first evaluation year (%)", 250, 24, 13, DIM, italic=True, cls="")
    x0, x1 = 250, 520
    X = lambda v: x0 + (x1 - x0) * v / 60.0
    for v in (0, 20, 40, 60):
        s.line([(X(v), 40), (X(v), 210)], DIM, 1, dash="3 4", cls="f", opacity=0.4)
        s.text(f"{v}", X(v), 226, 11, DIM, "middle", cls="")
    for i, (lab, v, col, side) in enumerate(rows):
        y = 48 + i * 52
        s.text(lab, x0 - 10, y + 16, 13, SOFT, "end", t=0.1 * i)
        s.rect(x0, y, X(v) - x0, 22, col, 0.85, t=0.2 + 0.15 * i, cls="gx")
        s.text(f"{v:.2f}%", X(v) + 8, y + 16, 12, INK, t=0.5 + 0.15 * i)
        s.text(side, 668, y + 16, 12, DIM, "end", t=0.6 + 0.15 * i)
    return s.svg()
