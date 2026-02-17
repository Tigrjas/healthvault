# HealthVault

A self-hosted personal health records application for tracking appointments, conditions, medications, and more. Built for personal and family use.

## Requirements

[Docker Desktop](https://www.docker.com/products/docker-desktop/) — no other installs needed.

## Running the App

```bash
# First time
docker compose up --build

# After that
docker compose up
```

Open `http://localhost:8000` in your browser. To stop, press `Ctrl+C` or run `docker compose down`.

## Development

Files are mounted directly into the container, so changes are reflected without restarting:

- **Frontend** (HTML/CSS/JS) — refresh the browser
- **Backend** (Python) — auto-reloads via uvicorn
- **New packages** — requires a rebuild: `docker compose up --build`


## Data

The database is a single file at `backend/healthvault.db`, created automatically on first run and stored on your machine. To back it up, copy it anywhere safe. To reset, delete it and restart.