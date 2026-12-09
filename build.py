#!/usr/bin/env python3
"""Build the accessible appendix website (index.html) from data/keyword_counts.csv.

Run:  python3 build.py
The page is plain, static HTML: it works without JavaScript, and script.js only
adds table sorting and chart tooltips on top.
"""
import csv
import html
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).parent
DATA = ROOT / "data" / "keyword_counts.csv"

COLS = ["conference_2021", "conference_2023", "conference_2024",
        "journal_2021", "journal_2023", "journal_2024"]
COL_LABEL = {c: f"{c.split('_')[0].title()} {c.split('_')[1]}" for c in COLS}
YEARS = ["2021", "2023", "2024"]
VENUES = ["conference", "journal"]

THEMES = OrderedDict([
    ("AI systems and digital tools", ("A", "ai-systems")),
    ("Writing center pedagogy and literacy practices", ("B", "pedagogy")),
    ("Institutional policy and ethics", ("C", "ethics")),
    ("Equity and access", ("D", "equity")),
    ("Identity and embodiment", ("E", "identity")),
])

SHORT = {
    "AI systems and digital tools": "AI systems",
    "Writing center pedagogy and literacy practices": "WC pedagogy",
    "Institutional policy and ethics": "Policy and ethics",
    "Equity and access": "Equity and access",
    "Identity and embodiment": "Identity",
}

# Keyword lists exactly as printed in Appendix A of the paper.
APPENDIX_A = {
    "AI systems and digital tools": "AI, AI-assisted, AI Literacy, ChatGPT, GPT, GenAI, GAI, OpenAI, Large Language Model, LLMs, Deep Learning, Machine Learning, Natural Language Processing, NLP, Neural Network, Algorithm, Algorithmic, Artificial intelligence, Generated, Generative, Generative AI, Prompt, Prompting, Online, Asynchronous, Virtual, Hybrid, chatbot, chatbots",
    "Writing center pedagogy and literacy practices": "Collaboration, Drafting, Revision, Writing Process, Writing Center Policy, Authorship, Ownership, Online writing instruction, OWI, Online writing lab, OWL, Multimodal, Multilingualism",
    "Institutional policy and ethics": "Academic Honesty, Academic Integrity, AI policy, Originality, Plagiarism, Policy, Guidelines, Integrity Statement, Responsible Use, Ethical AI use, Ethics, Surveillance, Institutional Response",
    "Equity and access": "Access, Equity, Inclusion, Justice, Digital divide, Digital justice, Neurodivergence, Neurodivergent, Positionality, Agency, Voice",
    "Identity and embodiment": "Embodiment, Embodied tutoring, Post-human, Human-AI, Human-AI collaboration, Human-AI tutoring, Innovation, Innovate, Critical Digital Literacy, Critical, Critical thinking",
}

SLIDES = [
    ("images/fig-ai-systems.png", "AI systems", "ai-systems"),
    ("images/fig-pedagogy.png", "Writing center pedagogy", "pedagogy"),
    ("images/fig-ethics.png", "Ethics", "ethics"),
    ("images/fig-equity.png", "Equity and access", "equity"),
    ("images/fig-identity.png", "Identity", "identity"),
    ("images/fig-heatmap.png", "Heat map of all keywords", "overview"),
]

e = html.escape


def load():
    rows = []
    with DATA.open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            r = dict(r)
            for c in COLS:
                r[c] = int(r[c])
            r["total"] = sum(r[c] for c in COLS)
            rows.append(r)
    return rows


def png_size(path):
    """Width and height from a PNG header (no image library needed)."""
    with open(path, "rb") as f:
        head = f.read(24)
    return int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")


def fmt(n):
    return f"{n:,}"


# --------------------------------------------------------------------------- charts

