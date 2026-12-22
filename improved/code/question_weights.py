"""Translation of the estimates of 1_6_Figure_S1_Tables10_15.do and 1_7_Tables_S16_S21.do: how each survey answer weighs
on each O*NET ability (Tables S10 to S21 of the package, B1 to B12 of the paper), and the correlation between the
survey-based and the original exposure of United States occupations (Figure S1 of the package, Figure 1 of the paper).
Also a check that no do-file makes: the worker scores of main_dataset.dta computed from these weights.
Writes out/question_weights.csv, out/us_occupations.csv, out/worker_score_check.csv."""
import os
from common import OUT, ols, read
import numpy as np
import pandas as pd
from question_sets import PIAAC, STEP

DROP = set("controlprecision depthperception dynamicflexibility explosivestrength farvision fingerdexterity glaresensitivity "
           "grossbodyequilibrium manualdexterity multilimbcoordination nightvision peripheralvision ratecontrol reactiontime "
           "soundlocalization trunkstrength wristfingerspeed".split())
rows, beta, keep = [], {"PIAAC": {}, "STEP": {}}, None
for survey, name, sets in (("PIAAC", "raw_piaac_US.dta", PIAAC), ("STEP", "raw_step_US.dta", STEP)):
    d = read(name)
    d["onet_element"] = d.onet_element.replace("visualcolordiscrimination", "visualcolordis")
    el = sorted(set(d.onet_element) - DROP) if survey == "PIAAC" else sorted(d.onet_element[d.ability_sample == 1].unique())
    d["y_hat"] = np.nan
    for e in el:
        s = d[d.onet_element == e].copy()
        xs = []
        for q in sets[e]:
            for lev in sorted(s[q].dropna().unique()):
                if lev == 1:
                    continue                                    # ib1.: answer 1 is the base; no constant (nocons)
                c = f"{int(lev)}.{q}"
                s[c] = (s[q] == lev).astype(float).where(s[q].notna())
                xs.append(c)
        t, i = ols(s, "scalar", xs, constant=False)
        rows.append(t.assign(survey=survey, ability=e, n=i["n"], r2=i["r2"]))
        beta[survey][e] = t.b
        ok = s[xs].notna().all(axis=1)
        d.loc[s.index[ok], "y_hat"] = (s.loc[ok, xs] @ t.b).astype("float32")
    if survey == "PIAAC":
        keep = d[d.onet_element.isin(el)][["isco2d", "isco08_2d", "onet_element", "scalar", "y_hat"]]
    print(survey, len(el), "abilities")
w = pd.concat(rows).rename_axis("variable").reset_index()
w.to_csv(os.path.join(OUT, "question_weights.csv"), index=False)

score = read("_binary_all.dta").set_index("onet_element").onet_score.astype(float)
score = score.rename({"visualcolordiscrimination": "visualcolordis"})
u = keep.groupby(["isco08_2d", "onet_element"]).agg(scalar=("scalar", "first"), y_hat=("y_hat", "mean")).reset_index()
u["f"] = u.scalar * u.onet_element.map(score)
u["p"] = u.y_hat * u.onet_element.map(score)
u = u.groupby("isco08_2d")[["f", "p"]].sum().join(read("ability_base_isco_2d.dta").set_index("isco08_2d"), how="inner")
z = lambda v: (v - v.mean()) / v.std()
u["aioe_scores"], u["aioe_piaac"] = z(u.f / u.ability_base), z(u.p / u.ability_base)
u = u.join(read("AIOE_Felten_isco_2d.dta").set_index("isco08_2d").aioe_isco_2d, how="inner")
u = u.join(read("Eloundou_GPT_exposure_isco2d.dta").set_index("isco08_2d").human_beta_std)
u.to_csv(os.path.join(OUT, "us_occupations.csv"))
print("correlation with Felten et al.", round(u.aioe_isco_2d.corr(u.aioe_piaac), 4),
      " with Eloundou et al.", round(u.human_beta_std.corr(u.aioe_piaac), 4), "occupations", len(u))

# check beyond the do-files: worker scores from the weights
m = read("main_dataset.dta", ["country_code", "cycle2", "source", "aioe_piaac", "weight_std", "isco2d"] +
         sorted({q for v in PIAAC.values() for q in v}) + sorted({q for v in STEP.values() for q in v}))
out = []
base = read("ability_base_isco_2d.dta").set_index("isco08_2d").ability_base.astype(float)
for survey, sets in (("PIAAC", PIAAC), ("STEP", STEP)):
    tot = pd.Series(0.0, m.index)
    for e, b in beta[survey].items():
        for name, v in b.items():
            lev, q = name.split(".", 1)
            tot += v * score[e] * (m[q] == int(lev))
        tot = tot.where(m[sets[e]].notna().all(axis=1))
    tot = tot / m.isco2d.map(base)                               # eq. (2): divided by the occupation's total, as in 1_6
    m["raw_" + survey] = tot
    for (c, r), g in m[tot.notna() & m.aioe_piaac.notna()].groupby(["country_code", "cycle2"]):
        out.append((survey, c, r, len(g), g["raw_" + survey].corr(g.aioe_piaac.astype(float))))
o = pd.DataFrame(out, columns=["weights", "country_code", "cycle2", "n", "correlation"])
o.to_csv(os.path.join(OUT, "worker_score_check.csv"), index=False)
for s in ("PIAAC", "STEP"):
    q = o[o.weights == s]
    print(s, len(q), "country-rounds; correlation of our worker score with the posted one, by quartile:", q.correlation.quantile([0, .25, .5, .75, 1]).round(4).tolist())
