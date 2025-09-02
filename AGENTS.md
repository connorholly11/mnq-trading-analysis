# Agents Guide (Start Here)

This is the first file to read. It orients you to the repo layout, where to read/write data, and what to update.

## Quick Map
- Data source (read-only): `original/transformed_trades.csv` and `original/TradeList_positions.csv`
- Working dataset (read during analysis): `working/transformed_mnq.csv` (MNQ, event-level)
- QA dataset (closed trades): `derived/positions_mnq.csv` (not in working)
- Held-out dataset: `derived/positions_nq_mes.csv` (optional later)
- Final outputs: `derived/` (write finalized datasets/reports here)
- Scratch outputs: `working/run-YYYYMMDD/` (create per run)
- Docs: `docs/context.md` (scope, datasets), `docs/instructions.md` (rules/workflow)
- Notes: `notes/` (short run notes)

## Visuals
- See `docs/visuals.md` for saved charts (PNG) under `derived/plots/` for the current best candidate(s). Update this doc when adding new visuals.

## TL;DR Workflow
- Analyze MNQ from `working/positions_mnq.csv`.
- Save scratch/intermediate results to `working/run-YYYYMMDD/`.
- When finalized, promote to `derived/` and (if needed) update `working/` symlinks.
- Add a short note in `notes/` and update `docs/context.md` only if datasets/process changed.

## Do / Don’t
- Do: keep `original/` and `dont-touch/` read-only.
- Do: optimize thresholds in ticks/points (e.g., 8 ticks); convert to $ only for reporting.
- Don’t: modify CSVs in `working/` directly (they are symlinks). Repoint the symlink to a new file in `derived/` instead.

## Read Next
- `docs/context.md` — datasets, scope, simple process.
- `docs/instructions.md` — detailed rules, naming, and templates.
