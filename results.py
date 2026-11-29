"""'Analyse your CFA result': an explainer of the score report, built only on CFA Institute's own guidance
('Understanding your CFA exam result', and Standard VII(B)), and a tool (results.js) that reads a candidate's
report the same way. Nothing here invents a pass line: there is no topic pass mark, no percentile pass mark,
and topic scores cannot be combined into the total."""
import json

SRC_PAGE = "https://www.cfainstitute.org/programs/cfa/exam/understanding-your-result"
SRC_PDF = "https://www.cfainstitute.org/sites/default/files/docs/programs/cfa-program/cfa_understanding_your_exam_results.pdf"
SRC_VIIB = "https://www.cfainstitute.org/standards/professionals/code-ethics-standards/standards-of-practice-vii-b"

SCALE = {"1": (1000, 1900, 1600), "2": (2000, 2900, 2600), "3": (3000, 3900, 3600)}

# topic areas and weight ranges (Level I from the 2027 outline; check the ranges printed on your own report)
TOPICS = {
    "1": [("Ethical and Professional Standards", 10, 15), ("Quantitative Methods", 11, 14), ("Economics", 6, 9), ("Financial Statement Analysis", 11, 14),
          ("Corporate Issuers", 6, 9), ("Equity Investments", 11, 14), ("Fixed Income", 11, 14), ("Derivatives", 6, 9),
          ("Alternative Investments", 6, 9), ("Portfolio Management", 8, 12)],
    "2": [("Ethical and Professional Standards", 10, 15), ("Quantitative Methods", 5, 10), ("Economics", 5, 10), ("Financial Statement Analysis", 10, 15),
          ("Corporate Issuers", 5, 10), ("Equity Valuation", 10, 15), ("Fixed Income", 10, 15), ("Derivatives", 5, 10),
          ("Alternative Investments", 5, 10), ("Portfolio Management", 10, 15)],
    "3": [("Asset Allocation", 15, 20), ("Portfolio Construction", 15, 20), ("Performance Measurement", 5, 10), ("Derivatives and Risk Management", 10, 15),
          ("Ethical and Professional Standards", 10, 15), ("Pathway", 30, 35)],
}

INK, SOFT, DIM, BLUE, TEAL, CORAL = "#E9EDF2", "#BAC4CF", "#8D98A5", "#7AAED6", "#78C2AE", "#E07F73"


def overall_fig():
    """Page 1 of the report, as a sketch: scale, the minimum passing score, the group average, your score and its confidence interval."""
    x = lambda s: 60 + (s - 1000) / 900 * 640
    rows = [(1570, 1535, 1605, "A: just below, interval overlaps the line", BLUE), (1480, 1440, 1520, "B: below, interval entirely below the line", CORAL),
            (1690, 1655, 1725, "C: a pass with a clear margin", TEAL)]
    out = ['<svg class="fx" viewBox="0 0 760 300" role="img" aria-label="Sketch of the overall result: three example candidates on a 1000 to 1900 scale with the minimum passing score at 1600 and the group average shown as a dashed line">']
    out.append(f'<line x1="{x(1000)}" y1="250" x2="{x(1900)}" y2="250" stroke="{SOFT}"/>')
    for s in range(1000, 1901, 100):
        out.append(f'<line x1="{x(s):.0f}" y1="246" x2="{x(s):.0f}" y2="254" stroke="{SOFT}"/><text x="{x(s):.0f}" y="272" text-anchor="middle" font-size="12" fill="{DIM}">{s}</text>')
    out.append(f'<line x1="{x(1600):.0f}" y1="24" x2="{x(1600):.0f}" y2="250" stroke="{INK}" stroke-width="2"/><text x="{x(1600) + 6:.0f}" y="20" font-size="13" fill="{INK}">minimum passing score 1600</text>')
    out.append(f'<line x1="{x(1520):.0f}" y1="40" x2="{x(1520):.0f}" y2="250" stroke="{DIM}" stroke-dasharray="5 5"/><text x="{x(1520) - 6:.0f}" y="36" text-anchor="end" font-size="12" fill="{DIM}">group average (example)</text>')
    for i, (s, lo, hi, lab, col) in enumerate(rows):
        y = 70 + i * 58
        out.append(f'<rect class="f" style="--t:{.2 + i * .3}s" x="{x(lo):.0f}" y="{y - 13}" width="{x(hi) - x(lo):.0f}" height="26" rx="4" fill="{col}" fill-opacity=".22" stroke="{col}"/>')
        out.append(f'<line class="f" style="--t:{.35 + i * .3}s" x1="{x(s):.0f}" y1="{y - 16}" x2="{x(s):.0f}" y2="{y + 16}" stroke="{col}" stroke-width="4"/>')
        out.append(f'<text class="f" style="--t:{.45 + i * .3}s" x="{x(1000) - 50}" y="{y + 5}" font-size="13" fill="{SOFT}">{lab.split(":")[0]}</text>')
        out.append(f'<text class="f" style="--t:{.45 + i * .3}s" x="{x(hi) + 10:.0f}" y="{y + 5}" font-size="13" fill="{SOFT}">{lab.split(": ")[1]}</text>')
    out.append("</svg>")
    return "".join(out)


