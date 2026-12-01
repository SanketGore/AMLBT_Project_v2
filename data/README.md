# Data: what we used, how to get it, and how to run without it

All model inputs come from **CMIE ProwessIQ**, downloaded on the GIM campus under the institute's licence: the accounts and prices on 18 November 2026 and the results-announcement files on 1 December 2026. The licence does not permit redistribution, so the ten files are not in this repository. This page gives three routes:

1. **Licensed users** download identical files with the recipe in Section 5 and check them against [`prowess_raw/MANIFEST.csv`](prowess_raw/MANIFEST.csv) (SHA-256).
2. **Anyone** can run the notebook on the public synthetic sample in [`synthetic_sample/`](synthetic_sample/), which has exactly the same file layout (Section 7).
3. **Anyone** can rebuild comparable inputs from public filings and exchange prices (Section 8).

## 1. Universe

- **Companies:** NIFTY 200 constituents as listed in November 2026, excluding banks, NBFCs, insurers, asset managers, exchanges and other financial companies. That gives 147 companies; [`universe.csv`](universe.csv) lists each with its NSE symbol, ISIN, NSE basic industry, listing date and assigned sector.
- **Further exclusions in the notebook:** a stock broker and a payments company that Prowess files as non-financial.
- **Study sample:** about 1,100 company-years from 141 companies, formation dates every 30 June from 2017 to 2025, after the filters in Section 4.
- **Survivorship:** because the list is today's index, companies that left the NIFTY 200 before 2026 are missing. The ₹5,000 crore size rule reduces but does not remove this bias.

## 2. The ten files

| File | Content | Period |
|---|---|---|
| `prowess_C_2010_2018.txt`, `prowess_C_2019_2026.txt` | Abridged annual financials, consolidated, 19 fields | FY2012–FY2026 |
| `prowess_S_2010_2018.txt`, `prowess_S_2019_2026.txt` | Abridged annual financials, standalone, 19 fields | FY2011–FY2026 |
| `prowess_interim_annual_C.txt`, `prowess_interim_annual_S.txt` | Annual results **as first announced**: period end, months, net sales, profit from continuing operations, and the **date the board signed the results** | FY2015–FY2026 |
| `prowess_px_adjclose_monthly.txt` | NSE adjusted closing price, last trading day of each month | Jan 2010–Oct 2026 |
| `prowess_px_mcap_monthly.txt` | NSE market capitalisation, last trading day of each month (₹ crore) | Jan 2010–Oct 2026 |
| `prowess_px_nifty_monthly.txt` | NIFTY 50 close, last trading day of each month | Jan 2010–Oct 2026 |
| `prowess_identity.txt` | Name, ISIN, NSE symbol, NSE basic industry, Prowess industry group, NIC name, listing date | current |

The market-cap file holds month-end values, not monthly averages as version 1 of the project stated: market cap divided by adjusted price is constant within every month (the notebook prints this check).

## 3. Annual financial fields

All amounts are in ₹ crore for the financial year ending on the date in `Year` (mostly 31 March).

| Prowess field | Meaning |
|---|---|
| Year, Months | Balance-sheet date (`dd-mm-yyyy`) and length of the accounting period |
| Revenue From Operations, Other Income | Net revenue from operations; non-operating income |
| Finance Cost, Depreciation & Amortisation | Interest; depreciation, amortisation and impairment |
| Total profit before tax, Total profit (loss) for period | Profit before and after tax (consolidated: before minority share) |
| Share Capital, Reserves & Surplus, Net worth, Minority interest | Equity capital, other equity, shareholders' equity, non-controlling interest |
| Long term Borrowings, Short Term Borrowings | Non-current and current borrowings |
| Assets, Cash & Bank Balances | Total assets; cash, equivalents and bank balances |
| Net cash flow from operating activities, Dividend Paid | Cash from operations; equity dividends paid |
| Operating Profit | Read but not used |

## 4. From files to modelling table

1. **Point-in-time availability.** An account is used for a 30 June formation date only if it was public by then: the board-signed date from the interim files plus one day, or, where that date is missing, SEBI's Regulation 33 deadline (60 days after year end; 31 July 2020 for years ending 31 March 2020; 30 June 2021 for years ending 31 March 2021). Each formation date takes the latest account already public; accounts more than two years old are not used.
2. **Basis.** Ratios that need history (ROE on average equity, 3-year sales growth, ROE volatility) are computed along each company's sequence of accounts within one basis. Each company-year uses consolidated figures unless the standalone account is more recent.
3. **Target.** log(P/B) on 30 June = market cap on the last trading day of June ÷ latest public net worth.
4. **Inputs.** ROE, operating margin, 3-year sales CAGR, debt/equity, log(1 + interest cover), asset turnover, payout, cash conversion, ROE volatility, log sales, 12 sector dummies, 12-month momentum, 24-month volatility and 36-month beta to the NIFTY 50. Fixed caps are listed in notebook Section 5.
5. **Filters.** Formation years 2017–2025; market cap ≥ ₹5,000 crore; 0.05 ≤ P/B ≤ 200; ROE available.
6. **Vintage check.** For every account with an announced figure, the notebook compares today's profit with the profit first announced (`outputs/tables/table0b_vintage_check.csv`). About 80% agree within 1% and 88% within 5%; the rest reflect restatements or the difference between total and continuing-operations profit.

## 5. Recipe for licensed users (ProwessIQ)

These are the commands as recorded in ProwessIQ's *Commands History* when the files were built. They can be pasted into the Planner, or the same choices can be made in the Query Builder.

