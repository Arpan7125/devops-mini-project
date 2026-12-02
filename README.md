# DevOps Mini Project: CI/CD + Kubernetes + Monitoring

One `git push` is tested, scanned, built, deployed to staging, approved and released to production on Kubernetes,
and production is watched by Prometheus, Grafana and Alertmanager. Monitoring of production is itself switched on by
a commit that the pipeline ships, and the pipeline's canary analysis and rollbacks are visible on a production dashboard.

Report to submit: `MiniProject_Report_2547116.pdf` (editable copy: `.docx`; rebuild with `build_simple_report.py`).
A longer, detailed version with all terminal output is in `extra_detailed_version/`.

## Folder
| Path | What |
|---|---|
| `code/ci/` | `Jenkinsfile`, build Pod (`pod.yaml`), release logic (`k8s-deploy.sh`) |
| `code/chart/` | `values-prod.yaml` (with the integration: `serviceMonitor.enabled: true`), ServiceMonitor and NetworkPolicy templates |
| `code/monitoring/prometheus-rules.yaml` | recording rules and alerts (PrometheusRule) |
| `monitoring/` | production Grafana dashboard as code (`make_prod_dashboard.py` -> `production-dashboard.json`) |
| `outputs/` | terminal evidence, numbered in the order it was taken |
| `screenshots/` | live screenshots used in the report |
| `build_report.py`, `make_architecture.py` | rebuild the report and the diagram |

## Run it again (Ubuntu / WSL2 terminal, in `~/docker-k8s-zero-to-hero`)
```bash
./cicd-observability/scripts/local-cluster.sh up                       # or: resume
./cicd-observability/scripts/k8s-up.sh                                 # Gitea, Jenkins, registry, Envoy Gateway
./cicd-observability/projects/see-everything/scripts/up.sh             # Prometheus, Alertmanager, Grafana, Loki, Jaeger
./cicd-observability/scripts/new-app-repo.sh                           # ~/chai-stall -> Gitea -> Jenkins jobs
./cicd-observability/scripts/forward.sh start all                      # all 10 doors on localhost

# the integration: monitor production, shipped by the pipeline
printf 'serviceMonitor:\n  enabled: true\n' >> ~/chai-stall/chart/chai-stall/values-prod.yaml
git -C ~/chai-stall commit -am "ops: monitor production with Prometheus (ServiceMonitor)" && git -C ~/chai-stall push
# Jenkins http://localhost:8081 (admin / z2h-jenkins): build waits at Approval -> Ship it

# the production dashboard (from this folder, path as seen from Ubuntu)
kubectl -n monitoring create configmap chai-prod-dashboard --from-file=chai-prod.json=monitoring/production-dashboard.json \
  --dry-run=client -o yaml | kubectl label --local -f - grafana_dashboard=1 -o yaml | kubectl apply -f -
# Grafana http://localhost:3000 (admin / z2h-grafana) -> "Chai Stall: Production releases (CI/CD + monitoring)"

# releases: Jenkins -> ci-cd -> Build with Parameters
#   STRATEGY=canary CANARY_PERCENT=40 INJECT_BUG=true   -> canary fails its check, automatic rollback (red build)
#   STRATEGY=canary CANARY_PERCENT=40 INJECT_BUG=false  -> promoted, traffic flips to the other colour
kubectl get servicemonitor -A
kubectl -n stall-prod get deploy -o wide
kubectl -n stall-prod get httproute chai -o jsonpath='{range .spec.rules[0].backendRefs[*]}{.name}={.weight} {end}'
```
Pause when done: `./cicd-observability/scripts/local-cluster.sh pause` (resume later with `resume`).
