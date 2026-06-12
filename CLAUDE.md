# Silicon Atlas — AI Supply Chain Investor Dashboard

## Purpose
A single-page interactive **investor dashboard** ("an investor's console") covering the entire AI ecosystem and supply chain — 61 companies across 10 layers (design & equipment → fabrication → memory/storage → chips & accelerators → networking & optics → systems & data centers → power & energy → clouds → AI models → applications). Investor-first framing: capital flows, market caps, 12-month returns, forward P/Es, AI-exposure, capex, contracted backlogs, choke points, stress signals.

Third artifact in the AI-ecosystem family (siblings in `../ai-ecosystem-explorer/`: `index.html` = educational 3D explorer, 36 cos; `the-machine.html` = quantitative essay, 61 cos). This one is the **console**. The 61-company universe and base metrics were ported from the-machine's `const C`.

## Tech Stack
- Single self-contained `index.html` (~1,150 lines) — no build step; needs internet for CDNs
- Apache ECharts **5.5.1** (jsdelivr): Sankey, force graph, treemap, scatter, stacked bars, h-bars
- Vanilla JS + CSS; Google Fonts: **Fraunces** (display serif), **Inter** (UI), **IBM Plex Mono** (every numeral)
- Dark-only "midnight desk" design (see Design Language)

## Page Anatomy
1. **Hero** — serif headline, KPI band (6 count-up KPIs), CSS-marquee ticker tape (50 public names, cap + 12-mo return)
2. **01 The Flow of Capital** — 6-depth Sankey: capex sources → ~$935B pool → categories → suppliers → TSMC/HBM → fab equipment. Values = guidance/run-rates, flagged illustrative. **Lab treatment (user-requested fix, Jun 12):** AI labs appear as sources ONLY for genuine self-build — `OpenAI (direct)` $30B est (Stargate equity + Broadcom XPUs) and `xAI (Colossus)` $25B est (gold-tinted #a89272, matching treemap private-lab convention); xAI was pulled out of "Sovereign & other" (60→45). Rented compute (OpenAI→Oracle/Azure/AWS/CoreWeave, Anthropic→all three clouds) intentionally stays inside those funders' bars — double-count otherwise; the "Where are the AI labs?" note under the chart explains this to readers. Downstream links rebalanced (+50: compute 545, networking 83, facilities 195, power 112; NVDA 355, AVGO·MRVL 106, AMD 45, gen&grid 64...).
3. **02 The Stack** — 10 layer rows × company chips (cap + perf), layer stat column
4. **03 The Dependency Web** — force graph, 61 nodes / ~110 typed edges, 8 lenses (All / Taiwan risk / Memory / Power / OpenAI web / Anthropic web / Custom-vs-merchant silicon / Circular $) + **directional focus mode**: click a node → inbound supplier edges steel `#7c97b5`, outbound customer edges brass `#c9a35c`, second click opens the drawer, empty-canvas click resets. Lens objects support `edge`, `edgeColor(e)`, `border(nodeId)`, `focus`. App-layer SaaS (CRM/NOW) are anchored via real partnership edges (Agentforce models, Hyperforce-on-AWS, ServiceNow×NVIDIA Apriel, Now Assist on Azure) — without edges they drift to the rim
5. **04 The Market's Map** — treemap (area=cap, color=12-mo return, private labs gold-bordered; sliver labels gated by cell size via `labelLayout`) ⇄ scatter (return vs growth, log x; points clickable) + color legend + **sortable screener table** (ticker/layer/cap/12-mo/fwd P/E/growth/AI-DC, CSV export)
6. **05 The Capex Engine** — stacked hyperscaler capex 2022–2026E (verified actuals) + backlog/RPO h-bars
7. **06 The Risk Console** — 8 choke-point cards with red rubber-stamp overprints (stamp-in animation) + 7 stress signals
8. **Detail drawer** — per company: cap, 12-mo, fwd P/E, AI/DC-exposure meter, position, latest tape, bull/bear, supplies→/depends-on→ chips (navigable). Openable from chips, tape, treemap, graph, choke cards

## Design Language ("midnight desk")
Synthesized from a 3-agent design panel (Midnight Desk / Broadsheet / Schematic personas). **No neon** (standing user mandate). Warm ivory ink `#e9e5da` on layered ink `#08090d/#0d1016/#12161f`; ONE accent: brass `#c9a35c`; sage `#7da794` gains / muted oxblood `#c08484` losses, stamp red `#c25e50`. 10-layer muted hue ramp in CSS vars `--l0..--l9` — must match JS `LAYERS[].c` and `ETYPES`. Details: paper-grain (SVG feTurbulence) + desk-lamp radial + faint blueprint grid; panels = plates with hairline borders and **crop-mark corners**; **FIG. NN** auto-numbering via CSS counters on `.phead > .t`; italic Fraunces section deks; dotted ledger gridlines, no axis lines; serif for narrative, mono for every number.

## Data & Provenance
- Market caps = **Jun 11 2026 closes** (ported from the-machine); 12-mo returns ≈ Jun 12 2025 → Jun 11/12 2026 (Asian listings in local price terms)
- Gap-fill research (2026-06-12) via 13-agent workflow (5 researchers + 5 adversarial verifiers + 3 design agents), all topics verified:
  - 12-mo returns for 26 tickers (PERF map) — incl. surprises verified real: MU +769% ($1.12T cap), SK Hynix +796%, KLA 10-for-1 split effective Jun 12, MSFT −18%, NOW −49%
  - Calendar-year capex actuals 2022–25 + 2026 guidance (CAPEX) — big-four 2026 ≈ $725B, +77% YoY
  - Contract flows: 22 verified, 2 corrected (NVIDIA→OpenAI $100B LOI lapsed → $30B invest; SoftBank $30B not lead), 10+ added (OpenAI→AWS $138B, Amazon→OpenAI $50B, Google→Anthropic $40B, Meta→AMD 6GW…)
  - Fwd P/Es (stockanalysis.com) + AI/DC-exposure estimates (3 corrections applied: DELL 30, MU 56, TLN basis)
- Known soft spots: Sankey category splits (~58/9/21/12%) are illustrative; neocloud/sovereign capex pool entries are estimates; edges marked ◦ are representative, not contract-confirmed
- Multi-agent QA pass (design critic, investor-utility critic, code reviewer + adversarial verdict filter) run before ship

## Deployment
**Live: https://silicon-atlas.onrender.com** — Render static site `srv-d8m4oqs8aovs73ea7upg`
(workspace tea-d65stirnv86c73dv9a9g), auto-deploys from `main` of
`ThinkingAndTinkering/ai-supply-chain-dashboard` (public), publishPath ".", no build command.
Mirror: https://thinkingandtinkering.github.io/ai-supply-chain-dashboard/ (GitHub Pages, also
branch-deployed from `main` root) — both republish on every push.
Render API key lives in the Render MCP server config inside `~/.claude.json` (Bearer header) —
use the MCP tools when mounted, or the REST API with that key when not.
`.gitignore` keeps screenshots, backups, and refresh logs out of the repo (CHANGELOG.md is tracked).

