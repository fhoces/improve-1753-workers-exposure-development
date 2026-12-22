"""Translation of 1_microdata_regression_analysis.do, Tables S6 and S7 of the package (Tables 6 and 7 of the paper).
The pv add-on averages over the plausible values it finds; the posted data hold one (lit4_pv10), so each table is one
weighted regression. Writes out/table_s6.csv and out/table_s7.csv."""
import os
from common import OUT, ols, read
import numpy as np
import pandas as pd

SECT = [f"FE_sector_{i}" for i in range(1, 19)] + ["FE_sector_20"]
ICT = ["ti_computer_use_sc", "ti_computer_use_sc2"]
AGE = ["ageg10_1", "ageg10_2", "ageg10_4", "ageg10_5"]
LIT = ["lit4_pv10_1", "lit4_pv10_3", "lit4_pv10_4"]
GVC = ["demean_gvcefsh", "gvcefsh_demean_gdp_pc", "demean_gvcebsh", "gvcebsh_demean_gdp_pc"]
WBES = ["impute_firms_website", "impute_firms_foreign_tech", "impute_firms_certificate"]
OCC1 = [f"isco1d_{i}" for i in (1, 2, 3, 5, 7, 8, 9)]
CODES = [11, 12, 13, 14, 21, 22, 23, 24, 25, 26, 31, 32, 33, 34, 35, 41, 42, 43, 44, 51, 53, 54, 71, 72, 73, 74, 75,
         81, 82, 83, 91, 92, 93, 94, 95, 96]                    # 52, sales workers, is the base
OCC2 = [f"isco2d_{c}" for c in CODES]
DEV = {"demean_gdp_pc": "GDP per capita (log)", "ict_development": "ICT development index",
       "dri_score": "Digital Readiness Index", "i_ovrl_t": "Human Capital Index",
       "i_lays_t": "Learning adjusted years of schooling", "uni_enr_t": "Tertiary education enrolment rate",
       "urbanisation_t": "Urbanisation rate"}

m = read("main_dataset.dta")
m["cluster_var"] = m.cluster_var.where(m.cluster_var != "")
# the do-file calls isco2d_11-isco2d_51 and isco2d_53-isco2d_96; the posted file holds only four of these columns
new = pd.DataFrame({f"isco2d_{c}": (m.isco2d == c).astype(float).where(m.isco2d.notna()) for c in CODES})
for c in [c for c in new if c in m]:                             # ours equal theirs where they are posted
    assert (new[c].fillna(-1) == m[c].fillna(-1)).all()
m = pd.concat([m.drop(columns=[c for c in new if c in m]), new], axis=1).copy()

Y, W, C = "aioe_piaac", "weight_std", "cluster_var"
DEVG = "demean_gdp_pc"
SG = [f"{s}_{DEVG}" for s in SECT]
base = ICT + ["educ3_3", "educ3_1"] + LIT + ["female"] + AGE + GVC + WBES + [DEVG, "cycle2"] + SECT + SG
_, first = ols(m, Y, base + OCC2, W, C)
in2d = m.index.isin(first["index"])                              # sample_isco2d of the do-file

out = []
for col, (xs, rows) in enumerate([(base, m), (base + OCC1, m), (base + OCC1, m[in2d]), (base + OCC2, m[in2d])], 1):
    t, i = ols(rows, Y, xs, W, C)
    out.append(t.assign(col=col, n=i["n"], r2=i["r2"], clusters=i["clusters"]))
    print("S6 column", col, i["n"], round(i["r2"], 4), "omitted", i["omitted"])
pd.concat(out).rename_axis("variable").reset_index().to_csv(os.path.join(OUT, "table_s6.csv"), index=False)

res = {}
for dev, label in DEV.items():
    d = m.copy()
    if dev != DEVG:
        # su [iw=weight_std] runs over all workers with the indicator
        ok = d[dev].notna() & d[W].notna()
        dm = d[dev] - np.average(d.loc[ok, dev].astype(float), weights=d.loc[ok, W].astype(float))
        inter = {f"gvcefsh_{dev}": d.demean_gvcefsh * dm, f"gvcebsh_{dev}": d.demean_gvcebsh * dm}
        inter.update({f"{s}_{dev}": d[s] * dm for s in SECT})
        d = pd.concat([d, pd.DataFrame(inter)], axis=1)
    block = {"ICT intensity": ICT, "socio": AGE + ["female", "educ3_1", "educ3_3"], "Literacy": LIT, "wbes": WBES,
             "macro": ["demean_gvcefsh", "demean_gvcebsh", f"gvcefsh_{dev}", f"gvcebsh_{dev}"], "sector": SECT,
             "sector_dev": [f"{s}_{dev}" for s in SECT], "dev": [dev], "Occupational structure": OCC2, "Time trend": ["cycle2"]}
    xs = [x for b in block.values() for x in b]
    t, i = ols(d, Y, xs, W, C)
    # country-round means over sample_isco2d, each variable over its own non-missing rows (collapse with aweights)
    k = d[in2d]
    # collapse (mean) with several variables uses, for each variable, the rows where that variable is present
    g = [k.country_code, k.cycle2]
    mean = pd.DataFrame({v: (k[v].astype(float) * k[W]).groupby(g).sum() / k[W].where(k[v].notna()).groupby(g).sum()
                         for v in [Y] + xs})
    part = pd.DataFrame({b: mean[v] @ t.b[v] for b, v in block.items()}).dropna()
    y = mean.loc[part.index, Y]
    part["Human capital"] = part.socio + part.Literacy
    part["Firm characteristics"] = part.macro + part.sector + part.wbes
    part["Development indicators"] = part.sector_dev + part.dev
    share = {b: 100 * np.cov(part[b], y)[0, 1] / y.var() for b in
             ["ICT intensity", "Human capital", "Firm characteristics", "Occupational structure", "Development indicators", "Time trend"]}
    share["Explained variance"] = sum(share.values())
    share["Literacy (part of Human Capital)"] = 100 * np.cov(part.Literacy, y)[0, 1] / y.var()
    res[label] = share
    print("S7", label, i["n"], "country-rounds", len(part), "omitted", i["omitted"])
pd.DataFrame(res).to_csv(os.path.join(OUT, "table_s7.csv"))
print(pd.DataFrame(res).round(2).to_string())
