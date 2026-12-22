"""Read the plotted points of Figure 2 of the paper (vector drawing, PDF page 14).
usage: python3 -I read_figure2.py <paper.pdf> <out.csv>
Every circle is a filled path of four curves, 3 points wide. Its centre is turned into (log GDP per capita, exposure)
with the axis tick marks of its own panel. The colour gives the source: first survey round, second round, prediction.
The two US diamonds of each panel are read by their red colours. Country names are drawn as shapes, not text, so a point
is identified later by its log GDP per capita.
"""
import os
import sys
import fitz
import numpy as np
import pandas as pd

ISCO = [[1, 2, 3, 4], [5, 7, 8, 9]]
YT = [-1.8, -1.4, -1.0, -0.6, -0.2, 0.2, 0.6, 1.0, 1.4]
XT = [8, 9, 10, 11, 12]


def colour(f):
    r, g, b = f
    if abs(r - .706) < .01 and g < .1: return "survey1"
    if abs(r - .824) < .01 and abs(g - .451) < .01: return "survey2"
    if abs(r - .749) < .01 and abs(g - .749) < .01: return "predicted"
    return None


if len(sys.argv) < 3 or not os.path.exists(sys.argv[1]):
    sys.exit("Missing the working paper PDF (not kept here): IBS Working Paper 02/2025, October 2026 version, address in "
             "section 2 of IMPROVEMENT-REPORT.md. Usage: python3 -I read_figure2.py <paper.pdf> <out.csv>")
page = fitz.open(sys.argv[1])[13]
D = page.get_drawings()
frames = sorted({tuple(round(v, 1) for v in d["rect"]) for d in D
                 if d["type"] == "s" and len(d["items"]) == 4 and 165 < d["rect"].width < 175 and d["rect"].height > 160},
                key=lambda r: (r[1] > 250, r[0]))
assert len(frames) == 8, frames
rows = []
for k, (x0, y0, x1, y1) in enumerate(frames):
    isco = ISCO[k // 4][k % 4]
    yt = sorted({round(d["rect"].y0, 3) for d in D if d["type"] == "s" and len(d["items"]) == 1
                 and d["rect"].height < .01 and 2 < d["rect"].width < 3 and abs(d["rect"].x1 - x0) < .6
                 and y0 - 1 < d["rect"].y0 < y1 + 1}, reverse=True)
    xt = sorted({round(d["rect"].x0, 3) for d in D if d["type"] == "s" and len(d["items"]) == 1
                 and d["rect"].width < .01 and 2 < d["rect"].height < 3 and abs(d["rect"].y0 - y1) < .6
                 and x0 - 1 < d["rect"].x0 < x1 + 1})
    assert len(yt) == 9 and len(xt) == 5, (isco, yt, xt)
    by, ay = np.polyfit(yt, YT, 1)
    bx, ax = np.polyfit(xt, XT, 1)
    for d in D:
        r = d["rect"]
        if d["type"] != "f" or not (x0 <= (r.x0 + r.x1) / 2 <= x1 and y0 <= (r.y0 + r.y1) / 2 <= y1):
            continue
        f = d["fill"]
        src = None
        if len(d["items"]) == 4 and 2.8 < r.width < 3.2 and 2.8 < r.height < 3.2:
            src = colour(f)
        elif f and f[0] > .95 and f[1] < .5 and 3.5 < r.width < 6 and abs(r.width - r.height) < .3:
            src = "US"
        if src:
            rows.append((isco, src, ax + bx * (r.x0 + r.x1) / 2, ay + by * (r.y0 + r.y1) / 2))
f = pd.DataFrame(rows, columns=["isco1d", "source", "ln_gdp", "exposure"])
f.round(4).to_csv(sys.argv[2], index=False)
print(f.groupby(["isco1d", "source"]).size().unstack())
