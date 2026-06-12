# Silicon Atlas — Quarterly Research Refresh

You are running unattended (headless) inside the Silicon Atlas project directory. Your job is the
QUARTERLY research refresh of `index.html` — the slow-moving "bigger picture" data. The fast-moving
price layer (market caps, 12-mo returns, forward P/Es) has already been refreshed by
`verify/refresh_prices.py` before you started; do not redo it.

Read `CLAUDE.md` first — it documents the file's structure, conventions, and gotchas.
A backup of index.html was taken before this run (verify/backups/).

## What to refresh (in priority order)

Research each item with web searches against primary sources (IR releases, filings, major outlets).
Verify any load-bearing number with two independent sources where possible.

1. **Hyperscaler capex** — calendar-year actuals + current-year guidance for Microsoft, Amazon,
   Alphabet, Meta, Oracle. Update: `CAPEX.series` (add the new year if a calendar year has closed,
   keeping 5 columns by dropping the oldest), `CAPEX.note`, the capex KPI in `KPIS`, the hero lede
   figure, the Sankey source-node values + pool note in `SK`, and `$('#capexnote')` text.
2. **Cloud backlogs / RPO** — Oracle, Microsoft, Alphabet, AWS, CoreWeave, Nebius, Dell AI backlog,
   Vertiv. Update `BACKLOGS` and the backlog KPI value in `KPIS`.
3. **Major AI-infrastructure contracts** — verify the values on existing `EDGES` labels (cloud
   commitments, chip-supply deals, investments, power PPAs); correct any that changed; ADD any new
   commitment ≥ $10B or ≥ 1GW announced since the last research date, wiring new edges between
   existing company ids only.
4. **Choke points** — is HBM still sold out? HDD still allocated? Turbine queue length? CoWoS
   status? Grid constraints? Update `CHOKES` values/descriptions/stamps and the `LAYERS` stat
   column (`v`/`k` fields) where stale.
5. **Private labs** — latest valuations, revenue run-rates, flagship models for OpenAI, Anthropic,
   xAI, Mistral, DeepSeek (cap, capNote, stat line `s`, narrative `r` if materially changed).
6. **Company stat lines** — refresh the `s` field (latest quarter, headline numbers) for at least
   the 15 largest names and any company whose story broke (guidance cut, mega-deal, management
   change). Update `GN` (headline growth) where you update `s`. Update bull/bear (`g`/`b`) ONLY if
   the thesis materially changed.
7. **Stress signals** — check each `STRESS` entry is still true (Oracle credit, circular financing,
   SaaS de-rating, OpenAI commitments vs revenue…). Rewrite stale ones; replace any that resolved
   with whatever the market now actually worries about.
8. **Dates** — set `ASOF.research` (the `const ASOF=` line) to today. Leave `close`/`closeIso`
   alone (the price script owns those).

## Rules

- Data-only edits. Do NOT touch CSS, layout, chart code, or design.
- Keep the house style of stat lines: `<b>` for headline numbers, `·` separators, terse.
- Never invent a number. If you cannot verify a figure, keep the old one and append "(as of <old
  date>)" to its label rather than guessing. Flag soft figures "reported" / "company-stated".
- Keep internal consistency: if you change a capex number, the hero lede, KPI, Sankey, capex note
  and chart must all agree (this exact inconsistency was a prior QA finding — see CLAUDE.md).
- Company set is fixed at 61. Do not add or remove companies; new deals only between existing ids.

## When done

1. Run `python3 verify/check.py` — it must end with `PASS: 0 assert fails, 0 console errors`.
   If it fails, fix index.html until it passes.
2. Append a dated entry to `verify/refresh-logs/CHANGELOG.md`: bullets of every number you changed
   (old → new), every edge added/corrected, and anything you could NOT verify.
3. Update the data-provenance dates in `CLAUDE.md`.
