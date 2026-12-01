"""Build a synthetic dataset in exactly the CMIE Prowess file layout used by Fair_Value_NN_Prowess_v2.ipynb.

The numbers are invented: 60 fictitious companies whose price-to-book depends on profitability, growth,
leverage and sector, plus noise. They let anyone without a Prowess licence run the notebook end to end and
check that it reproduces. They carry no economic meaning.

Usage:  python tools/make_synthetic_sample.py            (writes data/synthetic_sample/)
"""
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "data" / "synthetic_sample"
RNG = np.random.default_rng(2026)
N = 60
FIELDS = ["Year", "Months", "Revenue From Operations", "Other Income", "Finance Cost", "Depreciation & Amortisation",
          "Total profit before tax", "Total profit (loss) for period", "Share Capital", "Reserves & Surplus",
          "Minority interest", "Long term Borrowings", "Short Term Borrowings", "Assets", "Cash & Bank Balances",
          "Net cash flow from operating activities", "Dividend Paid", "Net worth", "Operating Profit"]
INDUSTRIES = {"Computers - Software & IT Services": 1.2, "Pharmaceuticals": 0.8, "Passenger Cars & Utility Vehicles": 0.6,
              "Heavy Electrical Equipment": 0.9, "Cement & Cement Products": 0.4, "Iron & Steel": -0.5,
              "Refineries & Marketing": -0.6, "Power Generation": -0.4, "Diversified FMCG": 1.4, "Paints": 1.3,
              "Telecom - Cellular & Fixed line services": 0.3, "Residential, Commercial Projects": 0.2}

