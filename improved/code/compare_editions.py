"""Which public edition of the paper does the authors' package belong to? Compares the package's result files, and our
results, with the tables and the drawn exposures of each edition. Writes out/editions.txt.
usage: python3 -I compare_editions.py <folder with the edition PDFs>   (addresses: section 2 of IMPROVEMENT-REPORT.md)
"""
import os
import re
import sys
import fitz
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("EXPOSURE_DATA", os.path.join(ROOT, "inputs", "data"))
AUTH = os.environ.get("EXPOSURE_AUTHORS", os.path.join(ROOT, "inputs", "authors_output"))
OUT = os.environ.get("EXPOSURE_OUT", os.path.join(ROOT, "out"))
# file, label, shares of the most exposed, least exposed and all jobs by country group (two high-income tiers summed), table
EDITIONS = [
    ("ibs_wp_jun2025.pdf", "IBS, June 2025", [5.2, 52.3, 42.4, 53.3, 34.7, 12.0, 40.2, 34.0, 25.9]),
    ("ibs_wp_oct2025.pdf", "IBS, October 2025", [16.7, 24.2, 59.1, 61.8, 26.2, 11.9, 40.2, 34.0, 25.9]),
    ("iza_dp18235.pdf", "IZA DP 18235, October 2025", [16.7, 24.2, 59.1, 61.8, 26.2, 11.9, 40.2, 34.0, 25.9]),
    ("adb.pdf", "ADB WP 836, January 2026", [16.7, 24.2, 59.1, 61.8, 26.2, 11.9, 40.2, 34.0, 25.9]),
    ("ibs_wp_now.pdf", "IBS, October 2026 (scored)", [26.3, 23.7, 50.0, 65.6, 28.4, 6.0, 41.5, 34.0, 24.5]),
]
# decomposition of the variance between countries: one line per block, one number per development measure
BLOCKS = ["ICT intensity", "Human capital", "Firm characteristics", "Occupational structure", "Development indicators",
          "Time trend", "Explained variance"]
OCT25 = """41.0 44.5 36.9 24.0 25.4 36.0 33.9  16.6 17.1 16.9 16.6 16.6 17.1 17.0  3.2 2.1 2.7 5.3 5.6 4.9 4.8
           19.5 19.4 19.2 19.2 19.2 19.4 19.2  0.8 -4.4 2.8 15.8 13.5 1.2 3.7  3.4 4.4 5.2 4.7 4.9 4.1 4.9
           84.5 83.0 83.8 85.7 85.2 82.6 83.5"""
VARIANCE = {   # Table 6 of the versions of 2025, Table 5 of the ADB version, Table 7 of the version scored (six measures)
    "IBS, June 2025": """45.0 52.6 41.4 33.8 35.5 43.1 41.8  10.6 11.0 10.6 10.6 10.6 10.8 10.7  3.9 2.9 3.3 5.1 5.3 5.3 5.1
           12.3 12.2 12.1 12.1 12.1 12.2 12.1  3.3 -5.8 5.9 13.1 10.6 1.7 3.2  8.1 8.8 10.4 9.4 9.5 8.9 9.7
           83.3 81.7 83.7 84.2 83.6 82.0 82.7""",
    "IBS, October 2025": OCT25, "IZA DP 18235, October 2025": OCT25, "ADB WP 836, January 2026": OCT25,
    "IBS, October 2026 (scored)": """40.8 50.3 38.6 29.4 30.3 35.7  15.6 16.0 15.6 15.4 15.4 15.6  1.5 -0.1 0.8 0.9 2.0 3.2
           21.7 21.6 21.6 21.6 21.6 21.7  1.7 -8.5 2.1 13.0 11.1 3.6  6.3 6.7 7.9 7.7 7.7 7.2
           87.5 85.9 86.5 88.1 88.2 87.0"""}
ISCO = [1, 2, 3, 4, 5, 7, 8, 9]
if len(sys.argv) < 2 or not all(os.path.exists(os.path.join(sys.argv[1], f[0])) for f in EDITIONS):
    sys.exit("Missing the five versions of the paper (not kept here): give the folder that holds " + ", ".join(f[0] for f in EDITIONS)
             + ". The addresses are in section 2 of IMPROVEMENT-REPORT.md.")
for f in ("Tables10_15.txt", "Tables_S16_S21.txt", "Table_S9.txt", "TableS6.txt"):
    if not os.path.exists(os.path.join(AUTH, f)):
        sys.exit(f"Missing {os.path.join(AUTH, f)}: an authors' result file (inputs/authors_output/, see inputs/SOURCES.tsv).")
for f in ("table1.csv", "table_s7.csv", "exposures.csv"):
    if not os.path.exists(os.path.join(OUT, f)):
        sys.exit(f"Missing {os.path.join(OUT, f)}: run sh run_all.sh first.")
lines = []


def say(s):
    lines.append(s); print(s)


def numbers(s):
    return re.findall(r"\(?-?\d+\.\d+\)?\**", s.replace("\u2013", "-").replace("\u2212", "-"))


def rows(name, width):
    """Rows of two or more numbers of a result file, cut into the blocks of columns the papers print."""
    for l in open(os.path.join(AUTH, name), encoding="utf-8", errors="replace"):
        c = l.rstrip("\r\n").split("\t")[2:]
        for b in range(0, len(c), width):
            q = [x for x in c[b:b + width] if numbers(x)]
            if len(q) > 1:
                yield " " + " ".join(q) + " "


