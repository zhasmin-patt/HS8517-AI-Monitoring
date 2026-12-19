# Part 4 — final verification (19 December 2026)

## Requirement-by-requirement
| Requirement | Evidence |
|---|---|
| Connected to Parts 1–3 | Exact 3,300-row source panel (55 markets × 60 months, 28 columns), independent H3 and H6 recomputation, team LightGBM grid and recommended non-hub markets. Malaysia remains a watchlist. |
| Sequential automated pipeline | Trigger → public source refresh → validation → LightGBM and rules → local Qwen classification and action selection → HTML and email draft. GitHub Actions monthly/weekly schedule is configured, opt-in; an initial live run automatically bootstraps the monthly cache, and the historical manual run works independently. |
| Useful managerial output | Actual imports vs earlier forecast, MoM/YoY, next three months, FX, alerts, relevant dated headline links, human-review recommendations. |
| LLM model and alternatives | Qwen2.5-1.5B-Instruct Q4_K_M, two stages; alternatives 0.5B/7B and paid API considered. Category/risk gates and action whitelist reduce hallucinations. |
| Production cost | 4 runs/month; max 21 inference calls/run, estimated 10,500 input and 1,400 output tokens; $0 inference fees. Standard public-repository runner compute is free; hypothetical private-repository over-quota compute $0.18/month at 30 minutes × $0.006/min. |
| Business value | Analyst reviews exceptions before stock/launch decisions; pilot KPIs: review time, false alerts, follow-up decisions. |
| Submission | Repository code, Colab notebook, README, archived data, HTML reports and run instructions. |

## Independent numerical checks
- The source Excel matches history.csv.gz row-for-row and column-for-column. The 2021–2025 panel has no duplicate market-month keys.
- H3: rho 0.620278, Holm p 0.00000339 (54 observations). H6: rho 0.363853, Holm p 0.031599 (55 observations). The older original hypothesis CSV contains five tests; the final Part 2 report contains six. `Hypotheses_Verified.csv` uses the final six-test Holm adjustment.
- 2025 holdout WAPE as recomputed: 12.65%, naive 15.13%. WAPE weights errors by import volume.
- Original fixed December 2025 forecast vs 15 archived Jan–Mar 2026 UN Comtrade observations: 7.70% WAPE. Malaysia January gap −27.54% vs its quarterly gap −2.84%.
- Archived Q1 exchange rate values are complete for all five tracked markets (USD reference for USA; daily means from Frankfurter v2 for other currencies). Raw responses are preserved. Rolling forecast figures change after restoring FX; Germany now triggers the March growth deterioration rule (+10.56% outlook, −10.07 pp change). The fixed December forecast is unchanged.
- Live-source audit: 26 additional validated Comtrade observations after March, all new FX values present. Full source-cache replay through the final ML, Qwen and dashboard generated a connected report.

| Market | Latest available trade month | Import gap vs rolling forecast | Review |
|---|---|---:|---|
| USA | 2026-09 | -0.19% | Within rules |
| Saudi Arabia | 2026-04 | +49.20% | Forecast gap |
| Germany | 2026-09 | +10.72% | Forecast gap |
| United Kingdom | 2026-09 | +30.28% | Forecast gap |
| Malaysia | 2026-10 | -4.18% | Within rules |


## Actual news and software validation
- Fetched 50 recent RSS headlines on 19 Dec, 31 classified by Qwen and 19 removed by category gate. Final outputs: 25 relevant, 25 irrelevant; no high-risk headline after the evidence gate. These counts are not a real-world accuracy measure.
- Eleven program tests (including Qwen initialization fallback and schedule bootstrap) passed, six synthetic headline scenarios matched intended outputs, and the default self-contained notebook workflow was reproduced in an independent Python environment using the verified Qwen weights.
- Historical, weekly and connected-source reports are preserved separately. No lecture references remain in the active notebook.

## Limitations
Comtrade previews are published aggregates, subject to revisions. Latest trade months differ because the API has gaps; the monitor does not fill missing imports with zero or skip over missing months. FRED was unavailable, so new exchange rates use an alternate reference-rate methodology (Frankfurter). Publication lags and revisions are not simulated in retrospective rolling forecasts; no macro refresh, full re-ranking or causal claim is made. Real news classification still requires independent human-labelled evaluation before production. The automated live schedule remains disabled until explicitly opted in. The numerical report remains available if local Qwen cannot load; no email is sent automatically. Free Colab resources are not guaranteed. 
