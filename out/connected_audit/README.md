# Connected-source audit — 19 December 2026
The monthly collection obtained 26 further valid Comtrade preview aggregate observations after March 2026, giving 3,341 total country-month rows. FRED was unavailable; the archived Frankfurter fallback provides FX for all new observations. The five markets have different latest available trade months. All five have actual recent RSS headlines.

The connected report is a two-step audit. First, the monthly collector fetched the new trade and FX records. Then it replayed the retrieved source cache and the 50 actual RSS headlines from the same audit date through the final feature, LightGBM, threshold, Qwen and HTML stages. This avoids needless repeated requests. The stored `raw/` records and `news.json` document these inputs. No automated emails or paid calls were made. Headline classifications are unverified model outputs, not established facts.

`python replay_connected_audit.py` recreates this report in a temporary workspace from the archived inputs (requires Qwen for the action step). The project's original March snapshot remains separate and reproducible.
