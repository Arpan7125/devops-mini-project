"""Build the mini project report as PDF and DOCX from ONE content list (so both always say the same thing)."""
import re
from pathlib import Path

P = Path(__file__).parent
SS, OUT = P / "screenshots", P / "outputs"
NAME = "MiniProject_CICD_K8s_Monitoring_2547116"
TITLE = "DevOps Mini Project: CI/CD, Kubernetes and Monitoring, End to End"
NOK = lambda l: "configuration file is" not in l

C = []  # the content: (kind, ...)
h = lambda t: C.append(("h", t))
p = lambda t: C.append(("p", t))
code = lambda t: C.append(("code", t))
out = lambda f, cap, keep=None: C.append(("out", f, cap, keep))
shot = lambda n, cap: C.append(("img", SS / f"{n}.jpg", cap))
img = lambda path, cap: C.append(("img", path, cap))
table = lambda rows, widths: C.append(("table", rows, widths))
pb = lambda: C.append(("pb",))

# ------------------------------------------------------------------------------------------------------------------
C.append(("title", TITLE))
p("<b>Aim:</b> Implement an end-to-end DevOps mini project that integrates CI/CD, Kubernetes and monitoring.")
p("<b>Idea:</b> one <i>git push</i> is tested, scanned, built into an image, deployed to staging, approved and released "
  "to production on Kubernetes; production is then watched by Prometheus, Grafana and Alertmanager. Monitoring itself is "
  "switched on <b>through the pipeline</b> (a configuration change in Git), and the pipeline's own release decisions "
  "(canary analysis, automatic rollback) are visible live on a production dashboard.")
p("<b>App:</b> Chai Stall, a small Python web service with a Helm chart (/order, /metrics, /healthz, /readyz). "
  "<b>Reference:</b> docker-k8s-zero-to-hero / cicd-observability (Ship It + See Everything), extended for this project "
  "with the integration commit, a production dashboard as code, production traffic and two release experiments.")
p("<b>Tools:</b> Windows 11, Docker Desktop + WSL2 Ubuntu, kind (Kubernetes v1.31), kubectl, Helm, Gitea, Jenkins "
  "2.580.2 (configuration as code, Job DSL, Kubernetes build agents), Kaniko, Trivy, Envoy Gateway (Gateway API), "
  "kube-prometheus-stack (Prometheus Operator, Prometheus, Alertmanager, Grafana, kube-state-metrics), Loki, Alloy, "
  "Jaeger, Mailpit. <b>Date:</b> 2 December 2026.")
table([["Requirement", "How it is met (evidence in this report)"],
       ["CI/CD", "Jenkins pipeline triggered by a Gitea webhook: test, secret scan, chart check against the API server, "
                 "Kaniko build, Trivy scan, artifact, Helm deploy to staging, approval, release (sections 3, 5)"],
       ["Kubernetes", "kind cluster with namespaces per stage, Pod Security restricted, least-privilege RBAC, "
                      "NetworkPolicy, PodDisruptionBudget, Helm releases, Gateway API blue/green and canary (2, 3)"],
       ["Monitoring", "Prometheus Operator ServiceMonitors, PrometheusRule alerts, Alertmanager email, Grafana "
                      "dashboard as code for production, Loki logs and Jaeger traces (4, 5)"],
       ["Integration", "monitoring of production enabled by a git commit shipped by the pipeline; dashboard shows "
                       "every release; canary analysis rolls a bad release back automatically (3-5)"]],
      [3.2, 13.8])
img(P / "architecture.png", "Figure 1. Architecture: CI/CD (top), the Kubernetes runtime (middle) and monitoring "
    "(bottom). The arrows are the path of one change, from git push to a graph in Grafana.")

pb()
h("1. Platform on Kubernetes")
p("Everything runs in one local kind cluster created from the WSL2 Ubuntu terminal. The CI/CD platform (Gitea, "
  "Jenkins, registry, Envoy Gateway) and the monitoring stack (kube-prometheus-stack, Loki, Alloy, Jaeger, Mailpit) "
  "were installed with the course scripts and run side by side with staging and production (about 54% of the node's "
  "memory).")
