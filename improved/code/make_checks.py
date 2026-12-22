"""Compare our results with the authors' posted result files and with the numbers of the paper. Writes out/checks.txt."""
import os
import re
from common import AUTH, ISCO1, OUT, ROOT, need, read
import numpy as np
import pandas as pd

lines = []


def say(*a):
    s = " ".join(str(x) for x in a)
    lines.append(s); print(s)


def csv(name):
    need(os.path.join(OUT, name), "a result of an earlier step", "Run sh run_all.sh first.")
    return pd.read_csv(os.path.join(OUT, name), keep_default_na=False, na_values=[""])


def outreg(name):
    """An outreg2 text file as {(variable, column): (coefficient, stars, error)} plus observations and R-squared."""
    need(os.path.join(AUTH, name), "an authors' result file, to be put in inputs/authors_output/ (or EXPOSURE_AUTHORS)")
    raw = [l.rstrip("\r\n").split("\t") for l in open(os.path.join(AUTH, name), encoding="utf-8", errors="replace")]
    cells, foot = {}, {}
    for a, b in zip(raw, raw[1:] + [[""]]):
        if len(a) < 3 or not a[0] or a[0] in ("VARIABLES",):
            continue
        for j, v in enumerate(a[2:], 1):
            v = v.strip()
            if a[0] in ("Observations", "R-squared") and v:
                foot[a[0], j] = float(v.replace(",", ""))
            elif re.fullmatch(r"-?[\d.,]+\**", v):
                se = b[j + 1].strip(" ()") if len(b) > j + 1 else ""
                cells[a[0], j] = (float(v.strip("*").replace(",", "")), v.count("*"), float(se.replace(",", "")) if se else np.nan)
    return cells, foot


def same(ours, theirs, dec):
    return abs(ours - theirs) <= 0.5 * 10**-dec + 1e-6 * max(1, abs(theirs))


def compare(title, cells, foot, get, getfoot):
    nb = ns = nt = 0
    bad = []
    for (v, j), (b, st, se) in cells.items():
        t = get(v, j)
        if t is None:
            bad.append((v, j, "not in ours")); continue
        stars = 3 if t.p < .01 else 2 if t.p < .05 else 1 if t.p < .1 else 0
        ob, os_, ot = same(t.b, b, 3), same(t.se, se, 3), stars == st
        nb += ob; ns += os_; nt += ot
        if not (ob and os_ and ot):
            bad.append((v, j, f"ours {t.b:.4f} ({t.se:.4f}) {stars} stars", f"theirs {b} ({se}) {st} stars"))
    n = len(cells)
    nf = sum(same(getfoot(k, j), x, 3 if k == "R-squared" else 0) for (k, j), x in foot.items())
    gap = max((abs(get(v, j).b - b), v, j) for (v, j), (b, _, _) in cells.items() if get(v, j) is not None)
    say(f"{title}: coefficients {nb} of {n}, standard errors {ns} of {n}, stars {nt} of {n}, observations and R-squared {nf} of {len(foot)};"
        f" largest difference in a coefficient {gap[0]:.4f} ({gap[1]}, column {gap[2]})")
    for x in bad[:8]:
        say("   differs:", *x)
    if len(bad) > 8:
        say("   and", len(bad) - 8, "more")


NAMES = {"Constant": "_cons", "c.ln_gdp_pc_t#c.ln_gdp_pc_t": "ln_gdp_sq", "pv1": "lit4_pv10_3", "pv2": "lit4_pv10_4"}


def getter(frame, col, key, cols):
    ix = frame.set_index([col, "variable"])
    f = lambda v, j: ix.loc[(cols[j - 1], NAMES.get(v, v))] if (cols[j - 1], NAMES.get(v, v)) in ix.index else None
    first = frame.groupby(col, sort=False)[["n", "r2"]].first()
    return f, lambda k, j: first.loc[cols[j - 1], "n" if k == "Observations" else "r2"]


