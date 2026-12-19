# HS 8517 · Part 4 | Darya Zaytseva
## GitHub quick start

The repository is private. The historical replay is reproducible without an API key.
The original two large CSV files are stored losslessly as gzip files; run
`python prepare_data.py` before reproducing the analysis.

1. Download the repository (Code → Download ZIP), extract it and open a terminal in the extracted folder.
2. Run `python prepare_data.py`, then `python -m pip install -r requirements.txt` and `python -m unittest -v`.
3. Run `python monitor.py snapshot`. Open `out/snapshot/Market_Monitor.html`.
4. On GitHub, open Actions → Market monitoring → Run workflow. Download the historical replay artifact from the completed run.

## Google Colab (one notebook)

Open [HS8517_Market_Monitor_Qwen.ipynb](HS8517_Market_Monitor_Qwen.ipynb) in Google Colab. Since this repository is private, either authorize Colab to access it or download the notebook from GitHub and upload it via Colab → File → Upload notebook. Run Runtime → Run all. Data and code are embedded in this single notebook, with full training, validation, dashboard creation and an optional live test. No API key is needed. The notebook installs a CPU-compatible engine and downloads the public quantized Qwen model (~1.12 GB), verifies the checksum, runs a synthetic headline test and produces a Qwen-assisted dashboard. The initial download requires internet. A free Colab runtime may be limited or interrupted.

**Live mode is disabled by default.** For a one-off local AI demonstration, run `python -m pip install -r requirements-qwen.txt`, `python qwen_smoke.py` and `python monitor.py snapshot --qwen`. The Qwen weights execute locally inside Python, without an API key or paid API call. On GitHub Actions, choose the manual workflow input `qwen_replay` to test that path. The Monday live schedule remains inactive until the repository variable `LIVE_MONITORING_ENABLED` is set to `true`. Recurring workflows use GitHub Actions minutes and may exceed plan allowances; keep them off for a zero-spend course demo. No emails are sent.

## Как показать работу
Открой out/snapshot/Market_Monitor.html в браузере. Интернет и Python для просмотра не нужны. Сверху показано, насколько декабрьский прогноз совпал с импортом за I квартал 2026 года. Внизу март сравнивается с более свежим прогнозом февраля. Review only оставляет страны, где сработало правило. Раскрой Forecast details and news для просмотра даты прогноза и отдельных месяцев.

На защите сначала покажи Малайзию в квартальной таблице, затем Q1_detail.csv. Январский провал частично компенсировался в марте. Нажми Review only. После добавления архивных валютных курсов предупреждение возникает в Германии: прогноз роста на апрель–июнь сохранился положительным (+10,56% год к году), но снизился на 10,07 процентного пункта к предыдущему трёхмесячному прогнозу. Сравниваются два сдвинутых трёхмесячных периода. Проверь местные заказы перед изменением поставок.

Для запуска на Windows с Python 3.12 распакуй архив и запусти Run_Demo.bat. Первый запуск требует интернета для установки зависимостей. В Colab открой HS8517_Market_Monitor_Qwen.ipynb и выбери «Выполнить все». Данные встроены в блокнот. Part4.ipynb в GitHub содержит тот же проверенный блокнот. Облачная среда временная. Для постоянной работы нужна папка с сохранённым состоянием. Никому не отправляй API-ключ.

## Reproduce the analysis
Run inside HS8517 with Python 3.12 in a fresh virtual environment. Use python -m pip install -r requirements.txt. Commands in order:

    python prepare_data.py
    python model.py
    python audit_hypotheses.py
    python validate.py
    python -m unittest
    python monitor.py demo
    python monitor.py snapshot

Precomputed files are included. The first step selects the lowest 2024 validation WAPE among Antony's four LightGBM settings. It rebuilds backtest.csv (660 forecasts) and baseline.csv (165 forecasts). The selected zero-based grid index is 2, used for subsequent forecasts. Validate.py matches the 15 archived Comtrade responses to December forecasts and writes Q1_check.csv, Q1_detail.csv and snapshot.csv. Demo uses December 2025, snapshot uses March 2026. The original forecast stays fixed in the quarterly table. The rolling comparison takes the latest earlier model origin. Forecast dates simulate data availability by observation month. They do not account for publication lag or later revisions.

The training panel starts with 55 markets and 60 months. Updates cover the five target markets only. Historical macro features include prior-year internet use and urban share, associated with imports per capita in H3 and H6. They do not establish causation. The project does not refresh annual indicators or recompute the full ranking. Missing covariates remain missing for LightGBM. New FX features approximate the original calculation using historical clipping limits and a six-month standard deviation of monthly changes. Inspect missing data before business use. The replay includes archive-backed January–March 2026 FX rates from Frankfurter v2 (daily means, local currency per USD), including SAR, MYR, GBP and EUR. This replaces the previous trade-only replay and changes rolling forecast vintages. The fixed December forecast and Q1 WAPE are unchanged. Live news is not inserted into the March replay. Country_Ranking.csv is the unchanged Part 2 reference. Hypotheses_Verified.csv recomputes H3 and H6 and the six-test Holm adjustment; the original five-row hypothesis CSV predates H6.

