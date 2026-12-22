"""The same estimates from a standard library (statsmodels): one prediction model and column 1 of Table S6.
Writes out/second_check.txt."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "code"))
from common import OUT, read
import numpy as np
import pandas as pd
import statsmodels.api as sm

L = []
s9 = pd.read_csv(os.path.join(OUT, "table_s9.csv"))
o = read("out_of_sample_prediction.dta")
xs = ["ln_gdp_pc_t", "cycle2", "i_hlos_t", "pop1564_t", "uni_enr_t", "ict_development", "internet_use_t"]
d = o[o.isco08_2d == 31][["ai_exp_isco1d_t"] + xs].dropna().astype(float)
r = sm.OLS(d.ai_exp_isco1d_t, sm.add_constant(d[xs])).fit()
q = s9[s9.isco1d == 3].set_index("variable")
gap = max(abs(r.params[x] / q.b[x] - 1) for x in xs), max(abs(r.bse[x] / q.se[x] - 1) for x in xs)
L.append(f"Table S9, technicians: largest relative gap, coefficients {gap[0]:.1e}, errors {gap[1]:.1e}")
s6 = pd.read_csv(os.path.join(OUT, "table_s6.csv"))
q = s6[s6.col == 1].set_index("variable")
xs = [x for x in q.index if x != "_cons"]
m = read("main_dataset.dta", ["aioe_piaac", "weight_std", "cluster_var"] + xs)
m = m[m.cluster_var != ""].dropna()
X = sm.add_constant(m[xs].astype(float))
r = sm.WLS(m.aioe_piaac.astype(float), X, weights=m.weight_std.astype(float)).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(m.cluster_var)[0]})
gap = max(abs(r.params[x] / q.b[x] - 1) for x in xs), max(abs(r.bse[x] / q.se[x] - 1) for x in xs)
L.append(f"Table S6, column 1, {len(m)} workers: largest relative gap, coefficients {gap[0]:.1e}, clustered errors {gap[1]:.1e}")
open(os.path.join(OUT, "second_check.txt"), "w").write("\n".join(L) + "\n")
print("\n".join(L))
