"""Check E: an observational (Level 2) check of the model's substitution mechanism in KLoSA, waves 5-9 (2014-2022).

Question: among older Koreans who need help with daily activities, do those currently using long-term care
insurance (LTCI) receive fewer hours of family care and more hours of formal care than people with similar
measured needs who do not? This is an association, not a causal effect: LTCI users are certified and selected.

Data: KLoSA public-use respondent files str05_e.dta ... str09_e.dta (Korea Employment Information Service).
Usage: python check_e.py <folder with strXX_e.dta files> <output folder>
"""
import sys, os
import numpy as np, pandas as pd
import statsmodels.formula.api as smf

D, OUT = sys.argv[1], sys.argv[2]
YEAR = {5: 2014, 6: 2016, 7: 2018, 8: 2020, 9: 2022}
WEEKS_PER_MONTH = 52 / 12
FAMILY = set(range(2, 51))          # spouse, parents, parents-in-law, children, siblings, in-laws, grandchildren, other relatives
FORMAL = {53, 54}                   # publicly provided helper (LTCI care worker), personally hired helper
NO_HELP = {56, 57}                  # no one helped / no one cared
ADL = [f"C2{i:02d}" for i in range(1, 9)]      # dressing ... toileting, grooming
IADL = [f"C2{i:02d}" for i in range(9, 15)]    # chores, meals, laundry, going out, transport, shopping
COG = ["C215", "C216", "C217"]                 # managing money, using the phone, taking medication

frames = []
for w, yr in YEAR.items():
    p = f"w0{w}"
    f = f"{D}/str0{w}_e.dta"
    with pd.io.stata.StataReader(f) as r:
        lab = r.variable_labels()
    want = (["pid", "ed"] + [p + c for c in ADL + IADL + COG]
            + [p + f"C2{a}_{k:02d}" for a in (18, 19, 20) for k in range(1, 6)]
            + [p + c for c in ["C318n", "C319n", "C320n", "C325n", "A002_age", "gender1", "marital", "hhinc", "chronic_m", "wgt_c"]])
    df = pd.read_stata(f, columns=[c for c in want if c in lab], convert_categoricals=False)
    df.columns = [c.replace(p, "") for c in df.columns]
    df["wave"], df["year"] = w, yr
    frames.append(df)
raw = pd.concat(frames, ignore_index=True)

# ---- need: 0 = no help needed, 1 = some help, 2 = help in every respect (codes 1, 3, 5) ----
score = lambda s: s.map({1: 0, 3: 1, 5: 2})
for c in ADL + IADL + COG:
    raw[c + "_s"] = score(raw[c])
raw["adl"] = raw[[c + "_s" for c in ADL]].sum(axis=1, min_count=len(ADL))
raw["iadl"] = raw[[c + "_s" for c in IADL]].sum(axis=1, min_count=len(IADL))
raw["cog"] = raw[[c + "_s" for c in COG]].sum(axis=1, min_count=len(COG))
raw["need"] = raw[["adl", "iadl", "cog"]].sum(axis=1, min_count=3)   # missing if any of the 17 items is unanswered
flow = [("respondents, waves 5-9", len(raw))]
s = raw[raw["need"] > 0].copy()          # needs help with at least one of the 17 activities
flow.append(("need help with at least one of 17 activities (all 17 items answered)", len(s)))

# ---- weekly care hours by helper type: days a month x hours a day / (52/12) ----
def hours(row, kinds):
    tot = 0.0
    for k in range(1, 6):
        rel, days, hrs = row.get(f"C218_{k:02d}"), row.get(f"C219_{k:02d}"), row.get(f"C220_{k:02d}")
        if pd.isna(rel) or rel not in kinds:
            continue
        if pd.isna(days) or pd.isna(hrs) or days < 0 or hrs < 0:
            return np.nan                 # a relevant helper with missing amounts: drop the observation
        tot += min(days, 31) * min(hrs, 24) / WEEKS_PER_MONTH
    return tot
