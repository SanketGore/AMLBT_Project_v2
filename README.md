# What does the market pay for? Market-implied P/B for Indian large caps (version 2)

Advanced Machine Learning (AMLBT) term project, Goa Institute of Management, Big Data Analytics.
Sanket Gore, Milind Gauns and Shakthi Keshavan.

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/SanketGore/AMLBT_Project_v2/blob/main/Fair_Value_NN_Prowess_v2.ipynb)
&nbsp; Paper: [`paper/58C-Final.pdf`](paper/58C-Final.pdf) &nbsp;|&nbsp; Notebook with all outputs: [`Fair_Value_NN_Prowess_v2.ipynb`](Fair_Value_NN_Prowess_v2.ipynb)

We predict each company's price-to-book ratio (P/B) on 30 June from the accounts it had **published by that date** and from recent price behaviour. The study compares a tuned neural network (MLP) with Ridge regression, Random Forest, XGBoost and a naive benchmark (last year's own P/B). It then asks whether the gap between actual and implied P/B predicts the next year's return. The sample is 1,100 company-years from 141 non-financial NIFTY 200 companies, with formation dates every 30 June from 2017 to 2025, all from CMIE Prowess. The predictions are *market-implied* multiples: what the market paid on average for a given set of fundamentals, not estimates of intrinsic value.