## How to Run / Verify
- Open `index.html` directly, or `python3 -m http.server 8124` → http://localhost:8124/
- `python3 verify/check.py` — starts its own server if needed; asserts structure (61 chips/10 layers/6 KPIs/8 chokes/7 signals/5 charts), drawer + lens + toggle interactions, console errors; writes 11 screenshots to `verify/`
- Requires `pip install playwright && playwright install chromium`

## Data Refresh System (two layers)
**Price layer — on demand:** `python3 verify/refresh_prices.py` (dry-run diff) / `--write` (apply).
Pulls caps, 12-mo returns, fwd P/Es for all 54 public names via yfinance (KS/HK caps FX-converted
to USD), then rewrites exactly three things in index.html: the `const ASOF=` line (close date),
inline `cap:` values, and the `PERF`/`PE` maps. At runtime PERF **wins over inline `p`**. All as-of
dates render from `ASOF` via `.d-close`/`.d-research`/`.du-*` spans — never hand-edit date strings.
Aborts `--write` if <40 clean fetches; warns on >40% cap moves (split/symbol check). Fwd P/E basis
is Yahoo after any refresh (≠ stockanalysis initial values — different EPS-year convention).

**Publishing:** on PASS, `quarterly_refresh.sh` commits and pushes to `main`, which auto-deploys the
live site. After a MANUAL `refresh_prices.py --write`, push yourself: `git add -A && git commit && git push`.

**Research layer — quarterly (launchd):** `~/Library/LaunchAgents/com.louischang.silicon-atlas-quarterly.plist`
fires `verify/quarterly_refresh.sh` on **Feb/May/Aug/Nov 15, 09:00 local** (post-big-four-earnings).
The script: backs up index.html → runs price refresh → runs headless `claude -p` with
`verify/quarterly_refresh_prompt.md` (capex, backlogs, contracts ≥$10B, choke points, lab
valuations, stat lines, stress signals, ASOF.research) under `--permission-mode acceptEdits` +
allowlisted tools → runs `verify/check.py`; on FAIL it **restores the backup**. Logs to
`verify/refresh-logs/refresh-YYYY-MM-DD.log`; changes recorded in `verify/refresh-logs/CHANGELOG.md`;
macOS notification on completion. Manual run: `verify/quarterly_refresh.sh` (`--smoke` = harness
test only). launchd runs missed jobs on wake if the Mac was asleep; skipped entirely if powered off.
Manage: `launchctl unload/load ~/Library/LaunchAgents/com.louischang.silicon-atlas-quarterly.plist`.

## Status
Complete (built + verified 2026-06-12). PASS: 0 assert fails, 0 console errors, desktop + mobile screenshots reviewed. QA pass applied all 9 confirmed major findings: backlog label clip, treemap sliver labels, $725B/$710B internal consistency (midpoints in chart, top-of-range flagged everywhere), overlapping-RPO honesty notes, screener table added, China-capex honesty on Sankey pool, drawer focus trap (role=dialog, Tab cycling, focus restore), responsive breakpoint moved from frozen JS to CSS media queries, edge-hue legibility. Not deployed (could go to Render/Netlify as a static site like siblings).

## Gotchas / Conventions
- Layer colors live in THREE places that must stay in sync: CSS `--l0..--l9`, JS `LAYERS`, JS `ETYPES`
- Mobile: Sankey stays horizontal inside `.scrollx` wrapper (min-width 940px) — vertical orient collided labels
- `.phead > .t` direct-child selector matters: FIG counter must not hit the hint span inside `.r`
- Treemap label uses `p.data.lab`; click handlers registered ONCE (re-registering on toggle stacks duplicates)
- Data refresh: use the refresh system above (never hand-edit dates — they flow from `const ASOF`); AX/GN maps and narratives are research-layer only
- `refresh_prices.py` regexes anchor on `const ASOF={...}`, `const PERF = {`, `const PE = {`, and per-line `{id:'x',...cap:N` — renaming those breaks it (it aborts loudly)
- **Graph setOption must use notMerge (`,true`)** for every lens/focus/clear change: merge mode preserves the user's roam zoom/pan while the force relayout re-centers — panned viewport + recentered layout = blank canvas (bug reproduced & fixed Jun 12; repro: `verify/repro_blank.py`)