code("""./cicd-observability/scripts/local-cluster.sh check && ./cicd-observability/scripts/local-cluster.sh up
./cicd-observability/scripts/k8s-up.sh                                   # CI/CD platform
./cicd-observability/projects/see-everything/scripts/up.sh               # monitoring stack
./cicd-observability/scripts/new-app-repo.sh                             # app repo -> Gitea -> Jenkins jobs
./cicd-observability/scripts/forward.sh start all                        # all 10 doors on localhost""")
out("01-cluster.txt", "The cluster: one node, all namespaces, every Pod Running (CI/CD, staging, production with "
    "both colours, monitoring, logs and traces).", NOK)
out("02-doors.txt", "Ten browser doors opened by forward.sh start all.")

h("2. Before: production is not monitored")
p("Production (namespace stall-prod) was running two releases of the app, but Prometheus only scraped the demo "
  "namespace: there was no ServiceMonitor in stall-prod, so the query for production returned no series.")
out("03-before.txt", "Before the integration: no ServiceMonitor in stall-prod and no production series in Prometheus.")

pb()
h("3. The integration: monitoring shipped by the CI/CD pipeline")
p("The production values of the Helm chart got four lines that enable the chart's ServiceMonitor. The change was "
  "committed and pushed to the app repository; the webhook started the pipeline by itself, which tested, scanned, "
  "built, deployed to staging and stopped for approval. After <b>Ship it</b> the release reached production and the "
  "Prometheus Operator started scraping it. No kubectl command touched production: the change went through the same "
  "gates as code.")
out("04-integration-commit.txt", "The commit, the push and the pipeline that it started (all stages green up to "
    "Approval).")
shot("01_gitea_integration_commit", "The integration commit in Gitea: \"ops: monitor production with Prometheus "
     "(ServiceMonitor)\".")
shot("02_jenkins_approval_monitoring_release", "The pipeline waits for a human before production: \"Release it to "
     "production with bluegreen?\" - Ship it.")
out("05-after.txt", "After the release: a ServiceMonitor in stall-prod, Prometheus scrapes 3 production Pods (up = 1) "
    "and sees production traffic per Service.", NOK)

pb()
h("4. Production dashboard as code")
p("A Grafana dashboard for production was written as code (monitoring/make_prod_dashboard.py -> "
  "production-dashboard.json) and published as a ConfigMap with the label grafana_dashboard=1; Grafana's sidecar "
  "loads it without any clicks. Every panel is split by colour (chai-blue / chai-green), so a release shows up as "
  "traffic moving between colours and a bad release as errors on exactly one colour.")
table([["Panel", "PromQL (namespace stall-prod)"],
       ["Pods up", 'sum(up{job="chai-stall",namespace="stall-prod"})'],
       ["Version per colour", 'max by (service, version) (app_info{namespace="stall-prod"})'],
       ["Live colour", "share of /order requests per service (rate by service / total rate)"],
       ["Requests per colour", 'sum by (service) (rate(http_requests_total{namespace="stall-prod"}[1m]))'],
       ["Error ratio per colour", "5xx rate / all /order requests, by service, with the 1% SLO line"],
       ["p95 latency per colour", "histogram_quantile(0.95, sum by (service, le) (rate(..._bucket[2m])))"],
       ["Ready replicas", 'kube_deployment_status_replicas_available{namespace="stall-prod"}'],
       ["Orders by item", 'sum by (item) (rate(orders_total{namespace="stall-prod"}[1m])) (business metric)']],
      [3.6, 13.4])
out("06-dashboard.txt", "Publishing the dashboard with kubectl and finding it through Grafana's API.")
shot("03_prometheus_targets_stall_prod", "Prometheus target health: serviceMonitor/stall-prod/chai-blue and chai-green, "
     "3/3 UP each.")

pb()
h("5. Releases watched by monitoring")
p("Production traffic (about 6 orders per second through the Gateway on localhost:8090) ran during two releases "
  "started from Jenkins with Build with Parameters. Both used the canary strategy: 40% of customers go to the idle "
  "colour, the pipeline judges the canary on its own traffic, then promotes it or rolls it back.")
h("5a. A bad release (INJECT_BUG: 30% of orders fail) is rolled back automatically")
out("07-release-canary-bug.txt", "Build #2: 33 of 100 canary requests failed (limit 5%), the pipeline rolled back by "
    "itself and marked the build red. Traffic is back on chai-blue.")
shot("05_jenkins_canary_rollback_console", "Jenkins console: canary soak, judging chai-green on its own traffic, "
     "33% failed, rollback, 100% of traffic back to chai-blue.")
