# Part 4 — recommended slides for the team presentation

## Slide 1 — Monitoring after market selection
**Business decision:** keep, accelerate or pause market entry after new signals.
Pipeline: Monthly/weekly trigger → UN Comtrade, FX and RSS → data-quality checks → rolling LightGBM + rules → local Qwen → dashboard and review draft.
Five markets: USA, Saudi Arabia, Germany, UK and Malaysia (watchlist). Human makes the final decision.

## Slide 2 — The monitor surfaces risks early
**Historical test:** 2025 model WAPE 12.65% vs naive 15.13%; Q1 2026 fixed forecast WAPE 7.70% over five markets and 15 observations. Different evaluation scopes.
Malaysia January −27.54% vs December forecast, full-quarter −2.84%. Check shipment timing.
After adding verified FX, Germany March rolling forecast: +10.56% growth, down 10.07 pp; review triggers despite positive growth.
**Connected audit:** 26 additional import observations; current available trade months range from April to October 2026. Saudi Arabia (+49.20%), Germany (+10.72%) and UK (+30.28%) cross their country-specific forecast-gap thresholds. These positive gaps still warrant checking before changing stock.

## Slide 3 — Free Qwen, bounded risk and cost
Qwen2.5-1.5B Q4_K_M on CPU: headline classification and compatible action selection. Product/risk gates prevent irrelevant high-risk labels; Python calculates all numbers. Smaller 0.5B and larger 7B local models considered but not benchmarked.
Real news audit: 50 retrieved, 31 Qwen-classified, 19 prefiltered; 25 relevant, 25 irrelevant. Six synthetic scenarios matched. This is not an independent accuracy benchmark.
4 runs/month; maximum 21 calls/run, estimated 10,500 input / 1,400 output tokens/run. Local API fees $0. Hypothetical hosted over-quota compute: $0.09/monthly + 3 × $0.03/weekly = $0.18/month, no billing enabled. Production analyst time and infrastructure excluded.
**Business value:** exception-based review saves manual checking; evaluate review time, false alerts and actual management decisions during a pilot.
