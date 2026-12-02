# Field pilot runbook (Weeks 14-15)

## Before going to the canal
1. Server: `docker compose up --build` (or run backend + dashboard directly) on a machine reachable from the canal (college server / cloud VM). Set `API_KEY` and open port 8000 (and 29092 if using Kafka).
2. Bench-test every node with `--dry-run`, then against the server for 24 h indoors.
3. Calibrate pH (4.00 / 7.00 buffers) and DO the same day you deploy; record the values and date.

## On site
4. Install 2-3 nodes along one canal section (inlet, middle, outlet). Note GPS + node IDs (`canal-km-XX`).
5. Confirm readings appear on the dashboard within one interval (10 min) and that the CSV export contains them.
6. Take a **manual reference sample** (and photo) at each node at deployment and then weekly - this is your ground truth.

## During the trial
7. Log every real bloom / visible algae observation with date, location and photo.
8. Weekly: clean probes, re-check calibration drift against buffers, export CSV for backup.

## After the trial (evaluation chapter)
9. Retrain: replace `build_dataset()` in `backend/ml/train.py` with the CSV + your bloom observations as labels, rerun `python -m backend.ml.evaluate`-style analysis on held-out days.
10. Report: detection rate, lead time, false alarms per node-week, uptime, and probe drift. Compare against the simulated numbers in `docs/evaluation.md` and be explicit about the gap.
11. Integration: point `ALERT_WEBHOOK_URL` at the irrigation department's system (or SMS gateway) and use the CSV export for their existing reports.
