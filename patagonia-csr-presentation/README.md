# Sustainability & CSR — A Patagonia Case Study

**Deliverable:** `Patagonia-CSR-Case-Study.pdf` (22 slides, 16:9).

The deck is authored as HTML (`index.html`) and rendered to PDF with headless Chromium:

```bash
node build-pdf.js                      # writes Patagonia-CSR-Case-Study.pdf
node build-pdf.js out.pdf previews/    # also writes one PNG per slide
```

Requires Node and Playwright. Fonts (Fraunces, Inter, DM Mono, Caveat — SIL OFL) and d3 (ISC) are bundled in `fonts/` and `vendor/`.
The topographic backgrounds are generated from seeded noise, so they render the same every time.