s["helper_reported"] = s["C218_01"].notna()
s = s[s["helper_reported"]].copy()
flow.append(("report a helper or that no one helped", len(s)))
s["family_h"] = s.apply(lambda r: hours(r, FAMILY), axis=1)
s["formal_h"] = s.apply(lambda r: hours(r, FORMAL), axis=1)
s = s.dropna(subset=["family_h", "formal_h"])
flow.append(("days and hours reported for every family or formal helper", len(s)))

# ---- LTCI use and covariates ----
s["ltci"] = (s["C320n"] == 1).astype(int)                 # 'Yes, I am currently using it'; others 0
# C320n is asked only of people who applied for LTCI (C319n = 1); everyone else is a structural skip, coded 0 above
s["female"] = (s["gender1"] == 5).astype(int) if s["gender1"].max() > 2 else (s["gender1"] == 2).astype(int)
s["married"] = (s["marital"] == 1).astype(int)
s["age"] = pd.to_numeric(s["A002_age"], errors="coerce")
inc = pd.to_numeric(s["hhinc"], errors="coerce")
s["log_inc"] = np.log1p(inc.where(inc >= 0))
s["inc_missing"] = s["log_inc"].isna().astype(int)
s["log_inc"] = s["log_inc"].fillna(s["log_inc"].median())
# chronic_m: 1 = dementia, 3 = mild cognitive impairment, 5 = no (labels of the raw item Cadd_01); waves 7-9 only
s["dementia_dx"] = (s["chronic_m"] == 1).astype(float).where(s["wave"] >= 7)
s["mci_dx"] = (s["chronic_m"] == 3).astype(float).where(s["wave"] >= 7)
s = s.dropna(subset=["age", "adl", "iadl", "cog"]).reset_index(drop=True)
s["pid"] = s["pid"].astype(int)
flow.append(("age known (analysis sample)", len(s)))
q = s["need"].quantile([1 / 3, 2 / 3]).values
s["need_group"] = np.where(s["need"] <= q[0], "low", np.where(s["need"] <= q[1], "middle", "high"))
s["heavy"] = (s["need_group"] == "high").astype(int)

lines = []
P = lambda *a: lines.append(" ".join(str(x) for x in a))
P("Check E: KLoSA waves 5-9 (2014-2022), respondents needing help with at least one of 17 activities and reporting helpers")
P(f"observations: {len(s):,}; people: {s['pid'].nunique():,}; LTCI users: {int(s['ltci'].sum()):,} observations")
P("by wave:", s.groupby("year").agg(n=("pid", "size"), ltci=("ltci", "sum")).to_dict("index"))
P(f"need-score terciles cut at {q[0]:.0f} and {q[1]:.0f} (score 0-34: 17 activities x 0/1/2)")

desc = s.groupby(["need_group", "ltci"]).agg(n=("pid", "size"), family_h=("family_h", "mean"), formal_h=("formal_h", "mean"),
                                             need=("need", "mean")).round(1)
P("\nMean weekly hours by need tercile and LTCI use:\n" + desc.reindex(["low", "middle", "high"], level=0).to_string())

ctrl = "adl + iadl + cog + age + female + married + log_inc + inc_missing + C(year)"
res = {}
for y in ["family_h", "formal_h"]:
    m = smf.ols(f"{y} ~ ltci + {ctrl}", data=s).fit(cov_type="cluster", cov_kwds={"groups": s["pid"]})
    res[y] = m
    P(f"\n[{y}] LTCI use: {m.params['ltci']:+.1f} h/week (SE {m.bse['ltci']:.1f}, 95% CI {m.conf_int().loc['ltci', 0]:+.1f} to {m.conf_int().loc['ltci', 1]:+.1f}, p = {m.pvalues['ltci']:.3f}); n = {int(m.nobs)}")
m = smf.ols(f"family_h ~ ltci * heavy + {ctrl}", data=s).fit(cov_type="cluster", cov_kwds={"groups": s["pid"]})
res["inter"] = m
b, bi = m.params["ltci"], m.params["ltci:heavy"]
P(f"\n[family_h, by need] LTCI in low/middle need: {b:+.1f} (SE {m.bse['ltci']:.1f}); "
  f"extra in high need: {bi:+.1f} (SE {m.bse['ltci:heavy']:.1f}, p = {m.pvalues['ltci:heavy']:.3f}); "
  f"implied high-need association: {b + bi:+.1f}")