say("A. Against the authors' posted result files (the package's own version)")
s9 = csv("table_s9.csv")
compare("Table S9 (prediction models)", *outreg("Table_S9.txt"), *getter(s9, "isco1d", None, ISCO1))

ours = csv("exposures.csv").set_index(["country_code", "time"])
theirs = pd.read_stata(need(os.path.join(AUTH, "Lewandowski_et_al_2025_AI_exposures.dta"), "an authors' result file, to be put in inputs/authors_output/ (or EXPOSURE_AUTHORS)")).set_index(["country_code", "time"])
assert set(ours.index) == set(theirs.index)
ours = ours.loc[theirs.index]
for part in ("ai_exp_1d_", "ai_exp_2d_"):
    c = [x for x in theirs if x.startswith(part)]
    a, b = ours[c].to_numpy(float), theirs[c].to_numpy(float)
    pred = np.repeat((theirs["source_isco1d"] == "predicted").to_numpy()[:, None], len(c), 1)
    ok = np.isclose(a, b, atol=1e-5, rtol=0)
    both = np.isfinite(a) & np.isfinite(b)
    say(f"Exposure file, {part[7:9]} occupations: values equal within 0.00001: {(ok & both).sum()} of {np.isfinite(b).sum()}"
        f" (predicted countries {(ok & both & pred).sum()} of {(np.isfinite(b) & pred).sum()}); missing in the same cells: {(np.isfinite(a) == np.isfinite(b)).all()};"
        f" largest difference {np.nanmax(np.abs(a - b)):.2g}")
for c in ("source_isco1d", "source_isco2d"):
    say(f"Exposure file, column {c}: {(ours[c] == theirs[c]).sum()} of {len(theirs)}")

t1 = csv("table1.csv").set_index("Unnamed: 0")
x = pd.read_excel(need(os.path.join(AUTH, "Table_1.xlsx"), "an authors' result file, to be put in inputs/authors_output/ (or EXPOSURE_AUTHORS)"), index_col=0)
say(f"Table 1 (who holds the most and least exposed jobs): {sum(same(p, q, 1) for p, q in zip(t1.to_numpy().ravel(), x.to_numpy(float).ravel()))} of 9 at the printed digit")
say(t1.round(2).to_string())

s6 = csv("table_s6.csv")
compare("Table S6 (correlates of exposure)", *outreg("TableS6.txt"), *getter(s6, "col", None, [1, 2, 3, 4]))
s7 = csv("table_s7.csv").set_index("Unnamed: 0")
x = pd.read_excel(need(os.path.join(AUTH, "Table_S7_and_Figure_2.xlsx"), "an authors' result file, to be put in inputs/authors_output/ (or EXPOSURE_AUTHORS)"), sheet_name="Table S7").iloc[:, 1:]
x = x.set_index(x.columns[0])
e = [abs(s7.loc[r, c] - x.loc[r, c]) for r in x.index for c in x.columns]
say(f"Table S7 (variance shares): {sum(v < 0.005 for v in e)} of {len(e)} equal at two decimals, largest difference {max(e):.2g} points")

w = csv("question_weights.csv")
for survey, name, label in (("PIAAC", "Tables10_15.txt", "Tables S10 to S15"), ("STEP", "Tables_S16_S21.txt", "Tables S16 to S21")):
    f = w[w.survey == survey]
    compare(f"{label} (question weights, {survey})", *outreg(name), *getter(f, "ability", None, list(dict.fromkeys(f.ability))))
u = csv("us_occupations.csv")
r1, r2 = u.aioe_isco_2d.corr(u.aioe_piaac), u.human_beta_std.corr(u.aioe_piaac)
say(f"Correlation over {len(u)} United States occupations: with Felten et al. {r1:.4f} (do-file title: 91%), with Eloundou et al. {r2:.4f} (do-file title: 92%)")

