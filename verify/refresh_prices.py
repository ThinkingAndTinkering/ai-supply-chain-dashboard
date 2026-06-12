#!/usr/bin/env python3
"""Silicon Atlas price refresh (option 1).

Pulls current market caps, trailing 12-month returns, and forward P/Es for all
public names via yfinance, then rewrites three things inside index.html:
  1. the `const ASOF=...` line (price close date; research date is preserved)
  2. every inline `cap:` value in COMPANIES (USD billions)
  3. the `const PERF = {...}` and `const PE = {...}` overlay maps

It does NOT touch narratives, stat lines, capex, contracts, backlogs, choke
points, AX/GN maps — those are research, refreshed quarterly (see CLAUDE.md).

Usage:
  python3 verify/refresh_prices.py            # dry run: fetch + show diff
  python3 verify/refresh_prices.py --write    # apply to index.html
After --write, run `python3 verify/check.py` to re-verify the page.
"""
import argparse, re, sys, time
from pathlib import Path

try:
    import yfinance as yf
except ImportError:
    sys.exit("yfinance not installed: pip3 install yfinance")

HTML = Path(__file__).resolve().parent.parent / "index.html"

# company id (in index.html) -> Yahoo Finance symbol. Public names only.
TICKERS = {
    "asml": "ASML", "amat": "AMAT", "lrcx": "LRCX", "klac": "KLAC",
    "snps": "SNPS", "cdns": "CDNS", "arm": "ARM",
    "tsm": "TSM", "samsung": "005930.KS", "smic": "0981.HK",
    "hynix": "000660.KS", "mu": "MU", "wdc": "WDC", "stx": "STX",
    "nvda": "NVDA", "avgo": "AVGO", "amd": "AMD", "intc": "INTC",
    "qcom": "QCOM", "mrvl": "MRVL", "mpwr": "MPWR",
    "anet": "ANET", "alab": "ALAB", "cohr": "COHR", "cien": "CIEN",
    "crdo": "CRDO", "lite": "LITE", "aph": "APH",
    "dell": "DELL", "smci": "SMCI", "cls": "CLS", "vrt": "VRT",
    "etn": "ETN", "eqix": "EQIX", "dlr": "DLR",
    "gev": "GEV", "ceg": "CEG", "vst": "VST", "nee": "NEE",
    "tln": "TLN", "oklo": "OKLO",
    "msft": "MSFT", "amzn": "AMZN", "googl": "GOOGL", "orcl": "ORCL",
    "crwv": "CRWV", "nbis": "NBIS", "iren": "IREN",
    "aapl": "AAPL", "meta": "META", "tsla": "TSLA",
    "pltr": "PLTR", "crm": "CRM", "now": "NOW",
}

MIN_OK = 40          # abort --write if fewer tickers fetched cleanly
CAP_WARN_PCT = 40    # warn on cap moves larger than this (split / symbol issue?)


def fi_get(t, *keys):
    try:
        fi = t.fast_info
    except Exception:
        return None
    for k in keys:
        for getter in (lambda: fi[k], lambda: getattr(fi, k)):
            try:
                v = getter()
                if v:
                    return v
            except Exception:
                pass
    return None


def info_get(t, key):
    try:
        return (t.info or {}).get(key)
    except Exception:
        return None


_fx_cache = {}
def usd_rate(currency):
    """Units of `currency` per 1 USD."""
    if currency in (None, "USD"):
        return 1.0
    if currency not in _fx_cache:
        r = fi_get(yf.Ticker(f"{currency}=X"), "lastPrice", "last_price")
        _fx_cache[currency] = float(r) if r else None
    return _fx_cache[currency]


def fmt_cap(b):
    return f"{b:.1f}" if b < 100 else f"{round(b)}"