def topic_fig():
    """Page 2, as a sketch: topic scores as a share of available points, with the 50% and 70% reference lines."""
    rows = [("Topic 1", 82, 70, 92), ("Topic 2", 61, 49, 73), ("Topic 3", 38, 25, 49)]
    x = lambda p: 110 + p * 4.6
    out = ['<svg class="fx" viewBox="0 0 860 250" role="img" aria-label="Sketch of topic results: one topic above 70 percent, one between 50 and 70 percent, one below 50 percent, each with a confidence interval">']
    for p in (0, 50, 70, 100):
        col = INK if p in (50, 70) else DIM
        out.append(f'<line x1="{x(p):.0f}" y1="30" x2="{x(p):.0f}" y2="200" stroke="{col}" stroke-opacity="{.9 if p in (50, 70) else .4}" {"stroke-dasharray=\"4 4\"" if p in (50, 70) else ""}/>'
                   f'<text x="{x(p):.0f}" y="222" text-anchor="middle" font-size="12" fill="{col}">{p}%</text>')
    cols = [TEAL, BLUE, CORAL]
    notes = ["above 70%: strong", "50% to 70%: keep studying", "below 50%: rebuild it"]
    for i, (name, s, lo, hi) in enumerate(rows):
        y = 60 + i * 52
        out.append(f'<text x="10" y="{y + 5}" font-size="13" fill="{SOFT}">{name}</text>')
        out.append(f'<rect class="gx" style="--t:{.2 + i * .3}s" x="{x(lo):.0f}" y="{y - 11}" width="{x(hi) - x(lo):.0f}" height="22" rx="4" fill="{cols[i]}" fill-opacity=".22" stroke="{cols[i]}"/>')
        out.append(f'<circle class="f" style="--t:{.5 + i * .3}s" cx="{x(s):.0f}" cy="{y}" r="6" fill="{cols[i]}"/>')
        out.append(f'<text class="f" style="--t:{.6 + i * .3}s" x="{x(100) + 14:.0f}" y="{y + 5}" font-size="13" fill="{cols[i]}">{notes[i]}</text>')
    out.append(f'<text x="{x(60):.0f}" y="246" text-anchor="middle" font-size="12" fill="{DIM}">share of available points in each topic</text></svg>')
    return "".join(out)