1. **Company set.** *Companies and Sets → Select Companies in Pre-defined sets*: tick *NSE Base indices → NSE indices by Broad Market → Nifty 200 index* and *Send to new OSC*. Then, with *Companies in current OSC*, select *All industries → Non-financial* to keep the 147 non-financial companies.
   `SelectCompaniesByClassification -cmiesets{03010115} -l{o} -ol{x}` then `-cmiesets{0101} -l{a} -ol{a}`
2. **Abridged annual financials** (*Financial Statements → Abridged Annual Financials*), basis C and S separately, years 201003–201803 and 201903–202603 separately (one query hits the column limit), the 19 fields of Section 3, unit ₹ crore, output TXT:
   `QueryOnFSFinanceStatements -qt{fc} -ficexprlist{Year|C|||Date@Months|C|||Mths@Revenue From Operations|C|||C@...@Operating Profit|C|||C} -annualise{0} -exchange{NSE} -currency{RSCRORE} -refyear{201003-202603} -outyear{201003-201803} -ot{TXTDUMP} -dumpfile{prowess_C_2010_2018.txt}`
3. **Interim annual results** (*Financial Statements → Interim Financials*), Standalone and Consolidated separately, *Annual* column ticked for Date, Months, Net sales, Net Profit/(Loss) for the period from continuing operations (after tax), and Date signed (under Miscellaneous indicators); Query on and Output dates `201503-202603`:
   `QueryOnInterimStatements -type{SA} -ficexprlist{Date|SA|||Date@Months|SA|||Mths@Net sales|SA|||C.A@Net Profit/(Loss) for the period from continuing operations (after tax)|SA|||C.A@Date signed|SA|||Date} -qt{ic} -refyear{201503-202603} -outyear{201503-202603} -ot{TXTDUMP} -dumpfile{prowess_interim_annual_S.txt}` (and `-type{CO}`, `|CA|`, `_C.txt`)
4. **Monthly prices** (*Stock Prices and Capital Changes → Stock Prices and Ratios*), NSE, interval Monthly, proximity Latest, 20100101–20261031: Adjusted Closing Price, Market Capitalisation, and NIFTY closing.
5. **Identity** (*Company Address and Identity Indicators*): Industry group, NIC name, ISIN code, NSE Basic Industry classification, NSE symbol, NSE Listing date.
6. Download each TXT from *Commands History → WS/TXT Download*, put the ten files in `data/prowess_raw/`, and run the notebook. The integrity check in Section 2 of the notebook confirms whether they match ours byte for byte. Files downloaded on a later date will usually differ slightly (new restatements, a changed index); the notebook then stops at the checksum step, and the manifest can be regenerated to run on the newer vintage.

## 6. Exact text layout the notebook reads

Pipe-separated UTF-8 text, one company per row. The reader ignores everything above two marker rows:

```
<any title lines>
Slot Date||Mar 2019|Mar 2019|...|Mar 2020|...            <- period label for each column
Company Code|Company Name|Year|Months|Revenue From Operations|...   <- field name for each column
35548|A P L Apollo Tubes Ltd.|31-03-2019|12|7152.32|...
```

- Annual files repeat the field names once per year; unknown names are ignored and empty cells are missing values. `Year` and the interim `Date` / `Date signed` fields are `dd-mm-yyyy`.
- Monthly files use calendar month-end labels (`31 Jan 2010`); the notebook looks up `30 Jun yyyy` exactly. In the NIFTY file every row carries the same index values.
- `prowess_identity.txt`: line 1 is a title, line 2 the header, data from line 3.
- `Company Code` is only a join key and must match across files.
- `MANIFEST.csv` needs at least the columns `file,sha256,description`; every file listed must exist and match.

## 7. Public synthetic sample

[`synthetic_sample/`](synthetic_sample/) holds ten files in exactly the layout above for 60 invented companies, generated by [`../tools/make_synthetic_sample.py`](../tools/make_synthetic_sample.py) with a fixed seed. Their P/B depends on ROE, growth, leverage and sector plus noise, and some results are announced late or restated, so every branch of the code is exercised. Set `DATA_SOURCE = "synthetic"` in the notebook's first code cell; the run takes a few minutes and writes to `outputs_synthetic/`. The numbers have no economic meaning.

## 8. Rebuilding from public sources

| Input | Public source | Notes |
|---|---|---|
| Company list | `universe.csv` | Same 147 companies |
| Annual financials | Annual reports and XBRL results filed with NSE/BSE; MCA AOC-4 filings | Indian GAAP to FY2016, Ind AS from FY2017 |
| Results dates | NSE/BSE corporate announcements ("Outcome of Board Meeting" for audited annual results) | Use the date of the board meeting that approved the results |
| Monthly price | Yahoo Finance via `yfinance`, `<SYMBOL>.NS`, monthly, `Close` with `auto_adjust=False` | Split- and bonus-adjusted like Prowess; do not use `Adj Close`, which also adjusts for dividends |
| Month-end market cap | Last close of the month × shares outstanding (NSE shareholding-pattern filings) | |
| NIFTY 50 | `^NSEI` on Yahoo Finance or niftyindices.com | |

Write the files in the layout of Section 6, regenerate `MANIFEST.csv`, and run the notebook unchanged. Results will differ because Prowess standardises line items across companies and years, adjusts prices for rights issues, and keeps figures that public sources may have restated; small differences near the size and P/B filters also change the sample. The ordering of models and the main conclusions should not change.
