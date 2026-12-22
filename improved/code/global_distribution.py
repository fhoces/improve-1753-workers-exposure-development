"""Translation of 3_global_AI_distribution.do: who holds the most and the least exposed jobs (Table 1 of the package,
Table 5 of the paper). Writes out/table1.csv."""
import os
from common import OUT, need, read
import numpy as np
import pandas as pd

e = read("global_employment.dta")
x = pd.read_csv(need(os.path.join(OUT, "exposures.csv"), "a result of exposures.py", "Run exposures.py first."), keep_default_na=False, na_values=[""])   # NA is Namibia
x = x[x.cycle2 == 1]
long = x.melt("country_code_3d", [c for c in x if c.startswith("ai_exp_")], value_name="ai_exposure")
long["isco"] = long.variable.str.split("_").str[-1].astype(float)
e = e.merge(long[["country_code_3d", "isco", "ai_exposure"]], on=["country_code_3d", "isco"], how="left", validate="m:1")
e["weight"] = np.floor(e.employment.where(e.ai_exposure.notna())).astype("float32")


def pctile(v, w, p):
    """Stata's _pctile with aweights: the first value whose running weight passes p percent of the total; the mean of
    two neighbours when the running weight equals it exactly."""
    o = np.argsort(v, kind="stable")
    v, c = np.asarray(v, float)[o], np.cumsum(np.asarray(w, float)[o])
    target = c[-1] * p / 100
    i = np.searchsorted(c, target, side="left")
    return (v[i] + v[i + 1]) / 2 if c[i] == target else v[i]


s = e[(e.country_group > 1) & (e.country_group < 6) & e.ai_exposure.notna() & (e.weight > 0)]
p25, p75 = (np.float32(pctile(s.ai_exposure, s.weight, p)) for p in (25, 75))
e = e[(e.country_group < 6) & e.ai_exposure.notna()].copy()
v = e.ai_exposure.astype("float32")
group = e.country_group.map({2: "low", 3: "middle", 4: "high", 5: "high"})   # group 1 (low income) has its own code


def shares(rows):
    t = e[rows].groupby(group[rows]).employment.sum()
    return (100 * t / t.sum()).reindex(["low", "middle", "high"])


t = pd.DataFrame({"most exposed": shares(v >= p75), "least exposed": shares(v <= p25),
                  "total employment": shares(v.notna())}).T
t.to_csv(os.path.join(OUT, "table1.csv"), float_format="%.6f")
has = e[e.employment.notna()]
print(t.round(1)); print("cut points", p25, p75, "countries", has.country_code_3d.nunique(),
                         "of them low income (group 1)", has[has.country_group == 1].country_code_3d.nunique())
