"""Generate production-dashboard.json: the Grafana dashboard for releases shipped by the CI/CD pipeline into stall-prod.
Every panel is split by Service (chai-blue / chai-green), so a blue/green or canary release is visible as traffic moving
from one colour to the other, and a bad release shows up as errors on exactly one colour."""
import json
from pathlib import Path

NS = 'namespace="stall-prod"'
PROM = {"type": "prometheus", "uid": "prometheus"}


def stat(id_, title, expr, x, w, legend="", unit="none", decimals=None, thresholds=None, color_mode="background",
         text_mode="auto"):
    fc = {"unit": unit, "color": {"mode": "thresholds"},
          "thresholds": {"mode": "absolute", "steps": thresholds or [{"color": "green", "value": None}]}}
    if decimals is not None:
        fc["decimals"] = decimals
    return {"id": id_, "type": "stat", "title": title, "datasource": PROM, "gridPos": {"h": 5, "w": w, "x": x, "y": 1},
            "targets": [{"refId": "A", "expr": expr, "legendFormat": legend, "instant": True}],
            "fieldConfig": {"defaults": fc, "overrides": []},
            "options": {"colorMode": color_mode, "graphMode": "none", "textMode": text_mode, "justifyMode": "center",
                        "reduceOptions": {"calcs": ["lastNotNull"], "fields": "", "values": False}}}


def ts(id_, title, targets, x, y, w, unit="none", stacked=False, desc=""):
    return {"id": id_, "type": "timeseries", "title": title, "description": desc, "datasource": PROM,
            "gridPos": {"h": 8, "w": w, "x": x, "y": y},
            "targets": [{"refId": chr(65 + i), "expr": e, "legendFormat": l} for i, (e, l) in enumerate(targets)],
            "fieldConfig": {"defaults": {"unit": unit, "custom": {"lineWidth": 2, "fillOpacity": 15,
                                                                   "stacking": {"mode": "normal" if stacked else "none"}}},
                            "overrides": [
                                {"matcher": {"id": "byRegexp", "options": ".*blue.*"},
                                 "properties": [{"id": "color", "value": {"mode": "fixed", "fixedColor": "blue"}}]},
                                {"matcher": {"id": "byRegexp", "options": ".*green.*"},
                                 "properties": [{"id": "color", "value": {"mode": "fixed", "fixedColor": "green"}}]}]},
            "options": {"legend": {"displayMode": "list", "placement": "bottom"}, "tooltip": {"mode": "multi"}}}


def row(id_, title, y):
    return {"id": id_, "type": "row", "title": title, "collapsed": False, "gridPos": {"h": 1, "w": 24, "x": 0, "y": y},
            "panels": []}


# "or (... * 0)" keeps a 0 for a colour that has had no 5xx yet, so a healthy colour draws a flat 0% line.
err = (f'sum by (service) (rate(http_requests_total{{{NS},path="/order",status=~"5.."}}[1m]) '
       f'or rate(http_requests_total{{{NS},path="/order"}}[1m]) * 0) '
       f'/ sum by (service) (rate(http_requests_total{{{NS},path="/order"}}[1m]))')
panels = [
    row(1, "Production right now (what the CI/CD pipeline released)", 0),
    stat(2, "Pods up (Prometheus targets)", f'sum(up{{job="chai-stall",{NS}}})', 0, 4,
         thresholds=[{"color": "red", "value": None}, {"color": "green", "value": 1}]),
    stat(3, "Version per colour", f'max by (service, version) (app_info{{{NS}}})', 4, 8, legend="{{service}} v{{version}}",
         color_mode="value", text_mode="name"),
    stat(4, "Live colour (share of orders)",
         f'sum by (service) (rate(http_requests_total{{{NS},path="/order"}}[1m])) / ignoring(service) group_left '
         f'sum(rate(http_requests_total{{{NS},path="/order"}}[1m]))', 12, 6, legend="{{service}}", unit="percentunit",
         decimals=0, color_mode="value"),
    stat(5, "Firing alerts in production",
         f'count(ALERTS{{alertstate="firing",{NS}}}) or vector(0)', 18, 6,
         thresholds=[{"color": "green", "value": None}, {"color": "red", "value": 1}]),
    row(6, "Releases: traffic, errors and latency per colour", 6),
    ts(7, "Requests per second by colour (a blue/green flip moves the line)",
       [(f'sum by (service) (rate(http_requests_total{{{NS}}}[1m]))', "{{service}}")], 0, 7, 12, unit="reqps"),
    ts(8, "Order error ratio by colour (a bad release shows here first)",
       [(err, "{{service}}"), ("vector(0.01)", "SLO limit 1%")], 12, 7, 12, unit="percentunit"),
    ts(9, "p95 order latency by colour",
       [(f'histogram_quantile(0.95, sum by (service, le) (rate(http_request_duration_seconds_bucket{{{NS},path="/order"}}[2m])))',
         "{{service}} p95")], 0, 15, 12, unit="s"),
    ts(10, "Ready replicas per colour (kube-state-metrics)",
       [(f'kube_deployment_status_replicas_available{{{NS},deployment=~"chai-.*"}}', "{{deployment}}")], 12, 15, 12),
    ts(11, "Orders per second by item in production (business metric)",
       [(f'sum by (item) (rate(orders_total{{{NS}}}[1m]))', "{{item}}")], 0, 23, 24, unit="ops", stacked=True),
]
dash = {"uid": "chai-prod", "title": "Chai Stall: Production releases (CI/CD + monitoring)", "schemaVersion": 39,
        "version": 1, "editable": True, "refresh": "5s", "time": {"from": "now-30m", "to": "now"},
        "tags": ["mini-project", "production", "cicd"], "timezone": "browser", "panels": panels}
out = Path(__file__).with_name("production-dashboard.json")
out.write_text(json.dumps(dash, indent=2), encoding="utf-8")
print("written", out, len(panels), "panels")