s7 = s[s["wave"] >= 7]
m7 = smf.ols(f"family_h ~ ltci + dementia_dx + mci_dx + {ctrl}", data=s7).fit(cov_type="cluster", cov_kwds={"groups": s7["pid"]})
res["dem"] = m7
P(f"\n[robustness, 2018-2022 with dementia and mild-cognitive-impairment diagnosis controls] LTCI use: {m7.params['ltci']:+.1f} h/week "
  f"(SE {m7.bse['ltci']:.1f}, p = {m7.pvalues['ltci']:.3f}); n = {int(m7.nobs)}")
mf = smf.ols(f"formal_h ~ ltci * heavy + {ctrl}", data=s).fit(cov_type="cluster", cov_kwds={"groups": s["pid"]})
res["inter_formal"] = mf
P(f"[formal_h, by need] low/middle: {mf.params['ltci']:+.1f} (SE {mf.bse['ltci']:.1f}); extra in high need: "
  f"{mf.params['ltci:heavy']:+.1f} (SE {mf.bse['ltci:heavy']:.1f}, p = {mf.pvalues['ltci:heavy']:.3f})")

cap99 = s["family_h"].quantile(0.99)
s["family_h_w"] = s["family_h"].clip(upper=cap99)
mw = smf.ols(f"family_h_w ~ ltci + {ctrl}", data=s).fit(cov_type="cluster", cov_kwds={"groups": s["pid"]})
P(f"[robustness, family hours capped at the 99th percentile ({cap99:.0f} h/week)] LTCI use: {mw.params['ltci']:+.1f} "
  f"(SE {mw.bse['ltci']:.1f}, p = {mw.pvalues['ltci']:.3f})")
P(f"share of observations with any family help: {(s['family_h'] > 0).mean():.1%}; with any formal help: {(s['formal_h'] > 0).mean():.1%}")
P(f"respondents reporting the cognitive support grade in this sample: {int((s['C325n'] == 6).sum())}")

P("\nSample construction:")
for k, v in flow: P(f"  {k}: {v:,}")
P(f"  household income missing (set to median, with a missing-income indicator): {int(s['inc_missing'].sum()):,}")
P("  no observations are weighted in the main results; a weighted check uses the KLoSA cross-sectional weight wgt_c")

# ---- weighted robustness ----
sw = s[s["wgt_c"] > 0]
mwt = smf.wls(f"family_h ~ ltci + {ctrl}", data=sw, weights=sw["wgt_c"]).fit(cov_type="cluster", cov_kwds={"groups": sw["pid"]})
res["weighted"] = mwt
P(f"[robustness, weighted by wgt_c] LTCI use: {mwt.params['ltci']:+.1f} (SE {mwt.bse['ltci']:.1f}, p = {mwt.pvalues['ltci']:.3f}); n = {int(mwt.nobs)}")

# ---- person fixed effects: people observed both using and not using LTCI ----
sw_ids = s.groupby("pid")["ltci"].agg(["min", "max"])
switchers = sw_ids[(sw_ids["min"] == 0) & (sw_ids["max"] == 1)].index
P(f"people observed both with and without LTCI use: {len(switchers):,} ({int(s['pid'].isin(switchers).sum()):,} observations)")
for y in ["family_h", "formal_h"]:
    mfe = smf.ols(f"{y} ~ ltci + adl + iadl + cog + married + log_inc + inc_missing + C(year) + C(pid)", data=s).fit(
        cov_type="cluster", cov_kwds={"groups": s["pid"]})
    res["fe_" + y] = mfe
    P(f"[person fixed effects, {y}] LTCI use: {mfe.params['ltci']:+.1f} (SE {mfe.bse['ltci']:.1f}, 95% CI "
      f"{mfe.conf_int().loc['ltci', 0]:+.1f} to {mfe.conf_int().loc['ltci', 1]:+.1f}, p = {mfe.pvalues['ltci']:.3f}); identified from {len(switchers)} switchers")