def tool_html():
    data = json.dumps({"scale": SCALE, "topics": TOPICS})
    return f"""<section class="ra" id="analyser" aria-labelledby="ra-h">
  <h2 id="ra-h">Analyse your result</h2>
  <p class="ra-intro">Add the score report PDF from your CFA Institute account. It is read on your device and explained below, topic by topic.</p>
  <label class="ra-drop" id="ra-drop">
    <input type="file" id="ra-file" accept="application/pdf,.pdf">
    <svg viewBox="0 0 48 48" width="40" height="40" aria-hidden="true"><path d="M14 6h14l10 10v26H14z" fill="none" stroke="currentColor" stroke-width="2"/><path d="M28 6v10h10" fill="none" stroke="currentColor" stroke-width="2"/><path d="M26 36V22m-6 6 6-6 6 6" fill="none" stroke="currentColor" stroke-width="2"/></svg>
    <b>Choose your score report</b>
    <span>or drop the PDF here</span>
  </label>
  <p class="ra-msg" id="ra-msg" role="status" hidden></p>
  <div class="ra-privacy">
    <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M12 2 4 5v6c0 5 3.4 9.4 8 11 4.6-1.6 8-6 8-11V5z" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="m8.5 12 2.5 2.5 4.5-5" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>
    <p><b>We do not save your results.</b> The PDF never leaves your device: it is opened by a reader that runs in your browser, nothing is uploaded to us or anyone else, and nothing is stored. Your name and CFA Institute ID are not read. Close or reload the page and it is gone.</p>
  </div>
  <details class="ra-hand">
    <summary>No PDF? Enter the numbers by hand</summary>
    <div class="ra-row">
      <fieldset class="ra-f"><legend>Level</legend>
        <label><input type="radio" name="lv" value="1" checked> Level I</label><label><input type="radio" name="lv" value="2"> Level II</label><label><input type="radio" name="lv" value="3"> Level III</label></fieldset>
      <fieldset class="ra-f"><legend>Result</legend>
        <label><input type="radio" name="res" value="fail" checked> Did not pass</label><label><input type="radio" name="res" value="pass"> Pass</label></fieldset>
    </div>
    <div class="ra-row">
      <label class="ra-l">Your scale score <span>(page 1, optional)</span>
        <input type="number" id="ra-score" inputmode="numeric" placeholder="for example 1570"></label>
      <fieldset class="ra-f"><legend>Where is the blue rectangle around your score, against the minimum passing score line?</legend>
        <label><input type="radio" name="ci" value="above"> Entirely above it</label><label><input type="radio" name="ci" value="overlap"> Touching or crossing it</label><label><input type="radio" name="ci" value="below"> Entirely below it</label><label><input type="radio" name="ci" value="" checked> Not sure</label></fieldset>
    </div>
    <div class="ra-topics">
      <p class="ra-th">Your topic scores <span>(page 2: read each score as a percentage of available points; the rectangle limits are optional)</span></p>
      <div class="ra-grid" id="ra-grid"></div>
    </div>
    <button type="button" class="btn" id="ra-go">Analyse my result</button>
  </details>
  <div class="ra-out" id="ra-out" aria-live="polite" hidden></div>
  <script type="application/json" id="ra-data">{data}</script>
</section>"""