shot("06_jenkins_stage_view_release_failed", "Stage view: every gate passed, then Release to production failed on "
     "the canary health check.")
shot("04_dashboard_bad_canary_errors", "The same event in Grafana: chai-green takes traffic and its error ratio jumps "
     "to about 38% (far above the 1% SLO line), then drops back when the pipeline rolls it back.")
h("5b. A good release is promoted and traffic flips to green")
out("08-release-canary-good.txt", "Build #3: 0 of 100 canary requests failed, promoted: 100% of traffic to chai-green "
    "(1.0.3).")
shot("07_dashboard_good_canary_flip", "Grafana during the promotion: chai-green v1.0.3 takes over from chai-blue "
     "v1.0.2.")
shot("08_dashboard_latency_replicas_orders", "Latency, ready replicas per colour and the business metric (orders per "
     "item, including the new item vada).")
shot("09_jenkins_build_history", "Jenkins: #1 parameters registered, #2 rolled back (red), #3 promoted (green).")
shot("10_dashboard_whole_story_45m", "The whole project on one dashboard (45 minutes): monitoring switched on by the "
     "pipeline, the bad canary's error spike and rollback, then the flip to green v1.0.3 at 100%.")

pb()
h("6. Alerts")
p("The alert rules are a PrometheusRule (code in Git, unit-tested with promtool). The capacity rules already match "
  "namespace stall-.*, so production is covered as soon as it is scraped; the SLO burn-rate alerts use the shared "
  "job=\"chai-stall\" series. Alertmanager routes every alert labelled notify=email to the on-call inbox, with "
  "FIRING and RESOLVED emails (demonstrated in Lab 08's game day on the same stack).")
table([["Alert", "Fires when", "Severity"],
       ["ChaiStallDown", "no Pod of the service answers for 30 s", "critical"],
       ["OrderSLOFastBurn", "error budget burning 14x faster than allowed", "critical"],
       ["OrderSLOSlowBurn", "error budget burning steadily", "warning"],
       ["ChaiStallHighLatency", "p95 order latency above 500 ms for 30 s", "warning"],
       ["ChaiStallReplicasUnavailable", "a chai-* Deployment in stall-* has unavailable replicas for 1 min",
        "warning"],
       ["ChaiStallPodRestarting", "a chai-* Pod in stall-* restarted more than twice in 5 min", "warning"]],
      [5.0, 9.2, 2.8])

h("7. Project files")
table([["File", "What it is"],
       ["code/ci/Jenkinsfile, code/ci/pod.yaml", "the pipeline and its build Pod (python, tools, kaniko, trivy)"],
       ["code/ci/k8s-deploy.sh", "release logic: bluegreen, canary, analyse, promote, rollback (Helm + weights)"],
       ["code/chart/values-prod.yaml", "production values, including the integration (serviceMonitor.enabled)"],
       ["code/chart/servicemonitor.yaml, networkpolicy.yaml", "how production is scraped and who may reach it"],
       ["code/monitoring/prometheus-rules.yaml", "SLI recording rules and the alerts"],
       ["monitoring/production-dashboard.json (+ .py)", "the production Grafana dashboard as code"],
       ["outputs/*.txt, screenshots/*.jpg", "terminal evidence and live screenshots used in this report"]],
      [7.2, 9.8])

h("Problems faced and fixes")
for s in ["Running CI/CD and monitoring together on one laptop: Jenkins was paused while the monitoring stack was "
          "installed, then both ran together within about 4 GB.",
          "forward.sh keeps one set of doors at a time; the built-in 'all' set opened Jenkins, Gitea, staging, "
          "production, Grafana, Prometheus, Alertmanager, Jaeger, the inbox and the demo app together.",
          "Jenkins has no volume in this lab, so its generated jobs disappear when its Pod is recreated; re-running "
          "the seed job regenerated them from Git (jobs as code).",
          "WSL stopped responding once (Wsl/Service/0x8007274c); after wsl --shutdown and Docker Desktop restart, "
          "local-cluster.sh resume brought the cluster back with its data, and a Jenkins Pod stuck in Unknown was "
          "recreated.",
          "Production had no traffic of its own, so a small client sent orders through the Gateway to make the "
          "dashboards meaningful."]:
    C.append(("bullet", s))
