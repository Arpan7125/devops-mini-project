"""Draw architecture.png: how CI/CD, Kubernetes and monitoring connect in the mini project."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 2200, 1250
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)
F = r"C:\Windows\Fonts"
f_title = ImageFont.truetype(F + r"\calibrib.ttf", 40)
f_lane = ImageFont.truetype(F + r"\calibrib.ttf", 30)
f_box = ImageFont.truetype(F + r"\calibrib.ttf", 26)
f_small = ImageFont.truetype(F + r"\calibri.ttf", 22)

NAVY, GREY = (31, 56, 100), (90, 90, 90)
LANES = [  # (y0, y1, label, fill)
    (90, 420, "CI/CD  (namespace cicd)", (238, 243, 251)),
    (450, 820, "Kubernetes runtime  (kind cluster z2h)", (237, 247, 238)),
    (850, 1220, "Monitoring  (namespaces monitoring, observability, mail)", (253, 244, 232)),
]
d.text((40, 25), "Mini project: one git push -> tested, built, released, and watched in production", font=f_title, fill=NAVY)
for y0, y1, label, fill in LANES:
    d.rounded_rectangle([30, y0, W - 30, y1], 18, fill=fill, outline=(200, 205, 215), width=2)
    d.text((50, y0 + 10), label, font=f_lane, fill=NAVY)


def box(x, y, w, h, title, sub="", fill=(255, 255, 255), edge=NAVY):
    d.rounded_rectangle([x, y, x + w, y + h], 14, fill=fill, outline=edge, width=3)
    tw = d.textlength(title, font=f_box)
    d.text((x + (w - tw) / 2, y + 14), title, font=f_box, fill=(20, 20, 20))
    for i, line in enumerate(sub.split("\n") if sub else []):
        lw = d.textlength(line, font=f_small)
        d.text((x + (w - lw) / 2, y + 50 + i * 26), line, font=f_small, fill=GREY)
    return (x, y, w, h)


def arrow(p, q, label="", color=NAVY, lx=0, ly=-30):
    d.line([p, q], fill=color, width=4)
    import math
    a = math.atan2(q[1] - p[1], q[0] - p[0])
    s = 18
    d.polygon([q, (q[0] - s * math.cos(a - 0.4), q[1] - s * math.sin(a - 0.4)),
               (q[0] - s * math.cos(a + 0.4), q[1] - s * math.sin(a + 0.4))], fill=color)
    if label:
        mx, my = (p[0] + q[0]) / 2 + lx, (p[1] + q[1]) / 2 + ly
        tw = d.textlength(label, font=f_small)
        d.rectangle([mx - tw / 2 - 4, my - 2, mx + tw / 2 + 4, my + 26], fill="white")
        d.text((mx - tw / 2, my), label, font=f_small, fill=color)


# CI/CD lane
dev = box(60, 170, 250, 150, "Developer", "git push\n(values-prod.yaml,\ncode, tests)")
gitea = box(400, 170, 270, 150, "Gitea", "app repo chai-stall\nwebhook on push")
jen = box(760, 140, 760, 220, "Jenkins pipeline (one build Pod per run)",
          "Checkout > Test > Secret scan || Chart check (API dry-run)\n> Build image (Kaniko) > Scan (Trivy) > Record artifact\n"
          "> Deploy to staging (Helm + helm test) > Approval\n> Release to production: blue/green or canary + analysis")
reg = box(1620, 170, 520, 150, "Image registry", "registry.cicd:5000  /  localhost:30500\nchai-stall:1.0.N")
arrow((310, 245), (400, 245), "push")
arrow((670, 245), (760, 245), "webhook")
arrow((1520, 245), (1620, 245), "image")

# Runtime lane
stg = box(80, 540, 420, 200, "stall-staging", "Helm release chai-stall\nPod Security: restricted\nsmoke test (helm test)")
gw = box(620, 540, 420, 200, "Envoy Gateway", "HTTPRoute chai\nweights blue / green\n(100/0, 60/40, 0/100)")
prod = box(1160, 520, 980, 240, "stall-prod  (3 Pods per colour)",
           "chai-blue  v1.0.2        chai-green  v1.0.3\nServiceMonitor per colour  (added by the integration commit)\n"
           "NetworkPolicy allows: monitoring, cicd, gateway  |  PDB  |  RBAC for jenkins-agent")
arrow((1100, 360), (290, 540), "helm upgrade --wait", lx=-60, ly=50)
arrow((1240, 360), (1650, 520), "release + canary analysis / rollback", lx=150, ly=-20)
arrow((1040, 640), (1160, 640), "traffic")
d.text((640, 770), "customers -> localhost:8090 -> Gateway", font=f_small, fill=GREY)

# Monitoring lane
prom = box(1160, 920, 470, 210, "Prometheus", "scrapes /metrics every 5 s\nServiceMonitors (Operator)\nPrometheusRule: SLO burn,\nlatency, down, restarts")
graf = box(620, 920, 440, 210, "Grafana", "dashboards as code:\nChai Stall: Production releases\n(per colour: traffic, errors,\nlatency, version)")
am = box(1700, 920, 440, 210, "Alertmanager", "route notify=email\n-> Mailpit inbox\noncall@z2h.local\nFIRING / RESOLVED")
loki = box(80, 920, 440, 210, "Loki + Jaeger", "logs (Alloy ships Pod logs)\ntraces (OTLP)\nlinked by trace_id")
arrow((1650, 760), (1450, 920), "scrape /metrics", lx=110, ly=-10)
arrow((1160, 1025), (1060, 1025), "PromQL")
arrow((1630, 1025), (1700, 1025), "alerts")
arrow((520, 1025), (620, 1025), "logs/traces")

out = Path(__file__).with_name("architecture.png")
img.save(out)
print("written", out)