def page_main():
    return f"""<main>
<section class="pagehead"><div class="wrap solo"><div>
  <p class="crumbs"><a href="index.html">Home</a> › <a href="cfa-program.html">CFA levels</a> › Analyse your result</p>
  <h1>Analyse your CFA result</h1>
  <p class="lead">Read your score report the way CFA Institute designed it, see which topics cost you most, and plan the next step. Everything here follows CFA Institute's own guide to the result.</p>
</div></div></section>
<div class="wrap ra-wrap">
{tool_html()}

<section class="ra-sec">
  <h2>What your result shows</h2>
  <p>Since February 2025, results for Levels I and II, and for Level III candidates who did not pass, come with a score report. Page 1 shows your <b>scale score</b>, the <b>minimum passing score</b>, the <b>average of all candidates</b> in your window, and a <b>blue rectangle</b>: the range in which your true ability most probably lies. Level III candidates who pass receive an email only.</p>
  <figure class="figure"><div class="stage">{overall_fig()}</div><figcaption>Three example candidates at Level I. CFA Institute's guidance: if the rectangle crosses the line, you were close and may need a little more study; if it sits entirely below, consider substantial remediation before retaking.</figcaption></figure>
  <div class="ra-table"><table><thead><tr><th>Level</th><th>Scale</th><th>Minimum passing score</th></tr></thead>
  <tbody><tr><td>Level I</td><td>1000 to 1900</td><td>1600</td></tr><tr><td>Level II</td><td>2000 to 2900</td><td>2600</td></tr><tr><td>Level III</td><td>3000 to 3900</td><td>3600</td></tr></tbody></table></div>
  <p>The scale is a transformation of your raw score; the raw score and the number of correct answers are not reported. The minimum passing score is recommended by a standard-setting panel (CFA Institute uses the modified Angoff method) and approved by the Board of Governors, then carried to later exams by <b>equating</b>, which adjusts for small differences in difficulty between exam versions. Everyone who reaches the standard passes.</p>
</section>

<section class="ra-sec">
  <h2>Reading the topic chart</h2>
  <p>Page 2 shows each topic as a share of the points available in that topic, with its own rectangle (wider than the overall one, because each topic has fewer questions), the group average, and reference lines at 50% and 70%.</p>
  <figure class="figure"><div class="stage">{topic_fig()}</div><figcaption>CFA Institute's reading: a rectangle entirely below 50% calls for substantial remediation; one between 50% and 70% calls for continued diligent study; consistent scores above 70% are a reasonable signal of mastery.</figcaption></figure>
</section>

<section class="ra-sec">
  <h2>What the result does not say</h2>
  <ul class="ra-myths">
    <li><b>There is no 90th-percentile pass line.</b> Older reports showed the 10th and 90th percentiles of candidates; CFA Institute removed them when scale scores were added. They only compared candidates and never decided who passed.</li>
    <li><b>You cannot pass or fail a topic.</b> There is no minimum passing score for a topic area. Strong topics can make up for weak ones, because the decision rests on your total score.</li>
    <li><b>Topic scores do not add up to your result.</b> Topics carry different numbers of questions, so your total cannot be calculated from page 2.</li>
    <li><b>The pass mark is not a curve.</b> It is a standard, not a share of candidates. The pass rate is an outcome, not the cut-off.</li>
    <li><b>70% is a study target, not the pass mark.</b> CFA Institute suggests aiming for 70% or more on practice problems; it does not publish a percentage needed to pass, and that percentage may vary slightly between versions.</li>
    <li><b>Ethics can tip a borderline result.</b> For candidates very close to the line, the ethics adjustment may move the score to one side of it or the other.</li>
    <li><b>Results are not re-marked.</b> Retabulations are not available, and the score report is for your own records.</li>
    <li><b>Passing at the first attempt does not make anyone a better analyst.</b> Under Standard VII(B), you may state as a fact that you passed each level in consecutive sittings, but you must not claim or imply superior ability because of it. The charter is the same charter however many attempts it took.</li>
  </ul>
</section>

<section class="ra-sec">
  <h2>Sources</h2>
  <ul class="ra-src">
    <li><a href="{SRC_PAGE}" rel="noopener">CFA Institute: Understanding your CFA exam result</a></li>
    <li><a href="{SRC_PDF}" rel="noopener">CFA Institute: Understanding your exam results (PDF guide to the score report)</a></li>
    <li><a href="{SRC_VIIB}" rel="noopener">CFA Institute: Standard VII(B), reference to CFA Institute, the CFA designation and the CFA Program</a></li>
  </ul>
  <p class="small">Checked 29 November 2026. If anything on your own report differs from this page, your report and CFA Institute's pages take precedence.</p>
</section>
</div>
</main>"""