# ---- applicants-only comparison: users vs applicants not currently using LTCI ----
ap = s[s["C319n"] == 1]
P(f"\napplicants for LTCI (C319n = 1): {len(ap):,} observations; {int(ap['ltci'].sum()):,} using LTCI, "
  f"{int((ap['ltci'] == 0).sum()):,} not using; the other {len(s) - len(ap):,} observations never applied and were not asked about use")
for y in ["family_h", "formal_h"]:
    ma = smf.ols(f"{y} ~ ltci + {ctrl}", data=ap).fit(cov_type="cluster", cov_kwds={"groups": ap["pid"]})
    res["app_" + y] = ma
    P(f"[applicants only, {y}] LTCI use: {ma.params['ltci']:+.1f} (SE {ma.bse['ltci']:.1f}, 95% CI "
      f"{ma.conf_int().loc['ltci', 0]:+.1f} to {ma.conf_int().loc['ltci', 1]:+.1f}, p = {ma.pvalues['ltci']:.3f}); n = {int(ma.nobs)}")

# ---- regression table ----
spec = [("(1) Family care", "family_h", "OLS, all controls", "2014-22"),
        ("(2) Formal care", "formal_h", "OLS, all controls", "2014-22"),
        ("(3) Family care, by need", "inter", "OLS + LTCI x top-third need", "2014-22"),
        ("(4) Family care, diagnosis controls", "dem", "OLS + diagnosed dementia and MCI", "2018-22"),
        ("(5) Family care, weighted", "weighted", "WLS, cross-sectional weight", "2014-22"),
        ("(6) Family care, person FE", "fe_family_h", "Person + year fixed effects", "2014-22"),
        ("(7) Formal care, person FE", "fe_formal_h", "Person + year fixed effects", "2014-22"),
        ("(8) Family care, applicants only", "app_family_h", "OLS, LTCI applicants only", "2014-22"),
        ("(9) Formal care, applicants only", "app_formal_h", "OLS, LTCI applicants only", "2014-22")]
rows = []
for name, key, how, yrs in spec:
    m = res[key]
    ci = m.conf_int().loc["ltci"]
    row = dict(model=name, specification=how, years=yrs, ltci=round(m.params["ltci"], 1), se=round(m.bse["ltci"], 1),
               ci_low=round(ci[0], 1), ci_high=round(ci[1], 1), p=round(m.pvalues["ltci"], 3), n=int(m.nobs),
               people=int(s.loc[m.model.data.row_labels, "pid"].nunique()) if key not in ("dem",) else int(s7["pid"].nunique()))
    if key == "inter":
        row["ltci_x_high_need"] = round(m.params["ltci:heavy"], 1); row["se_x"] = round(m.bse["ltci:heavy"], 1); row["p_x"] = round(m.pvalues["ltci:heavy"], 3)
    rows.append(row)
tab = pd.DataFrame(rows)
P("\nRegression table (coefficient on current LTCI use, hours a week; SEs clustered by person):")
P(tab.to_string(index=False))

# ---- transitions behind the fixed-effects estimate ----
tr = s.sort_values(["pid", "wave"])[["pid", "wave", "ltci", "need", "family_h", "formal_h"]].copy()
tr["prev_ltci"] = tr.groupby("pid")["ltci"].shift()
tr["prev_need"] = tr.groupby("pid")["need"].shift()
tr["prev_wave"] = tr.groupby("pid")["wave"].shift()
ch = tr.dropna(subset=["prev_ltci"])
starts = ch[(ch.prev_ltci == 0) & (ch.ltci == 1)]
stops = ch[(ch.prev_ltci == 1) & (ch.ltci == 0)]
nchg = ch.assign(c=(ch.ltci != ch.prev_ltci)).groupby("pid")["c"].sum()
P("\nTransitions between consecutive observed waves (people with 2+ observations):")
P(f"  people with at least two observations: {tr.pid.value_counts().ge(2).sum():,}")
P(f"  start LTCI (not using -> using): {len(starts)} transitions by {starts.pid.nunique()} people")
P(f"  stop LTCI (using -> not using): {len(stops)} transitions by {stops.pid.nunique()} people")
P(f"  people whose status changes more than once: {int((nchg > 1).sum())}")
nostart = ch[(ch.prev_ltci == 0) & (ch.ltci == 0)]
P(f"  change in need score between waves: starters {(starts.need - starts.prev_need).mean():+.1f}, "
  f"stoppers {(stops.need - stops.prev_need).mean():+.1f}, people not using in either wave {(nostart.need - nostart.prev_need).mean():+.1f}")