## Connected operation (free local Qwen)
Install the CPU inference engine first:

    python -m pip install -r requirements-qwen.txt
    python qwen_smoke.py
    python monitor.py snapshot --qwen
    python monitor.py monthly --qwen
    python monitor.py weekly --qwen

The initial Qwen GGUF download is public and checksum-verified. No inference requests go to a hosted LLM API. Data stay in the runtime. The synthetic classification smoke test is an explicitly illustrative set of six scenarios. It is not a real news dataset or an independent quality benchmark. Python computes numerical signals. A deterministic product-category gate removes unrelated headlines; Qwen classifies batches of up to three candidates, and a separate risk gate rejects a high-risk label without explicit trade/supply evidence. Qwen selects one compatible management action for each flagged market; deterministic templates preserve facts and reject unsupported action codes. If AI fails, the rule-based report remains available (omit --qwen); a failed action is not presented as successful. Human approval is required for stock decisions.

Monthly appends up to twelve contiguous months per market via Comtrade preview, requests FRED with Frankfurter v2 as a free fallback, and Google News RSS, then saves rolling forecasts. Weekly reads cached data and requests news. A missing release stops updates for that country. No email is sent; Review.eml is an unsent draft. Preserve live.csv and vintages. Public sources can throttle or be unavailable, and historical replay does not account for publication delay. FRED was unavailable in the audit; Frankfurter v2 supplied usable rates. The latest available month may differ by market; no missing month is treated as zero. Comtrade responses are published aggregates subject to revision (not retail sales). News timestamps are independent of trade reporting dates. Do not infer that missing news means no risk. GitHub live mode is opt-in; use the private repository and stay within free Actions allowances. Colab sessions are temporary.

## Business value and costs
The head of expansion sees the markets that merit investigation before committing stock. Track review minutes, false alerts and follow-up decisions during a pilot. Annual WAPE is a heuristic threshold, not a confidence interval. A positive gap also merits review. A headline alone cannot establish the cause of a change.

The proposed free architecture uses Qwen2.5-1.5B-Instruct (Q4_K_M quantized GGUF, llama.cpp CPU) for both the classification and management-action stages. It avoids per-token API charges and loading two models. A smaller 0.5B model could be faster but may have weaker instruction following; a 7B model would increase memory and runtime. Those alternatives were considered, not benchmarked. Hosted commercial LLMs have potentially stronger quality but per-token charges.

At most 50 retrieved headlines (10 per country), with category filtering before inference. Qwen receives at most 4 batches of 3 or fewer headlines per country, plus one action selection: a maximum of 21 inference calls/run or 84 in four runs (usually fewer). Budget approximately 450 input + 60 output tokens per batch and 1,500 input + 200 output tokens for the action call (up to 10,500 input and 1,400 output tokens per run). Registration and local token inference fees are $0. Actual usage.jsonl records successful inference token counts.

**Production cost scenario (estimate only, do not activate paid services):** a 15-minute monthly run and three 5-minute weekly runs consume about 30 hosted Linux minutes per month. At the published GitHub Actions 2-core Linux marginal price of $0.006/min (19 Dec 2026), this equals $0.09 per monthly refresh, $0.03 per weekly refresh and $0.18 per four-run month if included minutes are exhausted ($0.21 for five runs). Within free allowances, charges are $0. Compute time estimates include setup and data fetching, not measured service-level guarantees. Internet, analyst review, storage or paid data and hosting outside GitHub are excluded. Scheduled runs stay disabled unless the owner explicitly enables them.
 
## Sources
- Team, Final Dataset HS8517.xlsx, Part 2 report, Antony's hs8517_forecast_model_colab.ipynb (feature code and grid adapted in model.py), part4_handover.pdf.
- https://comtradeapi.un.org/public/v1/preview/C/M/HS (19 December 2026). Period YYYYMM, reporter 842/682/276/826/458, flow M, cmdCode 8517, partner 0, partner2 0, customs C00, transport 0. primaryValue in USD. See raw/*.json.
- https://frankfurter.dev/ and https://api.frankfurter.dev/v2/rates (Frankfurter daily rates, archived January–March 2026; dates and USD base checked).
- https://docs.github.com/en/billing/reference/actions-runner-pricing (hypothetical over-quota compute estimate).
- https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF ; https://llama-cpp-python.readthedocs.io/en/latest/ ; https://research.google.com/colaboratory/faq.html (19 December 2026).

## Final audit and presentation
- [Audit_Report.md](Audit_Report.md) — requirement checklist, independent checks, tested live-source results and limitations.
- [Slide_Content_EN.md](Slide_Content_EN.md) and [Speech_EN.txt](Speech_EN.txt) — updated English presentation content.
- [out/connected_audit/](out/connected_audit/) — December 19 source-cache audit, raw inputs and report; the historical Q1 example is kept separate.
- For a repeatable connected-source check, install both requirements files and run `python replay_connected_audit.py`. It rebuilds forecasts and runs Qwen on the archived actual source records without making live data requests; writes only to out/connected_replay.
