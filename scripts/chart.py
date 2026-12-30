"""Render a local SVG from measured joint or shoe trajectories. Standard library only."""
from html import escape
from pathlib import Path
import json

root = Path(__file__).resolve().parents[1] / "docs"
data = json.loads((root / "sample.json").read_text())
walk = data["check"] == "mixamo-walk"
blue = "#137474"
orange = "#b24629"
navy = "#172f43"
muted = "#495e70"
main = "Walking biped" if walk else "Planted idle"
sub = "World motion in Blender units" if walk else "Displacement within a contact window, as a share of height"
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="516" viewBox="0 0 1024 516">',
       f'<title>{main} measurements</title>', '<rect width="1024" height="516" rx="20" fill="#f4f7f9"/>',
       '<g font-family="Helvetica,Arial,sans-serif">']


def label(x, y, text, size=16, fill=muted, anchor="start", weight=500):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
               f'text-anchor="{anchor}" fill="{fill}">{escape(text)}</text>')


def line(x, y, x2, y2, color, dash=""):
    style = f' stroke-dasharray="{dash}"' if dash else ""
    svg.append(f'<line x1="{x}" y1="{y}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="1.5"{style}/>')


def plot(top, title, report, curves, low, high, steps, limit=None):
    label(40, top, title, 19, navy, weight=700)
    d = report["samples"]
    x0, w, ht = 100, 865, 117
    def y(value):
        return top + 24 + ht * (high - value) / (high - low)
    def x(i):
        return x0 + w * i / (len(d) - 1)
    for v in steps:
        line(x0, y(v), x0+w, y(v), "#9dabb3" if v == 0 else "#d4dee4")
        label(86, y(v)+5, ("%g" % v)+("" if walk else "%"), 15, anchor="end")
    if limit:
        line(x0, y(limit), x0+w, y(limit), "#8f654b", "6 5")
        label(962, y(limit)-6, "1% limit", 13, "#844a2c", "end")
    for i in (0, (len(d)-1)//2, len(d)-1):
        label(x(i), top+166, f'Frame {d[i]["frame"]}', 15, anchor="middle")
    for name,color in curves:
        path,cmd = [],"M"
        for i, point in enumerate(d):
            if point[name] is None:
                cmd = "M"
                continue
            value = point[name]*(1 if walk else 100)
            path.append(f"{cmd}{x(i):.2f},{y(value):.2f}")
            cmd = "L"
        coords = " ".join(path)
        svg.append(f'<path d="{coords}" stroke="{color}" stroke-width="3" stroke-linejoin="round" fill="none"/>')


label(40, 42, main, 28, navy, weight=700)
label(40, 71, sub, 17)
if walk:
    plot(112, "Hip travel along X", data, [("hip_x",blue)], 0, 1.6, [0,.8,1.6])
    plot(318, "Left foot X minus right foot X", data, [("left_minus_right_foot_x",orange)], -.4, .4, [-.4,0,.4])
else:
    quiet = json.loads((root / "quiet.json").read_text())
    label(802, 45, "●  Left", 17, blue, weight=700)
    label(901, 45, "●  Right", 17, orange, weight=700)
    pairs = [("left",blue),("right",orange)]
    plot(112, "Original idle · 15.33 s", data, pairs, 0, 10, [0,5,10], 1)
    plot(318, "Local loop · 4 s · enlarged vertical scale", quiet, pairs, 0, .1, [0,.05,.1])
svg += ["</g>", "</svg>"]
(root / "motion.svg").write_text("\n".join(svg)+"\n")
