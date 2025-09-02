working/

This folder holds symlinks to the current “live” datasets for iteration.

- positions_mnq.csv → ../derived/positions_mnq.csv
- positions_nq_mes.csv → ../derived/positions_nq_mes.csv

Guidelines
- Read from working/ in notebooks/scripts for stable paths.
- For scratch/intermediate outputs, create a subfolder like `run-YYYYMMDD/` under working/.
- Promote finalized artifacts to derived/; update symlinks if you swap datasets.
- Do not modify the symlinked CSVs; only repoint the links.