def grouped_bar_svg(chart_id, title, desc, groups, max_value, unit_label):
    """Horizontal grouped bars: groups = [(label, [v2021, v2023, v2024])]."""
    bar_h, gap_in, gap_group = 12, 2, 18
    label_w, plot_w, right_pad, top = 170, 560, 56, 10
    group_h = 3 * bar_h + 2 * gap_in
    height = top + len(groups) * (group_h + gap_group) + 26
    width = label_w + plot_w + right_pad
    scale = plot_w / max_value if max_value else 0
    out = [f'<svg class="chart" viewBox="0 0 {width} {height}" role="img" '
           f'aria-labelledby="{chart_id}-t {chart_id}-d" preserveAspectRatio="xMinYMin meet">',
           f'<title id="{chart_id}-t">{e(title)}</title>',
           f'<desc id="{chart_id}-d">{e(desc)}</desc>']
    # gridlines + ticks
    step = nice_step(max_value)
    v = 0
    while v <= max_value:
        x = label_w + v * scale
        out.append(f'<line class="grid" x1="{x:.1f}" x2="{x:.1f}" y1="{top - 4}" y2="{height - 22}"/>')
        out.append(f'<text class="tick" x="{x:.1f}" y="{height - 6}" text-anchor="middle">{fmt(v)}</text>')
        v += step
    y = top
    for label, values in groups:
        out.append(f'<text class="cat" x="{label_w - 10}" y="{y + group_h / 2:.1f}" '
                   f'dominant-baseline="middle" text-anchor="end">{e(label)}</text>')
        for i, val in enumerate(values):
            by = y + i * (bar_h + gap_in)
            w = max(val * scale, 0)
            tip = f"{label}, {YEARS[i]}: {fmt(val)} {unit_label}"
            if w > 0:
                out.append(f'<path class="s{i + 1}" d="{bar_path(label_w, by, w, bar_h)}" '
                           f'data-tip="{e(tip)}"><title>{e(tip)}</title></path>')
            out.append(f'<text class="val" x="{label_w + w + 5:.1f}" y="{by + bar_h / 2:.1f}" '
                       f'dominant-baseline="middle">{fmt(val)}</text>')
        y += group_h + gap_group
    out.append(f'<line class="axis" x1="{label_w}" x2="{label_w}" y1="{top - 4}" y2="{height - 22}"/>')
    out.append("</svg>")
    return "\n".join(out)


def single_bar_svg(chart_id, title, desc, items, unit_label):
    bar_h, gap = 16, 6
    label_w, plot_w, right_pad, top = 150, 540, 60, 6
    height = top + len(items) * (bar_h + gap) + 24
    width = label_w + plot_w + right_pad
    max_value = max(v for _, v, _ in items)
    scale = plot_w / max_value
    out = [f'<svg class="chart" viewBox="0 0 {width} {height}" role="img" '
           f'aria-labelledby="{chart_id}-t {chart_id}-d" preserveAspectRatio="xMinYMin meet">',
           f'<title id="{chart_id}-t">{e(title)}</title>',
           f'<desc id="{chart_id}-d">{e(desc)}</desc>']
    step = nice_step(max_value)
    v = 0
    while v <= max_value:
        x = label_w + v * scale
        out.append(f'<line class="grid" x1="{x:.1f}" x2="{x:.1f}" y1="0" y2="{height - 20}"/>')
        out.append(f'<text class="tick" x="{x:.1f}" y="{height - 4}" text-anchor="middle">{fmt(v)}</text>')
        v += step
    y = top
    for label, val, theme in items:
        w = val * scale
        tip = f"{label} ({theme}): {fmt(val)} {unit_label}"
        out.append(f'<text class="cat" x="{label_w - 10}" y="{y + bar_h / 2:.1f}" '
                   f'dominant-baseline="middle" text-anchor="end">{e(label)}</text>')
        out.append(f'<path class="s1" d="{bar_path(label_w, y, w, bar_h)}" data-tip="{e(tip)}">'
                   f'<title>{e(tip)}</title></path>')
        out.append(f'<text class="val" x="{label_w + w + 5:.1f}" y="{y + bar_h / 2:.1f}" '
                   f'dominant-baseline="middle">{fmt(val)}</text>')
        y += bar_h + gap
    out.append(f'<line class="axis" x1="{label_w}" x2="{label_w}" y1="0" y2="{height - 20}"/>')
    out.append("</svg>")
    return "\n".join(out)


