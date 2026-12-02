"""Plain black-and-white block diagram for the mini project report."""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1800, 900
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)
f = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 30)
fs = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 24)


def box(cx, cy, text, w=300, h=110):
    d.rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], outline="black", width=3)
    lines = text.split("\n")
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=f)
        d.text((cx - tw / 2, cy - 18 * len(lines) + i * 36), ln, font=f, fill="black")


def arrow(x1, y1, x2, y2, label="", lx=None, ly=None):
    d.line([x1, y1, x2, y2], fill="black", width=3)
    a = math.atan2(y2 - y1, x2 - x1)
    d.polygon([(x2, y2), (x2 - 18 * math.cos(a - 0.4), y2 - 18 * math.sin(a - 0.4)),
               (x2 - 18 * math.cos(a + 0.4), y2 - 18 * math.sin(a + 0.4))], fill="black")
    if label:
        tw = d.textlength(label, font=fs)
        x = lx if lx is not None else (x1 + x2) / 2 - tw / 2
        y = ly if ly is not None else (y1 + y2) / 2 - 32
        d.text((x, y), label, font=fs, fill="black")


# row 1: CI/CD
box(200, 130, "Developer\n(git push)"); box(620, 130, "Gitea\n(repository)"); box(1040, 130, "Jenkins\n(pipeline)")
box(1500, 130, "Image registry")
arrow(350, 130, 470, 130); arrow(770, 130, 890, 130, "webhook"); arrow(1190, 130, 1350, 130, "image")
# row 2: Kubernetes
box(620, 450, "Staging\n(Helm)"); box(1040, 450, "Production\nblue / green", w=320)
d.rectangle([420, 340, 1290, 560], outline="black", width=2)
d.text((440, 350), "Kubernetes cluster (kind)", font=fs, fill="black")
arrow(1000, 185, 700, 395, "deploy", lx=740, ly=250); arrow(1040, 185, 1040, 395, "release", lx=1055, ly=270)
# row 3: monitoring
box(1040, 760, "Prometheus"); box(620, 760, "Grafana\n(dashboard)"); box(1500, 760, "Alertmanager\n-> email")
arrow(1040, 505, 1040, 705, "metrics", lx=1055, ly=590); arrow(890, 760, 770, 760); arrow(1190, 760, 1350, 760, "alerts")

out = Path(__file__).with_name("diagram.png")
img.save(out)
print("written", out)
