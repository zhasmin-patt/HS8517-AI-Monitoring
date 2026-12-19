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

Open [HS8517_Market_Monitor.ipynb](HS8517_Market_Monitor.ipynb) in Google Colab. Since this repository is private, either authorize Colab to access it or download the notebook from GitHub and upload it via Colab → File → Upload notebook. Run Runtime → Run all. Data and code are embedded in this single notebook, with full training, validation, dashboard creation and an optional live test. No API key is needed for the default replay.

**Live mode is disabled by default.** The Monday schedule is inactive until you explicitly set the repository Actions variable `LIVE_MONITORING_ENABLED` to `true` in Settings → Secrets and variables → Actions → Variables. To enable AI, additionally create the Actions secret `OPENAI_API_KEY` yourself. Never paste a key into a commit or a chat. Without a key, live mode uses public endpoints and deterministic rules. Optional Actions variables `LABEL_MODEL` and `SUMMARY_MODEL` override model names; verify model availability and pricing before enabling. Live runs save only market observations and forecast vintages to this private repository and reports as short-lived Actions artifacts. No emails are sent. GitHub Actions usage is subject to your account's quota/billing, even without an AI key. Disable scheduled runs if not needed.

## Как показать работу
Открой out/snapshot/Market_Monitor.html в браузере. Интернет и Python для просмотра не нужны. Сверху показано, насколько декабрьский прогноз совпал с импортом за I квартал 2026 года. Внизу март сравнивается с более свежим прогнозом февраля. Review only оставляет страны, где сработало правило. Раскрой Forecast details and news для просмотра даты прогноза и отдельных месяцев.

На защите сначала покажи Малайзию в квартальной таблице, затем Q1_detail.csv. Январский провал частично компенсировался в марте. Нажми Review only. В Великобритании прогноз роста на апрель–июнь опустился до −0,84% год к году. Изменение к предыдущей оценке составило −10,33 процентного пункта. Сравниваются два сдвинутых трёхмесячных периода. Проверь местные заказы перед изменением поставок.

Для запуска на Windows с Python 3.12 распакуй архив и запусти Run_Demo.bat. Первый запуск требует интернета для установки зависимостей. В Colab открой HS8517_Market_Monitor.ipynb и выбери «Выполнить все». Данные встроены в блокнот. Part4.ipynb оставлен как альтернативный вариант для запуска из ZIP-архива. Облачная среда временная. Для постоянной работы нужна папка с сохранённым состоянием. Никому не отправляй API-ключ.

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

## Connected operation
Set OPENAI_API_KEY in the environment on your own computer. Without --ai the report uses deterministic rules. Each AI run sends selected metrics and public headlines to OpenAI. No key is bundled. Test with:

    python monitor.py monthly --ai
    python monitor.py weekly --ai

Monthly appends up to twelve contiguous months per market via Comtrade preview, requests FRED series and Google News RSS, then saves rolling forecasts in vintages. A missing release stops that country's update. Retry after rate limits. Timestamps in the dashboard show the available month. Weekly reads cached data and fetches only news. The first weekly run uses the bundled March snapshot if live.csv is absent. Output goes to out/<mode>. Review.eml is a local email draft without a recipient. No messages are sent. Preserve live.csv, vintages and usage.jsonl. Archive output folders before reruns if needed.

To schedule, set the working directory to the extracted HS8517 folder in Windows Task Scheduler. Run the virtual environment's python.exe with scheduled.py every Monday. First Monday includes trade and FX. Other Mondays check news. The local Windows schedule has not been activated. GitHub Actions runs the historical replay on pushes and manual dispatch; recurring live mode is opt-in. External APIs may throttle or change. FRED currency access and Google RSS failed in the build environment. Verify series and dates before relying on live mode. AI requests were tested with simulated responses only. Validate headline labels and summaries against primary sources. The assistant cannot approve purchases.

## Business value and costs
The head of expansion sees the markets that merit investigation before committing stock. Track review minutes, false alerts and follow-up decisions during a pilot. Annual WAPE is a heuristic threshold, not a confidence interval. A positive gap also merits review. A headline alone cannot establish the cause of a change.

Budget for 10 headlines per country, 5 batches at 1,000 input and 200 output tokens per batch, plus one summary at 5,000 input and 1,000 output tokens. Each full or weekly run assumes 6 requests, 10,000 input and 2,000 output tokens. GPT-6 Luna labels at $0.10/$0.50 per million input/output tokens. GPT-6.1 Terra synthesizes at $1/$5. That gives $0.001 + $0.010 = $0.011 per run, $0.044 for four runs, $0.055 for five. Luna alone would cost $0.008 per four runs, Terra alone $0.080. Compare quality before deployment. These are budget assumptions. usage.jsonl records actual usage on successful calls. Existing computer and public endpoints assumed, excluding paid data subscriptions, maintenance, electricity and hosting.

## Sources
- Team, Final Dataset HS8517.xlsx, Part 2 report, Antony's hs8517_forecast_model_colab.ipynb (feature code and grid adapted in model.py), part4_handover.pdf.
- https://comtradeapi.un.org/public/v1/preview/C/M/HS (19 December 2026). Period YYYYMM, reporter 842/682/276/826/458, flow M, cmdCode 8517, partner 0, partner2 0, customs C00, transport 0. primaryValue in USD. See raw/*.json.
- https://developers.openai.com/api/docs/pricing (standard short requests, 19 December 2026). Check prices and model access before using.