def bar_path(x, y, w, h, r=4):
    """Bar anchored square at the baseline, rounded (4px) at the data end."""
    r = min(r, w, h / 2)
    return (f"M{x:.1f},{y:.1f} H{x + w - r:.1f} Q{x + w:.1f},{y:.1f} {x + w:.1f},{y + r:.1f} "
            f"V{y + h - r:.1f} Q{x + w:.1f},{y + h:.1f} {x + w - r:.1f},{y + h:.1f} H{x:.1f} Z")


def nice_step(max_value):
    for s in (1, 2, 5, 10, 20, 25, 50, 100, 200, 250, 500, 1000):
        if max_value / s <= 6:
            return s
    return 2000


def legend():
    items = "".join(f'<li><span class="swatch s{i + 1}" aria-hidden="true"></span>{y}</li>'
                    for i, y in enumerate(YEARS))
    return f'<ul class="legend" aria-label="Legend: bar colour shows year">{items}</ul>'


# --------------------------------------------------------------------------- tables

def keyword_table(theme, rows, slug):
    theme_rows = sorted([r for r in rows if r["theme"] == theme], key=lambda r: -r["total"])
    col_max = {c: max(r[c] for r in theme_rows) or 1 for c in COLS}
    head = "".join(
        f'<th scope="col" aria-sort="none"><button type="button" data-sort="num">{COL_LABEL[c]}</button></th>'
        for c in COLS)
    body = []
    for r in theme_rows:
        cells = []
        for c in COLS:
            pct = r[c] / col_max[c] * 100
            cls = ' class="zero"' if r[c] == 0 else ""
            cells.append(f'<td{cls} data-value="{r[c]}"><span class="num">{fmt(r[c])}</span>'
                         f'<span class="databar" style="--w:{pct:.1f}" aria-hidden="true"></span></td>')
        body.append(f'<tr><th scope="row">{e(r["keyword"])}</th>{"".join(cells)}'
                    f'<td class="total" data-value="{r["total"]}">{fmt(r["total"])}</td></tr>')
    totals = "".join(f'<td data-value="{sum(r[c] for r in theme_rows)}">{fmt(sum(r[c] for r in theme_rows))}</td>'
                     for c in COLS)
    grand = sum(r["total"] for r in theme_rows)
    return f"""
<div class="table-wrap" role="region" aria-labelledby="tbl-{slug}-cap" tabindex="0">
<table class="sortable data" id="tbl-{slug}">
<caption id="tbl-{slug}-cap">Keyword frequency, {e(theme)}, by venue and year
<span class="cap-note">Sorted by total, highest first. Select a column heading to re-sort. A 0 means the keyword was not found.</span></caption>
<thead><tr><th scope="col" aria-sort="none"><button type="button" data-sort="text">Keyword</button></th>{head}
<th scope="col" aria-sort="descending"><button type="button" data-sort="num">Total</button></th></tr></thead>
<tbody>{"".join(body)}</tbody>
<tfoot><tr><th scope="row">All keywords</th>{totals}<td class="total">{fmt(grand)}</td></tr></tfoot>
</table>
</div>"""


def theme_totals(rows):
    t = OrderedDict((th, {c: 0 for c in COLS}) for th in THEMES)
    for r in rows:
        for c in COLS:
            t[r["theme"]][c] += r[c]
    return t


def summary_table(tt):
    head = "".join(f'<th scope="col">{COL_LABEL[c]}</th>' for c in COLS)
    body = ""
    for th, v in tt.items():
        letter = THEMES[th][0]
        body += (f'<tr><th scope="row">{letter}. {e(th)}</th>'
                 + "".join(f'<td>{fmt(v[c])}</td>' for c in COLS)
                 + f'<td class="total">{fmt(sum(v.values()))}</td></tr>')
    return f"""
<div class="table-wrap" role="region" aria-labelledby="tbl-themes-cap" tabindex="0">
<table class="data" id="tbl-themes">
<caption id="tbl-themes-cap">Total keyword occurrences per theme, by venue and year</caption>
<thead><tr><th scope="col">Theme</th>{head}<th scope="col">Total</th></tr></thead>
<tbody>{body}</tbody>
</table>
</div>"""


# --------------------------------------------------------------------------- page

