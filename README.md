# Silicon Atlas

**An investor's console for the AI supply chain** — 61 companies across 10 layers, from EUV
lithography to AI applications, on one self-contained page.

Live: **https://silicon-atlas.onrender.com**
(mirror: https://thinkingandtinkering.github.io/ai-supply-chain-dashboard/)

- **The Flow of Capital** — where ~$900B of 2026 data-center capex goes, as a Sankey
- **The Stack** — ten layers of clickable company cards (bull/bear, metrics, dependencies)
- **The Dependency Web** — who depends on whom, with risk lenses (Taiwan, memory, power,
  OpenAI/Anthropic webs, custom-vs-merchant silicon, circular financing) and directional
  supplier/customer tracing
- **The Market's Map** — performance treemap, return-vs-growth scatter, sortable screener w/ CSV
- **The Capex Engine** — verified hyperscaler capex history + contracted backlogs
- **The Risk Console** — choke points and stress signals

Single HTML file, ECharts 5, no build step. Prices refresh via `verify/refresh_prices.py`
(yfinance); research layer refreshes quarterly via a scheduled headless agent — see `CLAUDE.md`
for the full maintenance system and data provenance.

**Not investment advice.** A dated research artifact assembled from public sources; the as-of
stamps in the page are authoritative.