Version 1 of the project is at [SanketGore/AMLBT_Project](https://github.com/SanketGore/AMLBT_Project). Version 2 responds to two rounds of review; the changes are listed [below](#what-changed-from-version-1).

## Key findings

All models and the benchmark are scored on the **same 858 company-years** (walk-forward, 2019–2025). Every model had the **same tuning budget** (30 random settings per step).

| Model | Out-of-sample R² | Typical error in P/B | Rank correlation |
|---|---:|---:|---:|
| Ridge regression | 0.589 | × 1.96 | 0.806 |
| Random Forest | 0.660 | × 1.85 | 0.839 |
| XGBoost | 0.693 | × 1.79 | 0.844 |
| MLP (seed 42) | 0.720 | × 1.74 | 0.858 |
| MLP, mean of 10 seeds / 10-seed ensemble | 0.706 / 0.723 | | |
| **Last year's own P/B** | **0.813** | **× 1.58** | **0.933** |

1. **Persistence wins on its own, but fundamentals add to it.** No model beats last year's P/B. Yet when a model's prediction is combined with last year's P/B, out-of-sample R² for 2020–2025 rises from 0.800 to between 0.822 and 0.852, and every model's coefficient has a t-statistic above 8. The accounts carry information that last year's price does not.
2. **The network and XGBoost are level; both beat Ridge.** A bootstrap that resamples companies and years together gives MLP minus XGBoost = +0.027 (95% interval −0.039 to +0.092) and MLP minus Ridge = +0.132 (0.028 to 0.283).
3. **Regularisation matters most in the network.** Of 60 MLP settings, 46 beat the best Ridge model. The L2 penalty moved validation error the most (median 0.773 with almost none, 0.665 between 1 and 10), followed by architecture and activation; the optimiser mattered least.

   ![Tuning study](outputs/figures/fig4_tuning_study.png)

4. **Seeds move R² by about three points.** With fixed hyperparameters the MLP ranged from 0.695 to 0.722 over ten seeds; averaging the ten networks gives 0.723.

   ![Seed sensitivity](outputs/figures/fig5_seed_sensitivity.png)

5. **Accounts drive the predictions.** Fundamentals alone give R² of 0.656 (MLP) and 0.651 (XGBoost); market inputs alone at most 0.096. Measured on held-out years, the most important inputs are asset turnover, size, ROE and debt-to-equity.

   ![Partial dependence](outputs/figures/fig7_partial_dependence.png)

6. **Unseen companies are much harder.** With tuning nested inside company folds and no company's own history used, R² falls to 0.419 (MLP) to 0.512 (XGBoost), a typical error of about a factor of two. These figures, not the walk-forward ones, are the relevant ones for a company outside the sample.
7. **Mispricing does not predict returns.** The MLP's mean rank correlation between cheapness and the next 12-month return was −0.035 (t = −0.48), and sector-neutral measures agree. Seven yearly observations rule out a strong effect but not a small one.

   ![Backtest](outputs/figures/fig8_backtest.png)

## What changed from version 1

| Review point | Version 2 |
|---|---|
| A 60-day rule applied to November-2026 extracts does not prove the accounts were public | Each company's actual results date (board-signed date from Prowess Interim Financials) decides which accounts a formation date may use; SEBI's deadlines, including the COVID extensions to 31 Jul 2020 and 30 Jun 2021, are the fallback. 1,099 of 1,100 observations use an actual date. The 60-day rule had used 23 FY2020 accounts published after 30 June 2020. |
| Accounts may include later revisions | The notebook compares today's profit with profit as first announced: 80.3% of 2,581 company-years agree within 1%, 87.7% within 5% (`table0b_vintage_check.csv`). |
| Naive benchmark on 860 rows, models on 879 | All models and the benchmark on the same 858 rows; all-row scores kept for reference |
| Unequal tuning budgets | 30 random settings per step for every model, and for every ablation row |
| Unseen-company test tuned on the full sample | Tuning nested inside each company fold, using only earlier years |
| No uncertainty on model comparisons | Two-way (company × year) bootstrap intervals; encompassing test against last year's P/B |
| In-sample permutation importance | Importance measured on held-out test years |
| "Average market cap" | The Prowess series is the last-trading-day value (the notebook checks this); version 1 mislabelled it |
| Fair value, best model, private-firm use | "Market-implied" wording; no general best model; the unlisted-company use is presented as exploratory |
| Seven pages | Five pages |
| Reproduction without a licence; complete fingerprint | Public synthetic sample in the exact Prowess layout; full SHA-256 fingerprint and per-table hashes; exact ProwessIQ commands for licensed users |

## Repository layout

```
AMLBT_Project_v2/
├── Fair_Value_NN_Prowess_v2.ipynb   the study, saved with the output cells of the reported run
├── requirements.txt                 exact library versions of the reported run
├── data/
│   ├── README.md                    data description, ProwessIQ recipe, file layout, public rebuild
│   ├── universe.csv                 the 147 companies: NSE symbol, ISIN, industry, sector
│   ├── prowess_raw/MANIFEST.csv     SHA-256 of the ten licensed Prowess files (files not included)
│   └── synthetic_sample/            ten public synthetic files in the same layout + MANIFEST
├── tools/make_synthetic_sample.py   regenerates the synthetic sample (fixed seed)
├── outputs/                         tables (CSV), figures (PNG), summary.json, fingerprint, environment
├── outputs_synthetic/               the same for the synthetic run
└── paper/                           IEEE paper: 58C-Final.tex, 58C-Final.pdf, figures, IEEEtran.cls
```

## Running the notebook

**Without a Prowess licence (anyone).** Click *Open in Colab* above, change the first code cell to `DATA_SOURCE = "synthetic"` (or set the environment variable `AMLBT_DATA=synthetic`), and choose *Run all*. The notebook clones this repository, runs the whole pipeline on the synthetic sample in about five minutes and writes to `outputs_synthetic/`. On the versions in `requirements.txt` the fingerprint is `1b6aa22374c7c28be6064b560bbe6fefc81d18b8d367d738ea803e3f432f559b`.

**With the Prowess files (GIM users).** Download the ten files with the recipe in [`data/README.md`](data/README.md), put them in `data/prowess_raw/`, keep `DATA_SOURCE = "prowess"` and run all cells (locally from the repository root, or on Colab from a Google Drive copy of the folder). The notebook verifies the files against `MANIFEST.csv` first. A full run takes about 35 minutes on one CPU thread.

**Exact reproduction.** Install the pinned versions first (`pip install -r requirements.txt`; on Colab, restart the runtime afterwards). Run the notebook twice: the last cell prints `IDENTICAL to previous run`. With other library versions the last decimals, and so the fingerprint, can differ; the notebook says which versions differ, and `outputs/fingerprint_tables.json` shows which table changed.

## For reviewers and AI agents

The notebook was executed top to bottom for the reported run and saved with its outputs, so the output cells are the primary record. The headline numbers are also in [`outputs/summary.json`](outputs/summary.json).

| Paper | Notebook section | File in `outputs/tables/` |
|---|---|---|
| Data: release dates, vintage check | 3 | `table0_point_in_time.csv`, `table0b_vintage_check.csv` |
| Table II, walk-forward results | 7 | `table1_walkforward_same_rows.csv` (all rows: `table1b_…`), `table2_rmse_by_year.csv` |
| Table III(a), bootstrap differences | 7, 8b | `table11_bootstrap_differences.csv` |
| Table III(b), value beyond persistence | 7 | `table12_encompassing.csv` |
| Fig. 1, tuning study | 8a | `table3_mlp_search_log.csv`, `table4_hyperparameter_effects.csv`, `figures/fig4_tuning_study.png` |
| Table IV(a), seeds | 8b | `table5_seed_sensitivity.csv`, `seed_scores_all.csv`, `figures/fig5_seed_sensitivity.png` |
| Table IV(b), inputs | 8c | `table6_ablation_oos_r2.csv` |
| Held-out importance; Fig. 2 | 8d | `table7_heldout_importance.csv`, `figures/fig6_importance.png`, `figures/fig7_partial_dependence.png` |
| Table IV(c), unseen companies | 8e | `table10_unseen_companies_nested.csv`, `table13_unseen_bootstrap.csv` |
| Table V, investment test | 9 | `table8_backtest_by_year.csv`, `table9_backtest_summary.csv`, `figures/fig8_backtest.png` |
| Reproducibility | 11 | `fingerprint.txt`, `fingerprint_tables.json`, `environment.json` |

To check the code without the licensed data, run the synthetic route above and compare its fingerprint. To check the empirical results without a Prowess licence, rebuild the inputs from public sources as described in Section 8 of `data/README.md`; expect similar orderings and conclusions, not identical numbers.

## Data licence

CMIE Prowess data are licensed to GIM and are not redistributed here: neither the raw files nor company-level tables built from them (`modelling_table.csv`, `walkforward_predictions.csv`) are in the repository. Everything else the notebook writes is.

## AI use

Claude (Anthropic) helped design the study, extract the data, write the notebook code, interpret the results and draft the paper. We chose the problem, ran the pipeline and checked every table and figure against the notebook output.
