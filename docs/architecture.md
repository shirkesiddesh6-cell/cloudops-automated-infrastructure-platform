# CloudOps Platform Architecture

```mermaid
flowchart LR
    DEV["Developer"] -->|git push| GH["GitHub repository"]
    GH --> CI["GitHub Actions CI<br/>terraform fmt and validate<br/>ansible syntax check<br/>compose build and smoke test"]

    subgraph HOST["WSL2 Ubuntu host"]
        TF["Terraform<br/>Docker provider"] -->|creates| NET["Network cloudops-net<br/>and 2 volumes"]
        AN["Ansible playbook"] -->|docker compose up| STACK["Docker Compose stack"]
        subgraph NETG["Docker network cloudops-net"]
            NGINX["Nginx :8080"] --> APP["Python app<br/>/health and /metrics"]
            PROM["Prometheus :9090"] -->|scrapes| APP
            PROM -->|scrapes| NODE["Node Exporter"]
            GRAF["Grafana :3000"] -->|queries| PROM
        end
        STACK --> NGINX
    end
    USER["Browser"] --> NGINX
```

## How the pieces connect

- Terraform creates the Docker network and the two volumes locally.
- Docker Compose uses them as `external` resources. Prometheus and Grafana store their data in the volumes.
- Ansible prepares the host and runs `docker compose up`, then checks `/health` through Nginx.
- GitHub Actions only **checks** the project (formatting, syntax, build and a smoke test). It does not deploy.
- Prometheus **pulls** metrics from the app and from Node Exporter every 15 seconds. Grafana reads from Prometheus.
- Only Nginx is exposed to the host for the app. Prometheus and Grafana listen on `127.0.0.1` only.
