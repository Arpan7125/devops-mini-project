"""Simple, plain mini project report (PDF + DOCX): a normal student lab record, black and white, Times New Roman."""
from pathlib import Path

P = Path(__file__).parent
SS = P / "screenshots"
NAME = "MiniProject_Report_2547116"

C = []
title = lambda t: C.append(("title", t))
sub = lambda t: C.append(("sub", t))
h = lambda t: C.append(("h", t))
p = lambda t: C.append(("p", t))
li = lambda t: C.append(("li", t))
code = lambda t: C.append(("code", t))
fig = lambda path, cap: C.append(("fig", path, cap))

title("DevOps Mini Project")
sub("End-to-End CI/CD Pipeline with Kubernetes and Monitoring")
sub("Name: ______________________          Register No: 2547116          Date: 02-12-2026")

h("1. Aim")
p("To build a small end-to-end DevOps project in which code pushed to Git is automatically tested, built and "
  "deployed to Kubernetes through a CI/CD pipeline, and the deployed application is monitored using Prometheus, "
  "Grafana and Alertmanager.")

h("2. Tools Used")
for t in ["Docker Desktop with WSL2 (Ubuntu)", "kind - a Kubernetes cluster running inside Docker",
          "Gitea - Git server that stores the application code", "Jenkins - CI/CD server that runs the pipeline",
          "Kaniko and Trivy - to build the Docker image and scan it for vulnerabilities",
          "Helm - to deploy the application to Kubernetes",
          "Prometheus, Grafana and Alertmanager - for monitoring, dashboards and alerts"]:
    li(t)

h("3. Project Description")
p("The application used is Chai Stall, a small Python web app taken from the docker-k8s-zero-to-hero course "
  "repository. It has an API to place orders and it exposes its metrics at /metrics.")
p("When I push code to the Gitea repository, a webhook starts the Jenkins pipeline. The pipeline runs the unit "
  "tests, checks for secrets in the code, checks the Helm chart, builds the image with Kaniko, scans it with Trivy "
  "and deploys it to a staging namespace. After I approve it, the pipeline releases it to production.")
p("Production runs two copies of the app, called blue and green. A new version is first started on the copy that "
  "is not in use and then traffic is moved to it. With the canary option only 40% of users get the new version "
  "first, and the pipeline checks it before moving everyone. If the check fails, the pipeline rolls back by itself.")
p("At the start, Prometheus was not collecting any data from production. To fix this I enabled a ServiceMonitor in "
  "the production Helm values and pushed the change to Git, so the pipeline itself deployed the monitoring. I also "
  "made a Grafana dashboard for production that shows traffic, errors, latency and the running version for each "
  "copy (blue and green).")

h("4. Architecture")
fig(P / "diagram.png", "Fig. 1: Architecture of the project")

h("5. Procedure")
p("All the commands were run in the Ubuntu (WSL2) terminal inside the course folder.")
p("<b>Step 1:</b> Create the Kubernetes cluster.")
code("./cicd-observability/scripts/local-cluster.sh up\nkubectl get nodes")
p("<b>Step 2:</b> Install the CI/CD tools (Gitea, Jenkins, registry) and the monitoring tools (Prometheus, "
  "Grafana, Alertmanager).")
code("./cicd-observability/scripts/k8s-up.sh\n./cicd-observability/projects/see-everything/scripts/up.sh")
p("<b>Step 3:</b> Create the application repository, connect it to Jenkins and open the web pages.")
code("./cicd-observability/scripts/new-app-repo.sh\n./cicd-observability/scripts/forward.sh start all")
p("<b>Step 4:</b> Enable monitoring for production. I added these lines to chart/chai-stall/values-prod.yaml and "
  "pushed the change.")
code("serviceMonitor:\n  enabled: true")
code('git commit -am "ops: monitor production with Prometheus"\ngit push')
p("<b>Step 5:</b> The push started the Jenkins pipeline automatically. When it reached the Approval stage I "
  "clicked Ship it, and the pipeline released the change to production.")