prev_fam = tr.groupby("pid")["family_h"].shift()
prev_for = tr.groupby("pid")["formal_h"].shift()
P(f"  starters' mean weekly hours, observation before -> first observation using LTCI: family {prev_fam.loc[starts.index].mean():.1f} -> "
  f"{starts.family_h.mean():.1f}; formal {prev_for.loc[starts.index].mean():.1f} -> {starts.formal_h.mean():.1f}")

# ---- design-based check: weights plus clustering by enumeration district (KLoSA's sampling unit) ----
sd = s[(s["wgt_c"] > 0) & s["ed"].notna()].copy()
sd["ed"] = sd["ed"].astype(int)
mdes = smf.wls(f"family_h ~ ltci + {ctrl}", data=sd, weights=sd["wgt_c"]).fit(cov_type="cluster", cov_kwds={"groups": sd["ed"]})
mdesf = smf.wls(f"formal_h ~ ltci + {ctrl}", data=sd, weights=sd["wgt_c"]).fit(cov_type="cluster", cov_kwds={"groups": sd["ed"]})
P(f"\n[weighted, SEs clustered by enumeration district ({sd['ed'].nunique()} districts)] family: {mdes.params['ltci']:+.1f} "
  f"(SE {mdes.bse['ltci']:.1f}, 95% CI {mdes.conf_int().loc['ltci',0]:+.1f} to {mdes.conf_int().loc['ltci',1]:+.1f}, p = {mdes.pvalues['ltci']:.3f}); "
  f"formal: {mdesf.params['ltci']:+.1f} (SE {mdesf.bse['ltci']:.1f}, 95% CI {mdesf.conf_int().loc['ltci',0]:+.1f} to {mdesf.conf_int().loc['ltci',1]:+.1f}); n = {int(mdes.nobs)}, people {sd['pid'].nunique()}")
res["weighted_ed"] = mdes
P("  The public files give the enumeration district but no stratum identifier, so fully design-based inference (strata x PSUs) is not possible here.")

# ---- event time around the first observed start of LTCI ----
o = s.sort_values(["pid", "wave"]).copy()
o["k"] = o.groupby("pid").cumcount()
first = o[o["ltci"] == 1].groupby("pid")["k"].min()
prior0 = o.groupby("pid").apply(lambda g: g.loc[g["ltci"] == 1, "k"].min() > 0 if g["ltci"].any() else False)
starters_ids = [p_ for p_ in first.index if prior0.get(p_, False)]
ev = o[o["pid"].isin(starters_ids)].copy()
ev["t"] = ev["k"] - ev["pid"].map(first)
ev = ev[ev["t"].between(-2, 2)]
evt = ev.groupby("t").agg(n=("pid", "size"), using_ltci=("ltci", "mean"), need=("need", "mean"), adl=("adl", "mean"),
                          iadl=("iadl", "mean"), cog=("cog", "mean"), family_h=("family_h", "mean"), formal_h=("formal_h", "mean"),
                          age=("age", "mean"), married=("married", "mean")).round(2)
P(f"\nEvent time around the first observed start of LTCI ({len(starters_ids)} people observed without LTCI before starting; t = observations relative to the start):")
P(evt.to_string())
never = o.groupby("pid")["ltci"].max().eq(0)
nv = o[o["pid"].isin(never[never].index)].copy()
nv["d_need"] = nv.groupby("pid")["need"].diff(); nv["d_fam"] = nv.groupby("pid")["family_h"].diff(); nv["d_for"] = nv.groupby("pid")["formal_h"].diff()
P(f"comparison, people never observed using LTCI: mean change between consecutive observations: need {nv['d_need'].mean():+.2f}, "
  f"family {nv['d_fam'].mean():+.2f} h, formal {nv['d_for'].mean():+.2f} h (n = {int(nv['d_need'].notna().sum())} pairs)")
