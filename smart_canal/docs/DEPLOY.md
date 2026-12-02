# Deploying for free

The app is one web service (FastAPI backend + dashboard). With `DEMO_MODE=true` it feeds itself simulated canal
nodes, so the public link always shows live data: no second process needed.

## Option A - Render (recommended, free)
1. Push this folder to a GitHub repo (the `.env` file is git-ignored; `.env.example` is committed).
   ```bash
   git init && git add . && git commit -m "Smart Canal Monitor"
   git branch -M main
   git remote add origin https://github.com/<you>/<repo>.git && git push -u origin main
   ```
2. render.com -> sign in with GitHub -> **New + -> Blueprint** -> choose the repo. Render reads `render.yaml`
   (Docker build, free plan, `DEMO_MODE=true`) -> **Apply**.
   *(Manual alternative: New + -> Web Service -> Runtime **Docker** -> Free -> add env var `DEMO_MODE=true`.)*
3. After ~5-8 min you get `https://<name>.onrender.com`. Done: dashboard, API docs at `/docs`, health at `/api/health`.

Free-tier behaviour: the instance sleeps after ~15 min idle (first visit then takes ~30-60 s) and memory is not
persistent. Open the link a minute before you present it.

## Option B - Railway / any Docker host
`docker build -t canal . && docker run -p 8000:8000 canal` runs it anywhere. Railway/Fly/Koyeb pick up the
`Dockerfile` automatically; they inject `$PORT`. A `Procfile` + `build.sh` are included for non-Docker runtimes
(build command `./build.sh`, start command in `Procfile`).

## Option C - GitHub Pages (static only)
Pages cannot run Python, so use the browser-only demo in `docs/index.html` (simplified risk score, same look).
Repo -> Settings -> Pages -> Deploy from branch -> `main` / `/docs`. URL: `https://<you>.github.io/<repo>/`.
Use this as a backup link; Option A is the real system.

## Environment variables
| Variable | Default | Purpose |
|---|---|---|
| `DEMO_MODE` | `false` in code, `true` in `.env.example`, Dockerfile and render.yaml | Simulated nodes feed the dashboard. Set `false` when real sensors send data (demo mode resets stored data every replay). |
| `DEMO_INTERVAL_SEC` | `0.5` | Seconds per simulated 10-minute step |
| `AUTO_TRAIN` | `true` | Train the model at startup if `model.joblib` is missing |
| `PORT` | `8000` | Set automatically by hosts |
| `API_KEY` | empty | If set, `POST /api/readings` needs header `X-API-Key` |
| `ALERT_WEBHOOK_URL` | empty | Every alert is POSTed here as JSON |
| `MONGO_URI`, `MONGO_DB` | empty | Persist readings/alerts in MongoDB |
| `KAFKA_BOOTSTRAP`, `KAFKA_TOPIC` | empty / `canal.readings` | Consume readings from Kafka |

Local: `cp .env.example .env && pip install -r requirements.txt && python run.py` -> http://localhost:8000
(`.env` is read automatically; real environment variables win over it.)

## Going from demo to real sensors
1. Set `DEMO_MODE=false` and a strong `API_KEY` on the host.
2. On each Pi: `NODE_ID=canal-km-04 SERVER=https://<your-url> API_KEY=<same key> python -m sensor_node.pi_node`
   (see `docs/HARDWARE.md`). Free hosts forget data on restart; attach MongoDB (e.g. a free Atlas cluster via `MONGO_URI`).

## Troubleshooting
- **Blank dashboard page:** hard-refresh (Ctrl+F5); React is bundled in `dashboard/vendor`, no CDN is used.
- **"WARMING UP" for a long time:** the model needs 36 readings per node (6 h of canal time); in demo mode that is instant.
- **First boot is slow with no Docker build:** the model trains once (30-60 s); watch the logs.
- **Render says port not detected:** the start command must bind `0.0.0.0:$PORT` (Dockerfile/Procfile already do).
