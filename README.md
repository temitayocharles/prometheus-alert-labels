# Prometheus silent alert lab

A fictional checkout service is healthy, but its monitoring stays silent even when the service emits a synthetic error signal. Find the two configuration mistakes, then prove that the alert fires and clears.

Start with [RUNBOOK.md](RUNBOOK.md). It walks through the incident in order and leaves space for your findings.

Runs on one machine with Docker Compose, curl and a browser. No account, cloud service, credentials or extra packages are required. All host ports bind to loopback and are assigned dynamically. Alertmanager is for local inspection only and has no external notification receiver. The app's simulation endpoints are for this local fixture, not for deployment.

## Files

- `compose.yaml`: three local containers.
- `app/app.py`: sample checkout service and synthetic metric.
- `monitoring/prometheus.yml`: scrape target and rule setup.
- `monitoring/checkout-alerts.yml`: alert expression and duration.
- `monitoring/alertmanager.yml`: local Alertmanager configuration.

Original sample code and documentation are MIT-licensed. See [LICENSE](LICENSE).
