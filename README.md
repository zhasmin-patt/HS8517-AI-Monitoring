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

На защите сначала покажи Малайзию в квартальной таблице, затем Q1_detail.csv. Январский провал частично компенсировался в марте. Нажми Review only. В Великобритании прогноз роста на апрель–июнь опустился до −0,84% год к году. Изменение к предыдущей оценке составило −10,33 процентного пункта. Сравниваются два сдвинутых трёхмесячных периода. Проверь местные заказы перед изменением поставок.

Для запуска на Windows с Python 3.12 распакуй архив и запусти Run_Demo.bat. Первый запуск требует интернета для установки зависимостей. В Colab открой HS8517_Market_Monitor_Qwen.ipynb и выбери «Выполнить все». Данные встроены в блокнот. Part4.ipynb оставлен как альтернативный вариант для запуска из ZIP-архива. Облачная среда временная. Для постоянной работы нужна папка с сохранённым состоянием. Никому не отправляй API-ключ.

## Reproduce the analysis
Run inside HS8517 with Python 3.12 in a fresh virtual environment. Use python -m pip install -r requirements.txt. Commands in order:

    python prepare_data.py
    python model.py
    python validate.py
    python -m unittest
    python monitor.py demo
    python monitor.py snapshot

Precomputed files are included. The first step selects the lowest 2024 validation WAPE among Antony's four LightGBM settings. It rebuilds backtest.csv (660 forecasts) and baseline.csv (165 forecasts). The selected zero-based grid index is 2, used for subsequent forecasts. Validate.py matches the 15 archived Comtrade responses to December forecasts and writes Q1_check.csv, Q1_detail.csv and snapshot.csv. Demo uses December 2025, snapshot uses March 2026. The original forecast stays fixed in the quarterly table. The rolling comparison takes the latest earlier model origin. Forecast dates simulate data availability by observation month. They do not account for publication lag or later revisions.

The training panel starts with 55 markets and 60 months. Updates cover the five target markets only. Historical macro features include prior-year internet use and urban share, associated with imports per capita in H3 and H6. They do not establish causation. The project does not refresh annual indicators or recompute the full ranking. Missing covariates remain missing for LightGBM. New FX features approximate the original calculation using historical clipping limits and a six-month standard deviation of monthly changes. Inspect missing data before business use. No new currency rates or headlines are assumed in the replay. Country_Ranking.csv is the unchanged Part 2 reference.

## Connected operation (free local Qwen)
Install the CPU inference engine first:

    python -m pip install -r requirements-qwen.txt
    python qwen_smoke.py
    python monitor.py snapshot --qwen
    python monitor.py monthly --qwen
    python monitor.py weekly --qwen

The initial Qwen GGUF download is public and checksum-verified. No inference requests go to a hosted LLM API. Data stay in the runtime. The synthetic classification smoke test is an explicitly illustrative set of six scenarios. It is not a real news dataset or an independent quality benchmark. Python computes numerical signals. Qwen classifies headlines and selects one compatible management action for each flagged market; deterministic templates preserve facts and reject unsupported action codes. If AI fails, the rule-based report remains available (omit --qwen); a failed action is not presented as successful. Human approval is required for stock decisions.

Monthly appends up to twelve contiguous months per market via Comtrade preview, requests FRED and Google News RSS, then saves rolling forecasts. Weekly reads cached data and requests news. A missing release stops updates for that country. No email is sent; Review.eml is an unsent draft. Preserve live.csv and vintages. Public sources can throttle or be unavailable, and historical replay does not account for publication delay. FRED currency access and RSS were incomplete during initial development. Do not infer that missing news means no risk. GitHub live mode is opt-in; use the private repository and stay within free Actions allowances. Colab sessions are temporary.

## Business value and costs
The head of expansion sees the markets that merit investigation before committing stock. Track review minutes, false alerts and follow-up decisions during a pilot. Annual WAPE is a heuristic threshold, not a confidence interval. A positive gap also merits review. A headline alone cannot establish the cause of a change.

The proposed free architecture uses Qwen2.5-1.5B-Instruct (Q4_K_M quantized GGUF, llama.cpp CPU) for both the classification and management-action stages. It avoids per-token API charges and loading two models. A smaller 0.5B model could be faster but may have weaker instruction following; a 7B model would increase memory and runtime. Those alternatives were considered, not benchmarked. Hosted commercial LLMs have potentially stronger quality but per-token charges.

At most five country news batches (10 headlines each) plus one management-action call per run: up to 6 inference calls, or 24 in four weekly/monthly runs, 30 in five. Plan around 1,000 input + 200 output tokens per news batch and 1,500 input + 200 output tokens for the action call (6,500 input and 1,200 output tokens per run). Actual usage is recorded in usage.jsonl when Qwen runs. The local model licence and local inference cost $0 in API fees; Colab Free is quota-limited and has no guarantee of availability, and GitHub Actions is subject to account limits. The download is about 1.12 GB. This estimate excludes electricity, internet, analyst time and paid subscriptions. For commercial deployment, budget for compute and validate the LLM with real labelled headlines.

## Sources
- Team, Final Dataset HS8517.xlsx, Part 2 report, Antony's hs8517_forecast_model_colab.ipynb (feature code and grid adapted in model.py), part4_handover.pdf.
- https://comtradeapi.un.org/public/v1/preview/C/M/HS (19 December 2026). Period YYYYMM, reporter 842/682/276/826/458, flow M, cmdCode 8517, partner 0, partner2 0, customs C00, transport 0. primaryValue in USD. See raw/*.json.
- https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF ; https://llama-cpp-python.readthedocs.io/en/latest/ ; https://research.google.com/colaboratory/faq.html (19 December 2026).