def describe_theme(theme, rows):
    tr = sorted([r for r in rows if r["theme"] == theme], key=lambda r: -r["total"])
    top = ", ".join(f'{r["keyword"]} ({fmt(r["total"])})' for r in tr[:3])
    zeros = [r["keyword"] for r in tr if r["total"] == 0]
    s = f"Most frequent keywords overall: {top}."
    if zeros:
        s += f" Not found in any source: {', '.join(zeros)}."
    return s


def build():
    rows = load()
    tt = theme_totals(rows)

    # Overview charts -------------------------------------------------------
    venue_charts = []
    for venue in VENUES:
        groups = [(f"{THEMES[th][0]}. {SHORT[th]}", [tt[th][f"{venue}_{y}"] for y in YEARS]) for th in THEMES]
        mx = max(max(v) for _, v in groups)
        ttl = f"{venue.title()} sources: keyword occurrences per theme, 2021, 2023 and 2024"
        desc = "; ".join(f"{lab}: " + ", ".join(f"{y} {fmt(v)}" for y, v in zip(YEARS, vals))
                         for lab, vals in groups) + "."
        venue_charts.append(
            f'<figure class="chart-fig"><figcaption><h4>{venue.title()}</h4></figcaption>'
            f'{grouped_bar_svg("chart-" + venue, ttl, desc, groups, mx, "occurrences")}</figure>')

    top = sorted(rows, key=lambda r: -r["total"])[:20]
    top_items = [(r["keyword"], r["total"], r["theme"]) for r in top]
    top_desc = "Top 20 keywords by total occurrences: " + "; ".join(
        f"{k} {fmt(v)}" for k, v, _ in top_items) + "."
    top_chart = single_bar_svg("chart-top", "Top 20 keywords across all six sources", top_desc,
                               top_items, "occurrences")
    top_rows = "".join(
        f'<tr><td>{i}</td><th scope="row">{e(k)}</th><td class="text">{e(THEMES[t][0])}. {e(t)}</td><td>{fmt(v)}</td></tr>'
        for i, (k, v, t) in enumerate(top_items, 1))

    # Per-theme sections ------------------------------------------------------
    theme_sections = []
    for th, (letter, slug) in THEMES.items():
        kw = [r for r in rows if r["theme"] == th]
        found = sum(1 for r in kw if r["total"] > 0)
        theme_sections.append(f"""
<section class="theme" aria-labelledby="h-{slug}" id="{slug}">
<h3 id="h-{slug}"><span class="letter">{letter}.</span> {e(th)}</h3>
<p>{found} of {len(kw)} keywords appear at least once. {e(describe_theme(th, rows))}</p>
{keyword_table(th, rows, slug)}
<p class="seealso"><a href="#fig-{slug}">See the original figure for this theme</a></p>
</section>""")

    # Appendix A lists ----------------------------------------------------------
    appendix = []
    for th, (letter, slug) in THEMES.items():
        terms = [t.strip() for t in APPENDIX_A[th].split(",")]
        appendix.append(
            f'<div class="cat"><h3 id="a-{slug}"><span class="letter">{letter}.</span> {e(th)}</h3>'
            f'<p class="count">{len(terms)} keywords</p>'
            f'<ul class="terms">{"".join(f"<li>{e(t)}</li>" for t in terms)}</ul>'
            f'<p><a href="#{slug}">Frequency results for {e(th)}</a></p></div>')

    # Original figures ----------------------------------------------------------
    figs = []
    for img, label, slug in SLIDES:
        w, h = png_size(ROOT / img)
        if slug == "overview":
            alt = ("Heat map (treemap) of total keyword occurrences across all sources. Larger, lighter "
                   "boxes mean more occurrences. Largest: Online 1,338; Access 1,270; AI 852; "
                   "Asynchronous 654; Voice 648.")
            long = ("The treemap sizes and colours each keyword by its total across all six sources, from "
                    "dark red (fewest) to yellow (most, 1,338). The same totals appear in the "
                    '<a href="#tbl-top">Top 20 keywords table</a> and in each theme table. '
                    "The heat map also shows a box for <strong>Bias (170)</strong>, a term that does not "
                    "appear in the Appendix A keyword lists or the per-theme figures.")
            target = "#overview"
        else:
            th = next(t for t, (_, s) in THEMES.items() if s == slug)
            alt = (f"Bar chart of keyword counts for the {label} theme, in six panels: "
                   f"2021, 2023 and 2024 conference, and 2021, 2023 and 2024 journal. "
                   f"{describe_theme(th, rows)}")
            long = (f'Every value in this figure is reproduced in the <a href="#tbl-{slug}">'
                    f'{e(th)} table</a>, which can be read with a screen reader and sorted.')
            target = f"#{slug}"
        figs.append(f"""
<figure class="slide" id="fig-{slug}">
<img src="{img}" alt="{e(alt)}" loading="lazy" width="{w}" height="{h}">
<figcaption><strong>{e(label)}.</strong> {long}
<a href="{target}">Go to the accessible data</a> or <a href="{img}">open the full-size image</a>.</figcaption>
</figure>""")

    page = TEMPLATE.format(
        n_keywords=len(rows),
        n_found=sum(1 for r in rows if r["total"] > 0),
        grand=fmt(sum(r["total"] for r in rows)),
        appendix="\n".join(appendix),
        legend=legend(),
        venue_charts="\n".join(venue_charts),
        summary_table=summary_table(tt),
        top_chart=top_chart,
        top_rows=top_rows,
        theme_sections="\n".join(theme_sections),
        figures="\n".join(figs),
    )
    (ROOT / "index.html").write_text(page, encoding="utf-8")
    print("wrote index.html")


