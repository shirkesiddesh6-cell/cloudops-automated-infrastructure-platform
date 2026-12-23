# CloudOps: Automated Infrastructure & Deployment Platform

A hands-on Cloud and DevOps project that builds, deploys and monitors a small containerized web service
with Terraform, Ansible, Docker Compose, Nginx, GitHub Actions, Prometheus and Grafana.
Everything runs locally on Ubuntu (WSL2) at no cost. No cloud resources are used.

## What it demonstrates

- **Infrastructure as code:** Terraform (Docker provider) creates the Docker network and volumes.
- **Configuration management:** an Ansible playbook prepares the host, deploys the Compose stack and checks `/health` through Nginx. A second run changes nothing (idempotent).
- **Containers:** a Dockerfile (non-root user, health check) and a Compose file with restart policies.
- **Reverse proxy:** Nginx is the only way to reach the app.
- **CI:** GitHub Actions validates Terraform, checks the Ansible playbook, builds the image and smoke-tests the stack.
- **Monitoring:** Prometheus scrapes the app, Node Exporter and itself. Grafana shows a dashboard.
- **Recovery testing:** failure tests are written up in [docs/recovery-test.md](docs/recovery-test.md).

## Architecture

The diagram is in [docs/architecture.md](docs/architecture.md).

## Tech stack

| Tool | Version used | Role |
|---|---|---|
| Terraform + Docker provider | 1.17.3 + 3.9.0 | Docker network and volumes |
| Ansible core | 2.20.1 | Host setup and deployment |
| Docker / Compose | 29.1.3 / 2.40.3 | Containers |
| Python (in the container) | 3.12 | Small web service with `/health` and `/metrics` |
| Nginx | 1.27 (alpine) | Reverse proxy on host port 8080 |
| Prometheus / Node Exporter | v3.5.0 / v1.9.1 | Metrics collection |
| Grafana | 12.1.0 | Dashboard |
| GitHub Actions | - | Continuous integration |

## Repository layout

```text
app/          Python service and Dockerfile
nginx/        Nginx reverse proxy configuration
terraform/    Docker network and volumes
ansible/      Inventory and playbook (site.yml)
monitoring/   Prometheus config, Grafana datasource and dashboard JSON
docs/         Architecture, recovery test, screenshots
.github/      CI workflow
docker-compose.yml
```

## Run it yourself

Needs Ubuntu or WSL2 with Docker (Compose v2), Terraform, Ansible (with the `community.docker` collection) and git.

```bash
git clone https://github.com/shirkesiddesh6-cell/cloudops-automated-infrastructure-platform.git
cd cloudops-automated-infrastructure-platform

# 1. Create the Docker network and volumes
cd terraform && terraform init && terraform apply && cd ..

# 2. Set the Grafana admin password (the .env file is ignored by git)
cp .env.example .env     # then edit .env and choose a password

# 3. Prepare the host and deploy the stack with Ansible
cd ansible && ansible-playbook site.yml --ask-become-pass
```

Without Ansible, `docker compose up -d` from the project root starts the same stack.

## Verify

```bash
curl localhost:8080/health        # {"status": "ok"} through Nginx
curl localhost:8080/nginx-health  # answered by Nginx itself
curl localhost:8080/metrics       # Prometheus-format metrics
```

- Prometheus targets: http://localhost:9090/targets
- Grafana: http://localhost:3000 (user `admin`, password from `.env`). Import `monitoring/grafana-dashboard.json` to load the dashboard. Only the Prometheus data source is provisioned automatically.

## Evidence

**CI: all runs green**

![GitHub Actions runs](docs/images/github-actions.png)

**Prometheus: all three targets UP**

![Prometheus targets](docs/images/prometheus-targets.png)

**Grafana dashboard: app request rate**

![Grafana dashboard](docs/images/grafana-dashboard.png)

## Test results

- **CI:** the `terraform`, `ansible` and `stack` jobs passed on every run shown above.
- **Idempotency:** the second Ansible run reported `changed=0`.
- **Reverse proxy:** port 8000 of the app is not reachable from the host, only through Nginx.
- **Recovery:** killing the app process on the host was recovered by Docker within 15 seconds (restart count 1, `/health` back to HTTP 200). A container stopped with `docker kill` was not restarted, because Docker treats it as a manual stop. Details in [docs/recovery-test.md](docs/recovery-test.md).

## Troubleshooting notes

- Compose reports the network `cloudops-net` as external and missing: run `terraform apply` first.
- The app container briefly showed `unhealthy` while many containers started at once on a busy laptop (health check timeout of 3 s).
- The CI `stack` job must create the external network and volumes before `docker compose up`, because Terraform only runs locally.
- Reset a forgotten Grafana password: `docker exec cloudops-grafana grafana cli admin reset-admin-password NEWPASSWORD`

## Limitations

- Local only: no AWS or other cloud resources are created, and none are claimed.
- Single host: recovery relies on Docker restart policies and health checks. It is not high availability.
- The dashboard has one panel (request rate). Node Exporter is scraped by Prometheus but its metrics are not charted yet, and inside Docker it describes the Linux VM that WSL provides.
- CI checks the project and smoke-tests the stack. It does not deploy anywhere.
- Ansible manages only the local machine. Terraform state is local and not committed.
- The CI workflow uses action versions that GitHub flags with a Node.js 20 deprecation warning.

## Cost

Zero. Only free, open-source tools and a free GitHub repository are used.

## Cleanup

```bash
docker compose down            # stops and removes the containers
cd terraform && terraform destroy   # removes the network and volumes, including stored monitoring data
```