ours = pd.read_csv(os.path.join(OUT, "table1.csv"), index_col=0).to_numpy().ravel()
s7 = pd.read_csv(os.path.join(OUT, "table_s7.csv"), index_col=0).loc[BLOCKS]
for file, label, shares in EDITIONS:
    d = fitz.open(os.path.join(sys.argv[1], file))
    text = " " + " ".join(numbers(" ".join(p.get_text() for p in d))) + " "
    say(label)
    near = [abs(a / b - 1) <= .04 for a, b in zip(ours, shares)]
    say(f"  shares of the most exposed, least exposed and all jobs: {sum(near)} of 9 within 4 percent")
    v = np.array(VARIANCE[label].split(), float).reshape(7, -1)
    say(f"  variance shares: {(abs(s7.to_numpy()[:, :v.shape[1]] / v - 1) <= .04).sum()} of {v.size} within 4 percent")
    if file == "adb.pdf":
        say("  (this file has no appendix: question weights and prediction models are not printed in it)")
    for name, width, what in (("Tables10_15.txt", 6, "question weights, PIAAC"), ("Tables_S16_S21.txt", 6, "question weights, STEP"),
                              ("Table_S9.txt", 40, "prediction models"), ("TableS6.txt", 40, "correlates of exposure")):
        r = list(rows(name, width))
        say(f"  {what} (package file {name}): {sum(q in text for q in r)} of {len(r)} rows of two or more numbers are printed in the same order")


def colour(f):
    r, g, b = f
    if abs(r - .706) < .01 and g < .1: return "survey1"
    if abs(r - .824) < .01 and abs(g - .451) < .01: return "survey2"
    if abs(r - .749) < .01 and abs(g - .749) < .01: return "predicted"


def figure7(pdf, first):
    """Points of the right-hand panels of Figure 7 of the October 2025 edition, on two pages."""
    d, out = fitz.open(pdf), []
    for page, iscos in ((first - 1, ISCO[:4]), (first, ISCO[4:])):
        D = d[page].get_drawings()
        tick = [x["rect"] for x in D if x["type"] == "s" and len(x["items"]) == 1 and .75 < x["color"][0] < .85]
        yt = [(r.x1, r.y0) for r in tick if r.height < .01 and 1.5 < r.width < 3]
        xt = [(r.x0, r.y0) for r in tick if r.width < .01 and 1.5 < r.height < 3]
        a0 = sorted({round(a) for a, _ in yt})
        axes = [a for i, a in enumerate(a0) if i == 0 or a - a0[i - 1] > 3]
        half = (min(y for _, y in yt) + max(y for _, y in yt)) / 2
        for k, isco in enumerate(iscos):
            a, low = axes[2 * (k % 2) + 1], k > 1
            ys = sorted({round(y, 1): y for q, y in yt if abs(q - a) < 1 and (y > half) == low}.values(), reverse=True)
            xs = sorted({round(x, 1): x for x, y in xt if a - 1 < x < a + 168 and (y > half) == low}.values())
            assert len(ys) == 9 and len(xs) == 5
            by, ay = np.polyfit(ys, [-1.8, -1.4, -1, -.6, -.2, .2, .6, 1, 1.4], 1)
            bx, ax = np.polyfit(xs, [8, 9, 10, 11, 12], 1)
            for x in D:
                r = x["rect"]; cx, cy = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
                if x["type"] == "f" and len(x["items"]) == 4 and 2 < r.width < 4 and a <= cx <= a + 168 and ys[-1] - 5 <= cy <= ys[0] + 5:
                    out.append((isco, colour(x["fill"]), ax + bx * cx, ay + by * cy))
    return pd.DataFrame(out, columns=["isco1d", "source", "ln_gdp", "exposure"])


say("Exposures drawn in Figure 7 of the October 2025 edition (IZA, PDF pages 24 and 25) against the package's exposure file")
f = figure7(os.path.join(sys.argv[1], "iza_dp18235.pdf"), 24)
e = pd.read_csv(os.path.join(OUT, "exposures.csv"), keep_default_na=False, na_values=[""])
g = pd.read_stata(os.path.join(DATA, "out_of_sample_prediction.dta"), convert_categoricals=False)
g = g.drop_duplicates(["country_code", "cycle2"])[["country_code", "cycle2", "ln_gdp_pc_t", "source"]]
l = e.melt(["country_code", "cycle2", "flag"], [f"ai_exp_1d_{i}" for i in ISCO], value_name="v").merge(g, on=["country_code", "cycle2"])
l["isco1d"] = l.variable.str[-1].astype(int)
l = l[l.v.notna() & (l.flag == 0) & (l.country_code != "US")]
for s, q in (("survey1", l[(l.cycle2 == 0) & (l.source == "survey")]), ("survey2", l[(l.cycle2 == 1) & (l.source == "survey")]),
             ("predicted", l[(l.cycle2 == 1) & (l.source == "predicted")])):
    p = f[f.source == s]
    z = []
    for r in q.itertuples():
        a = p[p.isco1d == r.isco1d]
        dist = (a.ln_gdp - r.ln_gdp_pc_t).abs().sort_values()
        if dist.iloc[0] < .004 and dist.iloc[1] > .008:           # one point, and one only, has this GDP per capita
            z.append((r.v, a.exposure[dist.index[0]]))
    z = np.array(z); gap = np.abs(z[:, 0] - z[:, 1])
    say(f"  {s}: {len(p)} points drawn, {len(q)} values in the package, {len(z)} paired by GDP per capita: equal within 0.01: {(gap < .01).sum()},"
        f" median difference {np.median(gap):.3f}, correlation {np.corrcoef(z.T)[0, 1]:.3f}")
open(os.path.join(OUT, "editions.txt"), "w").write("\n".join(lines) + "\n")
