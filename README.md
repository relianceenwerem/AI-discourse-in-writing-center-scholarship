# AI Discourse in Writing Center Scholarship — Online Appendix

An accessible website that serves as the appendix to the research paper. It presents:

- **Appendix A** — the five thematic categories and their keywords
- **Results overview** — keyword occurrences per theme by venue (conference, journal) and year (2021, 2023, 2024), and the top 20 keywords
- **Results by theme** — a sortable table of every keyword's count in each source
- **Original figures** — the paper's charts, each with a text description and a link to its data
- **Data download** — [`data/keyword_counts.csv`](data/keyword_counts.csv)

## Accessibility

Built to WCAG 2.2 AA: semantic landmarks and headings, a skip link, keyboard-operable sortable
tables (`aria-sort` with a live announcement), a data table and text description for every chart,
value labels on every bar so colour is never the only cue, a colour-vision-checked palette,
light and dark modes, forced-colours (High Contrast) support, reflow down to 320 px, and no
dependence on JavaScript. Checked with axe-core (no violations).

## Files

| Path | Purpose |
|---|---|
| `index.html` | The site (generated — do not edit by hand) |
| `styles.css`, `script.js` | Styling; optional table sorting and chart tooltips |
| `data/keyword_counts.csv` | Source data, transcribed from the paper's figures |
| `build.py` | Regenerates `index.html` from the CSV |
| `images/` | The paper's figures, trimmed for the web |
| `Slide*.PNG`, `WLN Appendix .pdf` | Original materials |

To change the data or text, edit `data/keyword_counts.csv` or `build.py`, then run:

```bash
python3 build.py
```

## Publishing with GitHub Pages

In the repository on GitHub: **Settings → Pages → Build and deployment → Source: Deploy from a branch**,
choose the branch and the `/ (root)` folder, and save. The site will appear at
`https://<your-username>.github.io/AI-discourse-in-writing-center-scholarship/`.