h("Conclusion")
p("The project joins the three parts into one loop. A change in Git goes through automated gates and a human "
  "approval to a Kubernetes production that is protected by Pod Security, RBAC and NetworkPolicy. Releases are "
  "blue/green or canary with automatic analysis. Monitoring is configured as code and shipped by the same pipeline. "
  "The result is observable: a bad release was stopped by the pipeline within a minute and was visible on the "
  "production dashboard as an error spike on one colour, while a good release was promoted and seen as traffic moving "
  "from blue to green.")


# ------------------------------------------------------------------------------------------------------------------
SYM = {"✔": "[OK]", "✖": "[X]", "✅": "[OK]", "●": "*", "○": "o", "•": "-", "→": "->", "₹": "Rs ", "▶": ">",
       "❌": "[X]", "⏳": "", "—": "-", "…": "..."}


def clean(text, width=None):
    for k, v in SYM.items():
        text = text.replace(k, v)
    text = re.sub(r"\x1b\[[0-9;]*m", "", text)
    text = "".join(ch for ch in text if ord(ch) < 0x2500).rstrip()
    if not width:
        return text
    lines = []
    for ln in text.splitlines():
        while len(ln) > width:
            lines.append(ln[:width]); ln = "    " + ln[width:]
        lines.append(ln)
    return "\n".join(lines)


def read_out(f, keep):
    lines = (OUT / f).read_text(encoding="utf-8", errors="replace").splitlines()
    return "\n".join(l for l in lines if (keep(l) if keep else True))


def strip_tags(s):
    return re.sub(r"<[^>]+>", "", s)


# ---------------- PDF -----------------------------------------------------------------------------------------------
def build_pdf():
    from PIL import Image
    from reportlab.lib import colors
    from reportlab.lib.fonts import addMapping
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import (Image as RLImage, KeepTogether, PageBreak, Paragraph, Preformatted,
                                    SimpleDocTemplate, Spacer, Table, TableStyle)
    F = r"C:\Windows\Fonts"
    for n, f in [("Body", "calibri"), ("Body-Bold", "calibrib"), ("Body-It", "calibrii"), ("Mono", "consola")]:
        pdfmetrics.registerFont(TTFont(n, f"{F}\\{f}.ttf"))
    addMapping("Body", 0, 0, "Body"); addMapping("Body", 1, 0, "Body-Bold"); addMapping("Body", 0, 1, "Body-It")
    st = {
        "title": ParagraphStyle("t", fontName="Body-Bold", fontSize=19, leading=24, spaceAfter=8),
        "h": ParagraphStyle("h", fontName="Body-Bold", fontSize=14.5, leading=18, textColor=colors.HexColor("#1F3864"),
                            spaceBefore=10, spaceAfter=5),
        "p": ParagraphStyle("p", fontName="Body", fontSize=10.8, leading=14.2, spaceAfter=5),
        "cap": ParagraphStyle("c", fontName="Body", fontSize=10.2, leading=13, textColor=colors.HexColor("#333333"),
                              spaceBefore=6, spaceAfter=3),
        "code": ParagraphStyle("m", fontName="Mono", fontSize=7.5, leading=9.3, backColor=colors.HexColor("#F3F4F6"),
                               borderColor=colors.HexColor("#D0D4DA"), borderWidth=0.5, borderPadding=5,
                               spaceBefore=3, spaceAfter=8),
        "cell": ParagraphStyle("cell", fontName="Body", fontSize=9.4, leading=11.8),
        "bullet": ParagraphStyle("b", fontName="Body", fontSize=10.8, leading=14.2, leftIndent=12, bulletIndent=2,
                                 spaceAfter=3),
    }
    W = A4[0] - 4 * cm
    story = []
    for item in C:
        k = item[0]
        if k == "title":
            story.append(Paragraph(item[1], st["title"]))
        elif k == "h":
            story.append(Paragraph(item[1], st["h"]))
        elif k == "p":
            story.append(Paragraph(item[1], st["p"]))
        elif k == "bullet":
            story.append(Paragraph(item[1], st["bullet"], bulletText="-"))
        elif k == "code":
            story.append(Preformatted(clean(item[1], 118), st["code"]))
        elif k == "out":
            _, f, cap, keep = item
            story += [Paragraph(cap, st["cap"]), Preformatted(clean(read_out(f, keep), 118), st["code"])]
        elif k == "img":
            _, path, cap = item
            w, hh = Image.open(path).size
            im = RLImage(str(path), width=W, height=W * hh / w); im.hAlign = "CENTER"
            story.append(KeepTogether([Paragraph(cap, st["cap"]), im, Spacer(1, 6)]))
        elif k == "table":
            _, rows, widths = item
            data = [[Paragraph(("<b>%s</b>" % c) if i == 0 else c.replace("<", "&lt;"), st["cell"]) for c in r]
                    for i, r in enumerate(rows)]
            t = Table(data, colWidths=[x * cm for x in widths], repeatRows=1)
            t.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DCE4F2")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#B0B7C3")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F6F8FB")])]))
            story += [t, Spacer(1, 8)]
        elif k == "pb":
            story.append(PageBreak())

    def footer(c, doc):
        c.saveState(); c.setFont("Body", 9); c.setFillColor(colors.HexColor("#666666"))
        c.drawString(2 * cm, 1.2 * cm, "DevOps Mini Project - CI/CD + Kubernetes + Monitoring - 2547116")
        c.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"Page {doc.page}"); c.restoreState()

    SimpleDocTemplate(str(P / f"{NAME}.pdf"), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=1.8 * cm,
                      bottomMargin=1.8 * cm, title=TITLE, author="2547116").build(story, onFirstPage=footer,
                                                                                    onLaterPages=footer)


