# AI Contributor Instructions

Concise rules for future AIs working in this repo. Keep it simple, data‑first, and document what you do.

Start here: read `agents.md`, then come back to this file.

## Scope & Canonical Data
- Canonical source: `original/TradeList_positions.csv` (pipe `|`, CRLF line endings).
- Focus: MNQ for training/validation/testing; NQ/MES as held‑out generalization.
- Portfolio and product rules (targets/drawdown) are out of scope here.

## Do / Don’t
- Do: read from `original/` and write new artifacts into `derived/` only.
- Don’t: modify or write into `original/` or `dont-touch/` (treat as read‑only).
- Do: keep work minimal and reproducible; prefer CSV/Parquet outputs.
- Don’t: row‑merge external exports or add new dependencies without need.

## Workflow
1) Preferred paths
- Read active datasets from `working/` (stable symlinks to current versions in `derived/`).
- Write new artifacts under `derived/` and add notes under `notes/`.
- Use descriptive names: `positions_mnq.csv`, `positions_nq_mes.csv`, `mnq_train.csv`, `mnq_val.csv`, `mnq_test.csv`, `mnq_summary.csv`, etc.
- Add a short run note under `notes/`: `notes/2025MMDD-<task>.md`.

2) Update documentation
- If you add or change datasets, update `docs/context.md` sections:
  - Files In This Folder
  - Keep It Simple (scope)
  - Simple Process (if you refine splits/procedure)
- If your change is small/one‑off, add a run note instead of editing multiple sections.

3) Splits & Symbols
- MNQ is the training universe; use chronological splits (train → val → test) by `EntryDate`.
- Use `derived/positions_nq_mes.csv` only for held‑out generalization checks.
- Optimize thresholds in ticks/points (e.g., 8 ticks); convert to dollars only for reports.

4) Parsing & Hygiene
- CSV delimiter is `|`; strip `\r` on ingest.
- Treat timestamps consistently; if you add session logic, document timezone.
- Keep anomalies isolated (e.g., map/exclude malformed roots like `QQQ&`).

5) Minimal QA
- Basic sanity checks on any new dataset:
  - Row count and header present
  - Symbol root distribution makes sense
  - No writes outside `derived/`

## File Naming Cheatsheet
- Datasets: `positions_mnq.csv`, `positions_nq_mes.csv`, `mnq_train.csv`, `mnq_val.csv`, `mnq_test.csv`.
- Summaries: `mnq_summary.csv`, `mnq_monthly_counts.csv` (optional), `nq_mes_summary.csv`.
- Notes: `notes-YYYYMMDD-<task>.md`.

## Run Note Template
Create `notes/2025MMDD-short.md` with:

- Date/Author: 2025‑MM‑DD · <AI/You>
- Input: original/TradeList_positions.csv (filters: MNQ | NQ/MES) or `working/positions_*.csv`
- Outputs: list of files you wrote to `derived/`
- Method: 1–3 lines on steps/assumptions (e.g., time split boundaries)
- Checks: quick sanity results (counts, symbol mix)

## Ask When Unsure
If data fields or assumptions are unclear, append questions at the bottom of `context.md` under “Open Questions”, or create a short `derived/notes-YYYYMMDD-questions.md`.

## Safety Notes
- Use `working/` paths for reads during analysis. For scratch outputs, create a `working/run-YYYYMMDD/` folder and write there.
- Promote finalized outputs to `derived/` and update `working/` symlinks if needed.
- Do not overwrite the symlinked datasets in `working/`; only repoint symlinks.