m = read("main_dataset.dta", ["country_code", "cycle2", "isco1d", "aioe_piaac", "weight_std"])
m["a"] = m.aioe_piaac.astype(float) * m.weight_std
g = m[m.aioe_piaac.notna()].groupby(["country_code", "cycle2", "isco1d"])[["a", "weight_std"]].sum()
o = read("out_of_sample_prediction.dta")
o = o[(o.source == "survey") & (o.isco08_2d % 10 == 1)]
q = o.merge((g.a / g.weight_std).rename("v").reset_index(), left_on=["country_code", "cycle2", "isco08_1d"], right_on=["country_code", "cycle2", "isco1d"])
say(f"Link the package has no script for: survey exposures of country and occupation as weighted means of the worker file: {(abs(q.v - q.ai_exp_isco1d_t) < 1e-5).sum()} of {len(o)}"
    f" (not in the worker file: {len(o) - len(q)}, {sorted(set(zip(o.country_code, o.cycle2)) - set(zip(q.country_code, q.cycle2)))})")

say("")
say("B. Against the version of the paper that was scored (IBS Working Paper 02/2025, October 2026)")
p = pd.read_csv(os.path.join(ROOT, "inputs", "paper_numbers.csv"))
hit = 0
for _, r in p.iterrows():
    v = (t1.loc[r.row, r.column] if r.table == "Table 5" else s7.loc[r.column, r.row] if r.table == "Table 7"
         else r1 if "Felten" in r.column else r2)
    d = 100 * (v / r.value - 1)
    ok = abs(d) <= 4
    say(f"{r.table}, {r.row}, {r.column}: paper {r.value}, ours {v:.2f}, difference {d:+.1f} percent, {'within' if ok else 'NOT within'} 4 percent")
    hit += ok
say(f"within 4 percent: {hit} of {len(p)}; of Table 5: {sum(abs(t1.loc[r.row, r.column] / r.value - 1) <= .04 for _, r in p[p.table == 'Table 5'].iterrows())} of 9")

fig = os.path.join(OUT, "figure2_points.csv")
if os.path.exists(fig):
    f = pd.read_csv(fig)
    gdp = read("out_of_sample_prediction.dta").drop_duplicates(["country_code", "cycle2"])[["country_code", "cycle2", "ln_gdp_pc_t", "source", "flag"]]
    l = csv("exposures.csv").melt(["country_code", "cycle2"], [f"ai_exp_1d_{i}" for i in ISCO1], value_name="v").merge(gdp, on=["country_code", "cycle2"])
    l["isco1d"] = l.variable.str[-1].astype(int)
    l = l[l.v.notna() & (l.flag == 0)]
    us = l.country_code == "US"
    sets = {"survey1": l[(l.cycle2 == 0) & (l.source == "survey") & ~us], "survey2": l[(l.cycle2 == 1) & (l.source == "survey") & ~us],
            "US": l[us], "predicted": l[(l.cycle2 == 1) & (l.source == "predicted")]}
    for s, q in sets.items():
        pts = f[f.source == s]
        pair = []
        for i in ISCO1:
            a, b = pts[pts.isco1d == i], q[q.isco1d == i]
            for _, r in b.iterrows():
                dist = (a.ln_gdp - r.ln_gdp_pc_t).abs().sort_values()
                # paired only when one point, and one only, has this GDP per capita
                if len(dist) and dist.iloc[0] < .002 and (len(dist) < 2 or dist.iloc[1] > .004):
                    pair.append((r.v, a.exposure[dist.index[0]]))
        z = np.array(pair)
        d = np.abs(z[:, 0] - z[:, 1])
        say(f"Figure 2, {s}: {len(pts)} points drawn, {len(q)} values in the package, {len(z)} paired by GDP per capita: equal within 0.01: {(d < .01).sum()},"
            f" median difference {np.median(d):.3f}, largest {d.max():.3f}, correlation {np.corrcoef(z.T)[0, 1]:.3f}")
open(os.path.join(OUT, "checks.txt"), "w").write("\n".join(lines) + "\n")