TEMPLATE = """<!DOCTYPE html>
<html lang="en" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Appendix: AI Discourse in Writing Center Scholarship</title>
<meta name="claude:search" content="An accessible online research appendix listing thematic keyword categories and keyword frequency counts from writing center conference and journal scholarship in 2021, 2023 and 2024. Readers browse grouped bar charts, sortable data tables and described original figures, and can download the data as CSV. Clean blue-and-white academic report layout.">
<meta name="description" content="Online appendix: thematic keyword categories and keyword frequency results for a study of AI discourse in writing center conference and journal scholarship, 2021 to 2024.">
<link rel="stylesheet" href="styles.css">
<script src="script.js" defer></script>
</head>
<body>
<a class="skip-link" href="#main">Skip to main content</a>

<header class="site-header">
  <div class="wrap">
    <p class="eyebrow">Online appendix to the research paper</p>
    <h1>AI Discourse in Writing Center Scholarship</h1>
    <p class="lede">Keyword categories and frequency results across writing center conference and journal publications from 2021, 2023 and 2024.</p>
  </div>
</header>

<nav class="toc" aria-label="Contents">
  <div class="wrap">
    <ol>
      <li><a href="#about">About</a></li>
      <li><a href="#appendix-a">Appendix A: Categories</a></li>
      <li><a href="#overview">Results overview</a></li>
      <li><a href="#by-theme">Results by theme</a></li>
      <li><a href="#figures">Original figures</a></li>
      <li><a href="#data">Data and notes</a></li>
      <li><a href="#accessibility">Accessibility</a></li>
    </ol>
  </div>
</nav>

<main id="main" tabindex="-1">
<div class="wrap">

<section id="about" aria-labelledby="about-h">
  <h2 id="about-h">About this appendix</h2>
  <p>This site is the online appendix to the research paper. It presents the thematic categories and keywords used to analyse AI discourse in writing center scholarship, and the number of times each keyword appeared in each source.</p>
  <dl class="facts">
    <div><dt>Sources</dt><dd>Conference and journal publications</dd></div>
    <div><dt>Years</dt><dd>2021, 2023, 2024</dd></div>
    <div><dt>Thematic categories</dt><dd>5</dd></div>
    <div><dt>Keywords</dt><dd>{n_keywords} ({n_found} found at least once)</dd></div>
    <div><dt>Total occurrences</dt><dd>{grand}</dd></div>
  </dl>
  <p>Every chart on this page has a data table with the same numbers. Tables can be sorted, and the full data set can be <a href="data/keyword_counts.csv" download>downloaded as a CSV file</a>.</p>
</section>

<section id="appendix-a" aria-labelledby="appendix-a-h">
  <h2 id="appendix-a-h">Appendix A: Thematic categories and keywords</h2>
  <p>Keywords were grouped into five thematic categories. Each list below is the full set of search terms for that category.</p>
  <div class="cat-grid">
  {appendix}
  </div>
</section>

<section id="overview" aria-labelledby="overview-h">
  <h2 id="overview-h">Results overview</h2>

  <h3 id="themes-h">Occurrences per theme, by venue and year</h3>
  <p>Conference and journal sources are shown in separate panels because their totals differ in size; each panel has its own scale. Theme names are shortened in the charts (A to E match Appendix A). Values are labelled on every bar, and the table below gives the same numbers.</p>
  {legend}
  <div class="chart-pair">
  {venue_charts}
  </div>
  {summary_table}

  <h3 id="top-h">Top 20 keywords across all sources</h3>
  <p>Totals combine all six sources. <em>Online</em>, <em>Access</em> and <em>AI</em> occur most often.</p>
  <figure class="chart-fig wide">{top_chart}</figure>
  <div class="table-wrap" role="region" aria-labelledby="tbl-top-cap" tabindex="0">
  <table class="data" id="tbl-top">
  <caption id="tbl-top-cap">Top 20 keywords by total occurrences</caption>
  <thead><tr><th scope="col" class="text">Rank</th><th scope="col">Keyword</th><th scope="col" class="text">Theme</th><th scope="col">Total</th></tr></thead>
  <tbody>{top_rows}</tbody>
  </table>
  </div>
</section>

<section id="by-theme" aria-labelledby="by-theme-h">
  <h2 id="by-theme-h">Results by theme</h2>
  <p>Each table lists every keyword in the category with its count in each source. The shaded bar behind a number shows its size relative to the largest value in that column; it is decorative, and the number carries the information.</p>
  {theme_sections}
</section>

<section id="figures" aria-labelledby="figures-h">
  <h2 id="figures-h">Original figures</h2>
  <p>These are the figures as they appear in the paper. Each one has a text description, and its data is in the tables above.</p>
  {figures}
</section>

<section id="data" aria-labelledby="data-h">
  <h2 id="data-h">Data and notes</h2>
  <ul>
    <li><a href="data/keyword_counts.csv" download>Download keyword_counts.csv</a> (one row per keyword; columns for each venue and year).</li>
    <li>Counts are the number of times each keyword appeared in each source. A count of 0 means the keyword was not found.</li>
    <li>The values were transcribed from the paper's figures, and the totals match the heat map.</li>
    <li>The heat map shows <em>Bias</em> (170 occurrences), which is not listed in Appendix A or in the per-theme figures, so it is not in the tables.</li>
    <li>Some keywords overlap. For example, a search for <em>Prompt</em> may also match <em>Prompting</em>, and <em>Critical</em> may match <em>Critical thinking</em>.</li>
  </ul>
</section>

<section id="accessibility" aria-labelledby="accessibility-h">
  <h2 id="accessibility-h">Accessibility</h2>
  <p>This site aims to meet <abbr title="Web Content Accessibility Guidelines">WCAG</abbr> 2.2 level AA.</p>
  <ul>
    <li>Every chart has a text description and a data table with the same values.</li>
    <li>Colour is never the only cue: bars are labelled with their values, and year is given in the legend, tooltips and tables.</li>
    <li>The colours were checked for colour-vision deficiencies, and text meets AA contrast in light and dark modes.</li>
    <li>The page works with a keyboard alone, at up to 400% zoom, without JavaScript, and in Windows High Contrast (forced colours) mode.</li>
    <li>Motion is kept to a minimum, and the page follows your system's light or dark setting.</li>
  </ul>
</section>

</div>
</main>

<footer class="site-footer">
  <div class="wrap">
    <p>Online appendix: AI Discourse in Writing Center Scholarship. <a href="#main">Back to top</a></p>
  </div>
</footer>
<div id="tooltip" class="tooltip" aria-hidden="true" hidden></div>
</body>
</html>
"""

if __name__ == "__main__":
    build()
