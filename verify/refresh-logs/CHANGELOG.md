# Silicon Atlas — Data Refresh Changelog

## 2026-06-12 — initial build + first price refresh
- Initial dataset: 61 companies, caps at Jun 11 2026 closes; 13-agent research workflow
  (capex, contracts, perf, fwd P/E, exposure — all adversarially verified).
- First `refresh_prices.py --write` run: 54/54 tickers via yfinance; prices re-stamped to
  Jun 12 2026. Notable basis changes vs initial curation: TSM cap $1.84T → $2.21T (Yahoo
  extrapolates full company from ADR — internally consistent with +100% 12-mo); forward
  P/Es now Yahoo-basis (e.g. NVDA 20.6 → 16.1, different EPS-year convention than
  stockanalysis). PERF map now covers all 54 public names.
- Research layer (capex/contracts/chokes/narratives) unchanged — next due 2026-08-15.
