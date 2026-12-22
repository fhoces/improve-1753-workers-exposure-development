"""Translation of 2_out_of_sample_predictions.do: the prediction models (Table S9 of the package) and the exposure of
37 two-digit and 8 one-digit occupations in every country and round (the file behind Figure 1 of the package, Figure 2
of the paper). Drawing code not translated.
Writes out/table_s9.csv, out/models_2digit.csv, out/exposures.csv."""
import os
from common import ISCO1, OUT, ols, predict, read
import numpy as np
import pandas as pd

G, G2 = "ln_gdp_pc_t", "ln_gdp_sq"
MODELS = {   # do-file lines 11 to 18
    1: [G, G2, "cycle2", "internet_use_t", "tech_infra", "pop1564_t", "ict_import_t"],
    2: [G, "cycle2", "compulsory_edu_t", "elec_t", "uni_enr_t"],
    3: [G, "cycle2", "i_hlos_t", "pop1564_t", "uni_enr_t", "ict_development", "internet_use_t"],
    4: [G, "cycle2", "ict_import_t", "fdi_t", "i_amrt_t", "dri_score", "uni_enr_t"],
    5: [G, "cycle2", "tech_infra", "i_amrt_t", "gvcf_sh", "urbanisation_t", "pop1564_t"],
    7: [G, "cycle2", "elec_t", "internet_use_t", "urbanisation_t", "dri_score"],
    8: [G, G2, "cycle2", "internet_use_t", "gvcb_sh", "pop1564_t", "ict_development", "dri_score"],
    9: [G, "cycle2", "tech_infra", "i_amrt_t", "gvcf_sh", "pop1564_t", "urbanisation_t"],
}

d = read("out_of_sample_prediction.dta")
d[G2] = d[G].astype(float) ** 2
d["isco08_1d"] = d["isco08_1d"].astype(int)
occ = {o: f"occ_{o}" for o in sorted(d.isco08_2d.unique())}
for o, c in occ.items():
    d[c] = (d.isco08_2d == o).astype(float)

s9, m2 = [], []
d["exp1"] = np.nan
d["exp2"] = np.nan
for i in ISCO1:
    in1 = d.isco08_1d == i
    # one row per country and round: the first two-digit group of the occupation carries the one-digit mean
    t, info = ols(d[in1 & (d.isco08_2d == i * 10 + 1)], "ai_exp_isco1d_t", MODELS[i])
    s9.append(t.assign(isco1d=i, n=info["n"], r2=info["r2"]))
    hat = predict(d, t)
    d.loc[in1, "exp1"] = d.loc[in1, "ai_exp_isco1d_t"].fillna(hat[in1])      # predicted only where no survey value
    # the same model with two-digit occupation effects, first occupation as base
    fe = [occ[o] for o in occ if o // 10 == i][1:]
    t2, info2 = ols(d[in1], "ai_exp_isco2d_t", MODELS[i] + fe)
    m2.append(t2.assign(isco1d=i, n=info2["n"], r2=info2["r2"]))
    d.loc[in1, "exp2"] = d.loc[in1, "ai_exp_isco2d_t"].fillna(predict(d, t2)[in1])

pd.concat(s9).rename_axis("variable").reset_index().to_csv(os.path.join(OUT, "table_s9.csv"), index=False)
pd.concat(m2).rename_axis("variable").reset_index().to_csv(os.path.join(OUT, "models_2digit.csv"), index=False)

d["source_isco2d"] = d["source"]
d.loc[d.country_name.isin(["Austria", "Canada", "Estonia", "Finland", "Philippines"]) & (d.cycle2 == 0),
      "source_isco2d"] = "predicted"
key = ["country_code", "cycle2"]
info = d.groupby(key)[["country_name", "country_code_3d", "source", "source_isco2d", "flag"]].first()
two = d.pivot(index=key, columns="isco08_2d", values="exp2").add_prefix("ai_exp_2d_")
one = d[d.isco08_2d % 10 == 1].pivot(index=key, columns="isco08_1d", values="exp1").add_prefix("ai_exp_1d_")
w = info.join(one).join(two).reset_index()
w.insert(3, "time", np.where(w.cycle2 == 0, "2011-2018", "2022-2023"))
w = w.rename(columns={"source": "source_isco1d"})
w.to_csv(os.path.join(OUT, "exposures.csv"), index=False, float_format="%.7g")
print(len(w), "country-rounds,", w.country_code.nunique(), "countries")