# ---------------- DOCX ----------------------------------------------------------------------------------------------
def build_docx():
    from docx import Document
    from docx.enum.text import WD_BREAK
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor
    doc = Document()
    s = doc.sections[0]
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin = s.right_margin = Cm(2); s.top_margin = s.bottom_margin = Cm(1.8)
    stl = doc.styles
    stl["Normal"].font.name = "Calibri"; stl["Normal"].font.size = Pt(11)
    stl["Title"].font.name = "Calibri"; stl["Title"].font.size = Pt(20)
    stl["Heading 1"].font.name = "Calibri"; stl["Heading 1"].font.size = Pt(15)
    stl["Heading 1"].font.color.rgb = RGBColor(0x1F, 0x38, 0x64)
    stl["Heading 1"].paragraph_format.keep_with_next = True
    ft = s.footer.paragraphs[0]; ft.text = "DevOps Mini Project - CI/CD + Kubernetes + Monitoring - 2547116"
    ft.runs[0].font.size = Pt(9)

    def rich(par, html):  # <b> and <i> only
        for part in re.split(r"(<b>.*?</b>|<i>.*?</i>)", html):
            if not part:
                continue
            r = par.add_run(strip_tags(part))
            r.bold = part.startswith("<b>"); r.italic = part.startswith("<i>")

    def mono(text):
        par = doc.add_paragraph(); par.paragraph_format.space_after = Pt(8)
        lines = clean(text).splitlines()
        for i, ln in enumerate(lines):
            r = par.add_run(ln); r.font.name = "Consolas"; r.font.size = Pt(7.5)
            r._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
            if i < len(lines) - 1:
                r.add_break(WD_BREAK.LINE)
        ppr = par._p.get_or_add_pPr(); shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear"); shd.set(qn("w:fill"), "F3F4F6"); ppr.append(shd)

    def cap(t):
        par = doc.add_paragraph(t); par.paragraph_format.keep_with_next = True

    for item in C:
        k = item[0]
        if k == "title":
            doc.add_paragraph(item[1], style="Title")
        elif k == "h":
            doc.add_heading(item[1], 1)
        elif k == "p":
            rich(doc.add_paragraph(), item[1])
        elif k == "bullet":
            doc.add_paragraph(item[1], style="List Bullet")
        elif k == "code":
            mono(item[1])
        elif k == "out":
            _, f, c, keep = item
            cap(c); mono(read_out(f, keep))
        elif k == "img":
            _, path, c = item
            cap(c); doc.add_picture(str(path), width=Cm(17))
        elif k == "table":
            _, rows, widths = item
            t = doc.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Table Grid"
            for i, r in enumerate(rows):
                for j, v in enumerate(r):
                    cell = t.cell(i, j); cell.width = Cm(widths[j]); cell.text = ""
                    run = cell.paragraphs[0].add_run(v); run.font.size = Pt(9.5); run.bold = (i == 0)
            doc.add_paragraph()
        elif k == "pb":
            doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    doc.core_properties.title = TITLE; doc.core_properties.author = "2547116"
    doc.save(P / f"{NAME}.docx")


build_pdf()
build_docx()
print("written", NAME + ".pdf and .docx")
