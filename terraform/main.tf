terraform {
  required_version = ">= 1.5.0"
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

provider "docker" {}

resource "docker_network" "cloudops" {
  name = "cloudops-net"
}

resource "docker_volume" "prometheus_data" {
  name = "cloudops-prometheus-data"
}

resource "docker_volume" "grafana_data" {
  name = "cloudops-grafana-data"
}