EVT = evt

# ---- balanced samples around the first start: the same people in every row ----
def balanced(ts, label):
    ids = ev.groupby("pid")["t"].apply(lambda x: set(ts) <= set(x))
    ids = ids[ids].index
    b = ev[ev["pid"].isin(ids) & ev["t"].isin(ts)]
    m = b.groupby("t")[["need", "adl", "iadl", "cog", "family_h", "formal_h"]].mean().round(2)
    P(f"\nBalanced sample, {label}: {len(ids)} people observed at t = {ts}")
    P(m.to_string())
    w = b.pivot_table(index="pid", columns="t", values=["need", "family_h", "formal_h"])
    for a, z in zip(ts[:-1], ts[1:]):
        for v in ["need", "family_h", "formal_h"]:
            d = (w[(v, z)] - w[(v, a)]).dropna()
            se = d.std(ddof=1) / np.sqrt(len(d))
            P(f"  change {v} from t={a} to t={z}: {d.mean():+.2f} (SE {se:.2f}, 95% CI {d.mean() - 1.96 * se:+.2f} to {d.mean() + 1.96 * se:+.2f}), n = {len(d)}")
    return m
BAL1 = balanced([-2, -1, 0], "two before to the start")
BAL2 = balanced([-1, 0, 1], "one before to one after")

os.makedirs(OUT, exist_ok=True)

open(f"{OUT}/check_e_results.txt", "x").write("\n".join(lines) + "\n")
desc.to_csv(f"{OUT}/check_e_means.csv")
tab.to_csv(f"{OUT}/check_e_table.csv", index=False)
EVT.to_csv(f"{OUT}/check_e_event_time.csv")
BAL1.to_csv(f"{OUT}/check_e_balanced_pre.csv")
BAL2.to_csv(f"{OUT}/check_e_balanced_post.csv")
print("\n".join(lines))


# =====================================================================================================
# AUDIT SECTION. Everything above is check_e.py unchanged; its six output files are written exactly as by check_e.py.
# This section adds robustness and coding checks and writes them to audit.txt in the same output folder.
# Like the files above, audit.txt is opened in exclusive-create mode, so an existing file is never overwritten.
# =====================================================================================================
import pyreadstat
A = []
Q = lambda *a: A.append(" ".join(str(x) for x in a))
fit = lambda f, d: smf.ols(f, data=d).fit(cov_type="cluster", cov_kwds={"groups": d["pid"]})
def row(lbl, m, v="ltci"):
    lo, hi = m.conf_int().loc[v]
    return f"{lbl}: {m.params[v]:+.2f} (SE {m.bse[v]:.2f}, 95% CI {lo:+.1f} to {hi:+.1f}, p = {m.pvalues[v]:.3f}); n = {int(m.nobs)}"

Q(row("Main family-care estimate (reproduced)", fit(f"family_h ~ ltci + {ctrl}", s)))

# 1. LTCI question skip pattern: awareness (C318n) -> applied (C319n) -> current use (C320n, asked of applicants only)
sk = s.copy()   # C318n (aware) and C319n (applied) are loaded by check_e.py
sk["group"] = np.select([sk["C320n"] == 1, sk["C319n"] == 1, sk["C318n"] == 1],
                        ["using LTCI", "applied, not using", "aware, never applied"], "not aware of LTCI")
Q("\n[1] LTCI question: blanks are structural survey skips (asked only of applicants), not item non-response")
Q("C320n answers in the analysis sample (NaN = not asked):", sk["C320n"].value_counts(dropna=False).sort_index().to_dict())
Q("Mean weekly hours and need by group:\n" + sk.groupby("group").agg(n=("pid", "size"), family_h=("family_h", "mean"),
  formal_h=("formal_h", "mean"), need=("need", "mean")).round(1).to_string())