def fetch(symbol):
    """-> dict(capB, perf, pe, close_date) — fields None when unavailable."""
    out = {"capB": None, "perf": None, "pe": None, "close_date": None}
    t = yf.Ticker(symbol)

    hist = None
    try:
        hist = t.history(period="1y", auto_adjust=True)
    except Exception:
        pass
    if hist is not None and len(hist) > 20:
        closes = hist["Close"].dropna()
        out["perf"] = round((closes.iloc[-1] / closes.iloc[0] - 1) * 100)
        out["close_date"] = closes.index[-1].date()

    cap = fi_get(t, "marketCap", "market_cap") or info_get(t, "marketCap")
    cur = fi_get(t, "currency") or info_get(t, "currency") or "USD"
    if cap:
        fx = usd_rate(cur)
        if fx:
            out["capB"] = float(cap) / fx / 1e9

    pe = info_get(t, "forwardPE")
    if pe and 0 < pe < 1000:
        out["pe"] = round(float(pe), 1)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true", help="apply changes to index.html")
    args = ap.parse_args()

    html = HTML.read_text()

    old_caps = {m.group(1): m.group(2) for m in
                re.finditer(r"\{id:'(\w+)',[^\n]*?cap:(null|[\d.]+)", html)}
    m_perf = re.search(r"const PERF = \{(.*?)\};", html, re.S)
    m_pe = re.search(r"const PE = \{(.*?)\};", html, re.S)
    m_asof = re.search(r"const ASOF=\{close:'([^']*)',closeIso:'([^']*)',research:'([^']*)'\};", html)
    if not (m_perf and m_pe and m_asof):
        sys.exit("index.html markers not found (ASOF / PERF / PE) — file format changed?")
    old_perf = dict(re.findall(r"(\w+):(-?[\d.]+)", m_perf.group(1)))
    old_pe = dict(re.findall(r"(\w+):(-?[\d.]+)", m_pe.group(1)))

    print(f"Fetching {len(TICKERS)} tickers via yfinance…\n")
    results, warnings = {}, []
    for cid, sym in TICKERS.items():
        r = fetch(sym)
        results[cid] = r
        ok = "✓" if (r["capB"] and r["perf"] is not None) else "✗"
        print(f"  {ok} {sym:<10} cap ${r['capB']:.0f}B  12-mo {r['perf']:+d}%  fwdPE {r['pe'] or '—'}"
              if r["capB"] and r["perf"] is not None else f"  ✗ {sym:<10} fetch failed")
        time.sleep(0.15)

    good = {cid: r for cid, r in results.items() if r["capB"] and r["perf"] is not None}
    print(f"\n{len(good)}/{len(TICKERS)} tickers fetched cleanly.")

    # diff report
    print(f"\n{'id':<9}{'cap old':>9}{'cap new':>9}{'Δ%':>7}   {'12mo old':>8}{'12mo new':>9}   {'PE old':>7}{'PE new':>7}")
    for cid, r in good.items():
        oc = old_caps.get(cid)
        oc = float(oc) if oc not in (None, "null") else None
        nc = r["capB"]
        dpct = (nc / oc - 1) * 100 if oc else 0
        if oc and abs(dpct) > CAP_WARN_PCT:
            warnings.append(f"{cid}: market cap moved {dpct:+.0f}% (${oc:.0f}B → ${nc:.0f}B) — split or symbol issue?")
        print(f"{cid:<9}{oc if oc else '—':>9}{fmt_cap(nc):>9}{dpct:>+6.0f}%   "
              f"{old_perf.get(cid,'—'):>8}{r['perf']:>+9d}   {old_pe.get(cid,'—'):>7}{str(r['pe'] or '—'):>7}")

    for w in warnings:
        print(f"\n⚠  {w}")

    if not args.write:
        print("\nDRY RUN — no changes written. Re-run with --write to apply.")
        return

    if len(good) < MIN_OK:
        sys.exit(f"\nABORT: only {len(good)} clean fetches (<{MIN_OK}). Not writing.")

    # 1. ASOF line (price close date; research date preserved)
    dates = [r["close_date"] for r in good.values() if r["close_date"]]
    close = max(set(dates), key=dates.count)
    asof_new = (f"const ASOF={{close:'{close.strftime('%b')} {close.day} {close.year}',"
                f"closeIso:'{close.isoformat()}',research:'{m_asof.group(3)}'}};")
    html = html.replace(m_asof.group(0), asof_new)

    # 2. inline caps (skip ids that failed — old value kept)
    for cid, r in good.items():
        html = re.sub(rf"(\{{id:'{cid}',[^\n]*?cap:)(null|[\d.]+)",
                      lambda m: m.group(1) + fmt_cap(r["capB"]), html, count=1)

    # 3. PERF + PE maps (full rewrite; PERF wins over inline p at runtime)
    perf_map = {**old_perf, **{cid: str(r["perf"]) for cid, r in good.items()}}
    pe_map = {**old_pe, **{cid: str(r["pe"]) for cid, r in good.items() if r["pe"]}}
    def js_map(d):
        items = [f"{k}:{v}" for k, v in d.items()]
        lines, line = [], ""
        for it in items:
            if len(line) + len(it) > 110:
                lines.append(line.rstrip(","))
                line = ""
            line += it + ","
        lines.append(line.rstrip(","))
        return "{" + ",\n".join(lines) + "}"
    html = re.sub(r"const PERF = \{.*?\};", f"const PERF = {js_map(perf_map)};", html, flags=re.S)
    html = re.sub(r"const PE = \{.*?\};", f"const PE = {js_map(pe_map)};", html, flags=re.S)

    HTML.write_text(html)
    print(f"\nWROTE index.html — prices as of {close.isoformat()}, {len(good)} names refreshed.")
    print("Note: narratives/stat lines/capex/contracts unchanged (research layer — quarterly refresh).")
    print("Next: python3 verify/check.py")


if __name__ == "__main__":
    main()