p("<b>Step 6:</b> Check that Prometheus is collecting data from production.")
code("kubectl get servicemonitor -A\n# Prometheus query:  up{namespace=\"stall-prod\"}")
p("<b>Step 7:</b> Add the production dashboard to Grafana.")
code("kubectl -n monitoring create configmap chai-prod-dashboard \\\n"
     "  --from-file=chai-prod.json=production-dashboard.json\n"
     "kubectl -n monitoring label configmap chai-prod-dashboard grafana_dashboard=1")
p("<b>Step 8:</b> Test two releases from Jenkins using Build with Parameters: first a canary release with a bug "
  "(INJECT_BUG ticked), then a normal canary release.")

h("6. Output")
fig(SS / "01_gitea_integration_commit.jpg", "Fig. 2: Commit that enables monitoring for production")
fig(SS / "02_jenkins_approval_monitoring_release.jpg", "Fig. 3: Pipeline waiting for approval before production")
fig(SS / "03_prometheus_targets_stall_prod.jpg", "Fig. 4: Prometheus collecting metrics from the production pods")
fig(SS / "05_jenkins_canary_rollback_console.jpg",
    "Fig. 5: Release with a bug - 33% of requests failed, so the pipeline rolled back")
fig(SS / "04_dashboard_bad_canary_errors.jpg", "Fig. 6: Grafana showing the error spike on the green copy")
fig(SS / "09_jenkins_build_history.jpg", "Fig. 7: Jenkins builds - #2 rolled back, #3 successful")
fig(SS / "10_dashboard_whole_story_45m.jpg",
    "Fig. 8: Production dashboard - error spike, rollback, and then traffic moving to green (v1.0.3)")

h("7. Problems Faced")
li("Running Jenkins and the monitoring tools together needed a lot of memory, so I stopped Jenkins while "
   "installing the monitoring stack.")
li("Jenkins lost its jobs whenever its pod restarted, so I ran the seed job again to create them.")
li("WSL stopped responding once. I restarted it and resumed the cluster, and everything came back.")

h("8. Result")
p("The CI/CD pipeline, Kubernetes and monitoring were connected successfully. A git push was tested, built and "
  "deployed to production automatically. When a release with a bug was deployed, the pipeline detected the errors "
  "and rolled it back, and the error spike was also visible in Grafana. The next good release was promoted and the "
  "traffic moved from blue to green.")