ap = sk[sk["C319n"] == 1]
Q(row("Applicants-only comparison, family care", fit(f"family_h ~ ltci + {ctrl}", ap)))
Q(row("Applicants-only comparison, formal care", fit(f"formal_h ~ ltci + {ctrl}", ap)))

# 2. Dementia-diagnosis control: what code 3 means, and four treatments of it
dx = []
for w in (7, 8, 9):
    p = f"w0{w}"
    d, meta = pyreadstat.read_dta(f"{D}/str0{w}_e.dta", usecols=["pid", p + "Cadd_01"])
    if w == 9: Q("\n[2] Labels of the raw dementia-diagnosis item Cadd_01:", meta.value_labels.get(meta.variable_to_label.get(p + "Cadd_01"), {}))
    d.columns = ["pid", "Cadd_01"]; d["wave"] = w; dx.append(d)
dx = pd.concat(dx); dx["pid"] = dx["pid"].astype(int)
t = s7.merge(dx, on=["pid", "wave"], how="left")
Q("chronic_m by Cadd_01 (waves 7-9; -99 = not asked this wave):\n" + pd.crosstab(t["chronic_m"], t["Cadd_01"].fillna(-99)).to_string())
f = f"family_h ~ ltci + dementia_dx + {ctrl}"
a = s7.copy(); a["dementia_dx"] = a["chronic_m"].isin([1, 3]).astype(float)
b = s7.copy(); b["dementia_dx"] = (b["chronic_m"] == 1).astype(float)
c = s7[s7["chronic_m"].isin([1, 5])].copy(); c["dementia_dx"] = (c["chronic_m"] == 1).astype(float)
Q(row("Code 3 counted as dementia (original script)", fit(f, a)))
Q(row("Code 3 counted as no diagnosis", fit(f, b)))
Q(row("Code 3 excluded", fit(f, c)))
Q(row("Separate dementia and mild-cognitive-impairment controls (check_e.py)", res["dem"]))
Q(row("No diagnosis control, same 2018-22 sample", fit(f"family_h ~ ltci + {ctrl}", s7)))

# 3. Helper codes outside family (2-50) and formal (53, 54)
rel = pd.concat([s[f"C218_{k:02d}"] for k in range(1, 6)])
Q("\n[3] Helper relationship codes not counted as family or formal care:",
  rel[~rel.isin(list(FAMILY) + list(FORMAL) + list(NO_HELP))].value_counts().to_dict(),
  "(52 voluntary worker, 55 others, -9 don't know)")
s3 = s.copy(); s3["formal_h"] = s3.apply(lambda r: hours(r, FORMAL | {52, 55}), axis=1); s3 = s3.dropna(subset=["formal_h"])
Q(row("Voluntary workers and 'others' counted as formal care, formal", fit(f"formal_h ~ ltci + {ctrl}", s3)))
neg = pd.concat([s[f"C218_{k:02d}"] == -9 for k in range(1, 6)], axis=1).any(axis=1)
Q(f"Observations with a helper whose relationship is 'don't know' (-9): {int(neg.sum())}; that helper's hours are not counted")
Q(row("Excluding those observations, family care", fit(f"family_h ~ ltci + {ctrl}", s[~neg])))
Q(row("Excluding those observations, formal care", fit(f"formal_h ~ ltci + {ctrl}", s[~neg])))

# 4. Other checks
Q("\n[4] Rows in the analysis sample with any of the 17 need items unanswered:", int(s[["adl", "iadl", "cog"]].isna().any(axis=1).sum()))
Q("Helper entries with days > 31 or hours > 24 (would be capped):",
  int(sum(((s[f"C219_{k:02d}"] > 31) | (s[f"C220_{k:02d}"] > 24)).sum() for k in range(1, 6))))
cg = s[(s["C325n"] == 6) & (s["ltci"] == 1)]
Q(f"Cognitive support grade among LTCI users: {len(cg)} respondent-wave observations of {cg['pid'].nunique()} people")

open(os.path.join(OUT, "audit.txt"), "x").write("\n".join(A) + "\n")
print("\n".join(A))
