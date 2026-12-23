"""The same numbers computed again in Python, with no code shared with analysis.R.
   second(rows, **switches) returns {(item, group): (value, base)}. Plain Python; scipy for p-values only."""
import math, re
from scipy import stats
AGREE, DIS = {"Strongly agree", "Agree"}, {"Disagree", "Strongly disagree"}
SCALE = {"Strongly agree": 5, "Agree": 4, "Neither agree nor disagree": 3, "Disagree": 2, "Strongly disagree": 1}
NAMES = {"perc": "Perceptive", "dec": "Decision support", "gen": "Generative"}
PROF = ["NHS", "Schools", "Universities", "Social Care", "Emergency Services"]
def mean(x): return sum(x) / len(x) if x else None
def var(x): m = mean(x); return sum((a - m) ** 2 for a in x) / (len(x) - 1)
def age_bin(a):
    a = float(a)
    for top, l in ((30, "Under 30"), (35, "30-34"), (40, "35-39"), (45, "40-44"), (50, "45-49"), (60, "50-59")):
        if a < top: return l
    return "60 and over"
def second(rows, dk="middle", fig3="most_used", admin="relative", ttest="welch", t_on="share", years="left"):
    R = {}
    def year_bin(y):
        y = float(y); edges = ((5, "0-5"), (10, "5-10"), (20, "10-20"))
        for top, l in edges:
            if y < top or (years == "right" and y == top): return l
        return "20+"
    for r in rows:
        r["_u"] = {NAMES[k] for k in NAMES if r["use_" + k] == "Yes"}
        r["_g"] = "Generative" in r["_u"]
        r["_m"] = r["most_used"] or (next(iter(r["_u"])) if r["_u"] else "")
        r["_c"] = r["_g"] and bool(re.search("gpt", r["name_gen"], re.I))
        r["_s"] = r["gender"] if r["gender"] in ("Male", "Female") else "Other or not given"
        r["_a"], r["_y"] = age_bin(r["age"]), year_bin(r["years"])
        q = float(r["reduce_by"]) if r["can_reduce"] == "Yes" else 0; s = float(r["admin_share"])
        r["_w"] = max(s - q, 0) if admin == "points" else s * (100 - q) / 100
    N = len(rows); R["n", "all"] = (N, N)
    def share(item, group, test, who=lambda r: True):
        b = [r for r in rows if who(r)]; R[item, group] = (100 * sum(bool(test(r)) for r in b) / len(b) if b else None, len(b))
    for k, f in (("any", lambda r: r["_u"]), ("gen", lambda r: r["_g"]), ("dec", lambda r: NAMES["dec"] in r["_u"]), ("perc", lambda r: NAMES["perc"] in r["_u"])):
        R["n_use_" + k, "all"] = (sum(bool(f(r)) for r in rows), N); share("use_" + k, "all", f)
    for item, col in (("n_gender", "_s"), ("n_age", "_a"), ("n_profession", "profession"), ("n_country", "country"), ("n_years", "_y")):
        for v in {r[col] for r in rows}: R[item, v] = (sum(r[col] == v for r in rows), N)
    ys = [float(r["years"]) for r in rows]; R["years_mean", "all"], R["years_sd", "all"] = (mean(ys), N), (math.sqrt(var(ys)), N)
    for k in NAMES:
        share("aware_" + k, "all", lambda r: r["aware_" + k] == "Yes")
        for p in PROF:
            share("aware_" + k, p, lambda r: r["aware_" + k] == "Yes", lambda r: r["profession"] == p); share("use_" + k, p, lambda r: r["use_" + k] == "Yes", lambda r: r["profession"] == p)
    for g in ("Male", "Female"):
        share("use_gen", g, lambda r: r["_g"], lambda r: r["_s"] == g); share("chatgpt", g, lambda r: r["_c"], lambda r: r["_s"] == g)
    for a in ("Under 30", "60 and over"): share("use_gen", a, lambda r: r["_g"], lambda r: r["_a"] == a)
    share("daily_or_weekly", "GenAI users", lambda r: r["freq_gen"] in ("Daily", "Weekly"), lambda r: r["_g"])
    R["n_chatgpt", "all"] = (sum(r["_c"] for r in rows), N)
    for p in PROF: share("chatgpt", p, lambda r: r["_c"], lambda r: r["profession"] == p)
    def three(v, group, who):
        w = (lambda r: who(r) and r[v] != "I don't know") if dk == "drop" else who
        share(v + "_agree", group, lambda r: r[v] in AGREE, w); share(v + "_disagree", group, lambda r: r[v] in DIS, w)
        share(v + "_middle", group, lambda r: r[v] not in AGREE | DIS, w)
    for p in PROF: three("productivity", p, lambda r: r["_u"] and r["profession"] == p)
    for v in ("risks", "understand", "accountable"): three(v, "GenAI users", (lambda r: r["_m"] == "Generative") if fig3 == "most_used" else (lambda r: r["_g"]))
    for v in ("trust", "guidance"): three(v, "GenAI users", lambda r: r["_g"])
    for v in ("replace", "missing_out", "optimistic"):
        three(v, "all", lambda r: True); three(v, "GenAI users", lambda r: r["_g"]); three(v, "Not GenAI users", lambda r: not r["_g"])
    three("replace", "Universities", lambda r: r["profession"] == "Universities")
    inn = lambda r: admin != "yes_only" or r["can_reduce"] == "Yes"
    for p in PROF:
        b = [r for r in rows if inn(r) and r["profession"] == p]; now, w = mean([float(r["admin_share"]) for r in b]), mean([r["_w"] for r in b])
        R["admin_now", p], R["admin_with_ai", p], R["admin_change", p] = (now, len(b)), (w, len(b)), (w - now, len(b))
    for g, f in (("GenAI users", lambda r: r["_g"]), ("Not GenAI users", lambda r: not r["_g"])):
        share("can_reduce_yes", g, lambda r: r["can_reduce"] == "Yes", f)
        b = [r["_w"] - float(r["admin_share"]) for r in rows if inn(r) and f(r)]; R["admin_change", g] = (mean(b), len(b))
    def anova(item, col, keep=lambda r: True):
        G = {}
        for r in rows:
            if keep(r): G.setdefault(r[col], []).append(int(r["_c"]))
        f, p = stats.f_oneway(*G.values()); m = sum(map(len, G.values())); R["F_" + item, "all"], R["p_F_" + item, "all"] = (f, m), (p, m)
    def chi(item, col, keep=lambda r: True):
        G = {}
        for r in rows:
            if keep(r): G.setdefault(r[col], [0, 0])[int(r["_g"])] += 1
        c, p, _, _ = stats.chi2_contingency(list(G.values()), correction=False); m = sum(map(sum, G.values()))
        R["chi2_use_gen_" + item, "all"], R["p_chi2_use_gen_" + item, "all"] = (c, m), (p, m)
    mf = lambda r: r["_s"] != "Other or not given"
    anova("chatgpt_profession", "profession"); anova("chatgpt_gender", "_s", mf); anova("chatgpt_age", "_a"); anova("chatgpt_years", "_y")
    chi("profession", "profession"); chi("gender", "_s", mf); chi("age", "_a"); chi("years", "_y")
    for v in ("replace", "missing_out", "optimistic"):
        def y(r):
            if r[v] == "I don't know" and (t_on == "scale" or dk == "drop"): return None
            return int(r[v] in AGREE) if t_on == "share" else SCALE[r[v]]
        a = [y(r) for r in rows if r["_g"] and y(r) is not None]; b = [y(r) for r in rows if not r["_g"] and y(r) is not None]
        t, p = stats.ttest_ind(a, b, equal_var=ttest == "equal"); m = len(a) + len(b); R["t_" + v, "all"], R["p_t_" + v, "all"] = (t, m), (p, m)
    return R