# ---------------- PDF (reportlab) ------------------------------------------------------------------------------
def build_pdf():
    from PIL import Image
    from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
    from reportlab.lib.fonts import addMapping
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import (Image as RLImage, KeepTogether, Paragraph, Preformatted, SimpleDocTemplate,
                                    Spacer)
    F = r"C:\Windows\Fonts"
    for n, f in [("T", "times"), ("T-B", "timesbd"), ("T-I", "timesi"), ("Cour", "cour")]:
        pdfmetrics.registerFont(TTFont(n, f"{F}\\{f}.ttf"))
    addMapping("T", 0, 0, "T"); addMapping("T", 1, 0, "T-B"); addMapping("T", 0, 1, "T-I")
    s = {"title": ParagraphStyle("a", fontName="T-B", fontSize=18, leading=24, alignment=TA_CENTER, spaceAfter=4),
         "sub": ParagraphStyle("b", fontName="T", fontSize=12.5, leading=17, alignment=TA_CENTER, spaceAfter=4),
         "h": ParagraphStyle("c", fontName="T-B", fontSize=14, leading=18, spaceBefore=14, spaceAfter=6,
                             keepWithNext=1),
         "p": ParagraphStyle("d", fontName="T", fontSize=12, leading=17, spaceAfter=7),
         "li": ParagraphStyle("e", fontName="T", fontSize=12, leading=17, leftIndent=18, bulletIndent=6,
                              spaceAfter=2),
         "code": ParagraphStyle("f", fontName="Cour", fontSize=10, leading=13, leftIndent=18, spaceBefore=2,
                                spaceAfter=9),
         "cap": ParagraphStyle("g", fontName="T-I", fontSize=11, leading=14, alignment=TA_CENTER, spaceBefore=4,
                               spaceAfter=12)}
    W = A4[0] - 5 * cm
    story = []
    held = None  # a heading waiting to be kept on the same page as the figure after it
    for i, it in enumerate(C):
        k = it[0]
        if k == "h" and i + 1 < len(C) and C[i + 1][0] == "fig":
            held = Paragraph(it[1], s["h"]); continue
        if k in ("title", "sub", "h", "p"):
            story.append(Paragraph(it[1].replace("  ", "&nbsp;&nbsp;"), s[k]))
            if k == "sub" and it[1].startswith("Name"):
                story.append(Spacer(1, 10))
        elif k == "li":
            story.append(Paragraph(it[1], s["li"], bulletText="\u2022"))
        elif k == "code":
            story.append(Preformatted(it[1], s["code"]))
        elif k == "fig":
            w, hh = Image.open(it[1]).size
            iw = W if w > 1000 else W * 0.95
            im = RLImage(str(it[1]), width=iw, height=iw * hh / w)
            story.append(KeepTogether(([held] if held else []) + [im, Paragraph(it[2], s["cap"])]))
            held = None

    def num(c, doc):
        c.saveState(); c.setFont("T", 10); c.drawCentredString(A4[0] / 2, 1.2 * cm, str(doc.page)); c.restoreState()

    SimpleDocTemplate(str(P / f"{NAME}.pdf"), pagesize=A4, leftMargin=2.5 * cm, rightMargin=2.5 * cm,
                      topMargin=2.2 * cm, bottomMargin=2 * cm, title="DevOps Mini Project",
                      author="2547116").build(story, onFirstPage=num, onLaterPages=num)


# ---------------- DOCX ------------------------------------------------------------------------------------------
def build_docx():
    import re
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Cm, Pt
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(2.5); sec.top_margin = Cm(2.2); sec.bottom_margin = Cm(2)
    n = doc.styles["Normal"]; n.font.name = "Times New Roman"; n.font.size = Pt(12)
    n.element.rPr.rFonts.set("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}eastAsia",
                             "Times New Roman")

    def para(text, size=12, bold=False, italic=False, align=None, indent=None, font=None, after=6):
        par = doc.add_paragraph()
        if align:
            par.alignment = align
        if indent:
            par.paragraph_format.left_indent = Cm(indent)
        par.paragraph_format.space_after = Pt(after)
        for part in re.split(r"(<b>.*?</b>)", text):
            if not part:
                continue
            r = par.add_run(re.sub(r"</?b>", "", part)); r.font.size = Pt(size)
            r.bold = bold or part.startswith("<b>"); r.italic = italic
            if font:
                r.font.name = font
        return par

    for it in C:
        k = it[0]
        if k == "title":
            para(it[1], 18, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
        elif k == "sub":
            para(it[1], 12.5, align=WD_ALIGN_PARAGRAPH.CENTER, after=10 if it[1].startswith("Name") else 2)
        elif k == "h":
            par = para(it[1], 14, bold=True, after=4); par.paragraph_format.space_before = Pt(12)
            par.paragraph_format.keep_with_next = True
        elif k == "p":
            para(it[1])
        elif k == "li":
            par = doc.add_paragraph(style="List Bullet"); r = par.add_run(it[1]); r.font.size = Pt(12)
        elif k == "code":
            para(it[1], 10, indent=0.6, font="Courier New", after=8)
        elif k == "fig":
            doc.add_picture(str(it[1]), width=Cm(16 if Image_w(it[1]) > 1000 else 15.5))
            doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
            para(it[2], 11, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, after=12)
    doc.core_properties.title = "DevOps Mini Project"; doc.core_properties.author = "2547116"
    doc.save(P / f"{NAME}.docx")


def Image_w(path):
    from PIL import Image
    return Image.open(path).size[0]


build_pdf()
build_docx()
print("written", NAME + ".pdf and .docx")