def f(x, nd=2):
    return "" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.{nd}f}"

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    codes = [str(900000 + i) for i in range(N)]
    names = [f"Synthetic Company {i:02d} Ltd." for i in range(N)]
    inds = RNG.choice(list(INDUSTRIES), N)
    years = list(range(2011, 2027))                     # financial years ending 31 March
    months = pd.date_range("2010-01-31", "2026-10-31", freq="ME")

    fin = {}                                            # (code, year) -> dict of fields (standalone)
    logpb = {}
    for c, ind in zip(codes, inds):
        roe0, g0, de0 = RNG.uniform(0.04, 0.30), RNG.uniform(0.0, 0.18), RNG.uniform(0.0, 1.5)
        sales, book = RNG.uniform(2000, 60000), None
        book = sales * RNG.uniform(0.3, 1.2)
        for y in years:
            g = g0 + RNG.normal(0, 0.05); roe = roe0 + RNG.normal(0, 0.03); de = max(0.0, de0 + RNG.normal(0, 0.15))
            sales *= 1 + g
            pat = roe * book
            debt = de * book
            interest = 0.08 * debt
            dep = 0.04 * sales
            oth = 0.01 * sales
            pbt = pat / 0.75
            assets = book + debt + 0.3 * sales
            fin[(c, y)] = {"Year": f"31-03-{y}", "Months": "12", "Revenue From Operations": sales, "Other Income": oth,
                           "Finance Cost": interest, "Depreciation & Amortisation": dep, "Total profit before tax": pbt,
                           "Total profit (loss) for period": pat, "Share Capital": 0.05 * book,
                           "Reserves & Surplus": 0.95 * book, "Minority interest": 0.0, "Long term Borrowings": 0.6 * debt,
                           "Short Term Borrowings": 0.4 * debt, "Assets": assets, "Cash & Bank Balances": 0.05 * sales,
                           "Net cash flow from operating activities": pat * RNG.uniform(0.6, 1.4),
                           "Dividend Paid": -0.3 * max(pat, 0), "Net worth": book, "Operating Profit": pbt + interest + dep - oth}
            logpb[(c, y)] = 0.2 + 5 * roe + 3 * g - 0.3 * np.log1p(de) + INDUSTRIES[ind] + RNG.normal(0, 0.35)
            book += 0.7 * max(pat, 0)

    # market cap on the last trading day of each month: P/B path anchored on each June, times latest book
    shares = {c: RNG.uniform(50, 500) for c in codes}
    mcap = pd.DataFrame(index=months, columns=codes, dtype=float)
    for c in codes:
        lp = []
        for m in months:
            fy = m.year if m.month >= 6 else m.year - 1          # accounts to March of the formation year
            fy = min(max(fy, years[0]), years[-1])
            lp.append(logpb[(c, fy)])
        noise = np.cumsum(RNG.normal(0, 0.06, len(months))) * 0.3
        book_now = [fin[(c, min(max(m.year if m.month >= 6 else m.year - 1, years[0]), years[-1]))]["Net worth"] for m in months]
        mcap[c] = np.exp(np.array(lp) + noise) * np.array(book_now)
    adj = mcap.div(pd.Series(shares)) * 10
    nifty = 10000 * np.exp(np.cumsum(RNG.normal(0.008, 0.045, len(months))))

    def header(info, unit_list, slots):
        return ["Output source file name: SYNTHETIC", "Expr Type||" + "|".join(["CMIE Expr"] * len(slots)),
                f"Information Type||" + "|".join([info] * len(slots)), "Unit||" + "|".join(unit_list),
                "Slot Date||" + "|".join(slots)]

    def write_fin(basis, ys, fname):
        slots, heads, units = [], [], []
        for y in ys:
            for fld in FIELDS:
                slots.append(f"Mar {y}"); heads.append(fld); units.append("Rs. Crore")
        lines = header(f"Abridged Annual {basis}", units, slots)
        lines.append("Company Code|Company Name|" + "|".join(heads))
        k = 1.15 if basis == "Consolidated" else 1.0
        for c, n in zip(codes, names):
            vals = []
            for y in ys:
                d = fin[(c, y)]
                for fld in FIELDS:
                    v = d[fld]
                    vals.append(v if isinstance(v, str) else f(v * (k if fld not in ("Months",) else 1)))
            lines.append(f"{c}|{n}|" + "|".join(vals))
        (OUT / fname).write_text("\n".join(lines) + "\n", encoding="utf-8")

    write_fin("Consolidated", range(2011, 2019), "prowess_C_2010_2018.txt")
    write_fin("Consolidated", range(2019, 2027), "prowess_C_2019_2026.txt")
    write_fin("Standalone", range(2011, 2019), "prowess_S_2010_2018.txt")
    write_fin("Standalone", range(2019, 2027), "prowess_S_2019_2026.txt")

    def write_monthly(df, field, fname, nd=2):
        slots = [m.strftime("%d %b %Y") for m in months]
        lines = header("Monthly", ["Rs"] * len(slots), slots)
        lines.append("Company Code|Company Name|" + "|".join([field] * len(slots)))
        for c, n in zip(codes, names):
            lines.append(f"{c}|{n}|" + "|".join(f(v, nd) for v in df[c]))
        (OUT / fname).write_text("\n".join(lines) + "\n", encoding="utf-8")

    write_monthly(adj, "Adjusted Closing Price", "prowess_px_adjclose_monthly.txt")
    write_monthly(mcap, "Market Capitalisation", "prowess_px_mcap_monthly.txt")
    write_monthly(pd.DataFrame({c: nifty for c in codes}, index=months), "NIFTY closing", "prowess_px_nifty_monthly.txt")

    # identity
    cols = ["Company Code", "Company Name", "Industry group", "NIC name", "ISIN code", "NSE Basic Industry classification",
            "NSE symbol", "NSE Listing date of equity shares"]
    lines = ["Output source file name: SYNTHETIC", "|".join(cols)]
    for i, (c, n, ind) in enumerate(zip(codes, names, inds)):
        lines.append("|".join([c, n, ind, "", f"INE9{i:05d}X0", ind, f"SYN{i:02d}", "01-01-2005"]))
    (OUT / "prowess_identity.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # annual results as announced, with the date the board signed them (some late, some restated)
    for basis, fname, k in [("Consolidated", "prowess_interim_annual_C.txt", 1.15), ("Standalone", "prowess_interim_annual_S.txt", 1.0)]:
        ys = range(2015, 2027)
        slots, heads, units = [], [], []
        for y in ys:
            for fld, u in [("Date", "Date"), ("Months", "Mths"), ("Net sales", "Rs. Crore"),
                           ("Net Profit/(Loss) for the period from continuing operations (after tax)", "Rs. Crore"), ("Date signed", "Date")]:
                slots.append(f"Mar {y}"); heads.append(fld); units.append(u)
        lines = header(f"Annual Interim {basis}", units, slots)
        lines.append("Company Code|Company Name|" + "|".join(heads))
        for c, n in zip(codes, names):
            vals = []
            for y in ys:
                d = fin[(c, y)]
                lag = int(RNG.integers(25, 58)) + (60 if (y == 2020 and RNG.random() < 0.3) else 0)
                signed = (pd.Timestamp(f"{y}-03-31") + pd.Timedelta(days=lag)).strftime("%d-%m-%Y")
                restate = 1 + (RNG.normal(0, 0.03) if RNG.random() < 0.2 else 0)
                vals += [d["Year"], "12", f(d["Revenue From Operations"] * k), f(d["Total profit (loss) for period"] * k * restate), signed]
            lines.append(f"{c}|{n}|" + "|".join(vals))
        (OUT / fname).write_text("\n".join(lines) + "\n", encoding="utf-8")

    rows = [{"file": p.name, "sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "bytes": p.stat().st_size,
             "description": "SYNTHETIC data in the Prowess layout (invented numbers)"} for p in sorted(OUT.glob("*.txt"))]
    pd.DataFrame(rows).to_csv(OUT / "MANIFEST.csv", index=False)
    print(f"Wrote {len(rows)} files to {OUT}")

if __name__ == "__main__":
    main()
