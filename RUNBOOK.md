# Runbook: Restore checkout alert coverage

## Goal

Show that Prometheus can see the synthetic checkout error, raise one `DemoCheckoutErrorActive` alert, and clear it when the test condition ends.

## 1. Start an isolated copy

Open this folder in your editor. In a terminal in the same folder, confirm Docker is running and start the three containers.

```sh
docker compose version
export COMPOSE_PROJECT_NAME="alert-label-lab-$(date +%s)"
docker compose config --quiet
docker compose up -d
docker compose ps
```

Keep using this terminal. The project name and addresses are shell variables. Get the assigned local addresses:

```sh
export DEMO="http://$(docker compose port demo-api 8080)"
export PROM="http://$(docker compose port prometheus 9090)"
export AM="http://$(docker compose port alertmanager 9093)"
curl -fsS "$DEMO/healthz"
curl -fsS "$PROM/-/ready"
curl -fsS "$AM/-/ready"
```

If a readiness call fails just after startup, wait a few seconds and repeat it. If it continues to fail, inspect `docker compose ps` and `docker compose logs --tail=30`. Do not work against any real service.

Evidence: [Record the three readiness results.]

## 2. Reproduce the quiet failure

Turn on the fake error. This changes an in-memory metric, not an actual payment or an HTTP error.

```sh
curl -fsS -X POST "$DEMO/simulate/error"
curl -fsS "$DEMO/metrics"
curl -fsSG "$PROM/api/v1/query" --data-urlencode 'query=up{job="demo-checkout"}'
curl -fsS "$PROM/api/v1/alerts"
```

Give Prometheus a few seconds to scrape. The app should be healthy and show an active error signal. Prometheus should show `up=0` for this target, and no active alert. Open the URL shown by `printf '%s/targets\n' "$PROM"` in a browser or inspect `curl -fsS "$PROM/api/v1/targets"` to see the failed scrape.

Evidence: [Record the active synthetic metric, target error and empty alert result.]

## 3. Repair the scrape

Compare the scrape address in `monitoring/prometheus.yml` with the container service name and **container port** in `compose.yaml`. Cross-container traffic does not use the temporary host port. Correct just the scrape address. Leave the alert rule unchanged for now.

```sh
docker compose exec -T prometheus promtool check config /etc/prometheus/lab/prometheus.yml
docker compose restart prometheus
```

Wait until Prometheus readiness returns, then refresh the addresses from step 1 if a host port changed. Run the previous `up` query again. Inspect the live metric:

```sh
curl -fsSG "$PROM/api/v1/query" --data-urlencode 'query=demo_checkout_error_active'
curl -fsS "$PROM/api/v1/alerts"
```

Evidence: [Record `up=1`, the metric's labels and value, and that the alert is still silent.]

## 4. Repair the alert rule

Compare the returned metric labels with the selector in `monitoring/checkout-alerts.yml`. Correct the stale value without removing the selector or weakening the threshold.

```sh
docker compose exec -T prometheus promtool check rules /etc/prometheus/lab/checkout-alerts.yml
docker compose restart prometheus
```

Wait for readiness and refresh the addresses if necessary. Allow up to 20 seconds for scraping, evaluation and propagation. Use the APIs below. The named alert should be `firing` in Prometheus and present once in Alertmanager.

```sh
curl -fsS "$PROM/api/v1/alerts"
curl -fsS "$AM/api/v2/alerts"
```

Evidence: [Record the final expression, labels and both firing receipts.]

## 5. Verify recovery

```sh
curl -fsS -X POST "$DEMO/simulate/clear"
curl -fsS "$DEMO/metrics"
curl -fsS "$PROM/api/v1/alerts"
curl -fsS "$AM/api/v2/alerts"
```

Allow up to 45 seconds, checking both APIs again if needed. The metric should return to zero. No active `DemoCheckoutErrorActive` should remain in either API. Confirm `up=1` still holds: silence caused by a lost scrape is not recovery.

Evidence: [Record the cleared signal, live scrape and no active alert in either system.]

## 6. Clean up

Verify `printf '%s\n' "$COMPOSE_PROJECT_NAME"` shows your lab project, then run:

```sh
docker compose down --volumes
docker compose ps -a
```

This removes only this lab's containers, network and volumes. Do not use Docker prune.

Evidence: [Record that the lab has no remaining containers. Note what your checks proved and which layer they did not test.]
