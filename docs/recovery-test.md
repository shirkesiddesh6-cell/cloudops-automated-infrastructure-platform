# Failure and recovery test

Environment: Docker Compose stack on WSL2 (app, Nginx, Prometheus, Grafana, Node Exporter).
The app service uses `restart: unless-stopped` and a Docker health check on `/health`.

## Test 1: `docker kill cloudops-app` (manual stop)

- Immediately after: Nginx returned `502 Bad Gateway`.
- 20 seconds later: still `502`.
- Container state: `Exited (137)`, restart count `0`.
- Observation: Docker did not restart a container that was stopped with a manual command.
  `docker start cloudops-app` brought the service back.

## Test 2: kill the app process on the host (simulated crash)

- Method: `sudo kill -9` on the container's main process ID.
- 15 seconds later: `/health` through Nginx returned `{"status": "ok"}` with HTTP 200.
- Container state: `running`, restart count `1`, health `(healthy)`.
- `app_uptime_seconds` was `106` shortly afterwards, showing the process had restarted.
- Observation: a real crash is recovered automatically, and Nginx keeps working.

## Limits

- This is single-host recovery by Docker restart policy, not high availability.
- If the host or WSL itself stops, everything stops until it is started again.
