"""Checks of the paper's printed numbers against each other. No survey answers are used.

  python3 code/printed_checks.py        writes out/checks_printed.txt

The t tests of the text and the overall share of people aware of the use of AI are not checked: the result would depend on
details the paper does not give.

Shares are turned back to whole people: every whole number that gives the printed share when rounded.
"""
import csv, itertools, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = list(csv.DictReader(open(os.path.join(ROOT, "inputs", "printed_targets.csv"))))
P = {(r["item"], r["group"]): (float(r["printed"]), int(r["decimals"])) for r in T}
N = 938
PROF = ["NHS", "Schools", "Universities", "Social Care", "Emergency Services"]
n = {p: int(P["n_profession", p][0]) for p in PROF}
out = []
def say(s): out.append(s); print(s)
def fits(k, base, value, dec):               # half a unit of the last printed digit, either rounding rule at the edge
    return abs(100 * k / base - value) <= 0.5 * 10 ** -dec + 1e-9
def people(base, value, dec): return [k for k in range(base + 1) if fits(k, base, value, dec)]
def F(counts, sizes):                        # one-way ANOVA with equal variances on a 0 or 1 variable
    tot, m = sum(counts), sum(sizes); g = tot / m
    between = sum(s * (k / s - g) ** 2 for k, s in zip(counts, sizes))
    within = sum(k * (1 - k / s) for k, s in zip(counts, sizes))
    return (between / (len(sizes) - 1)) / (within / (m - len(sizes)))

say("1. Table 1: shares from counts, base 938")
SHARES = {"n_use_any all": 32.62, "n_use_gen all": 22.28, "n_use_dec all": 9.81, "n_use_perc all": 8.53, "n_gender Female": 67.59,
 "n_age Under 30": 19.19, "n_age 30-34": 18.55, "n_age 35-39": 17.59, "n_age 40-44": 13.75, "n_age 45-49": 8.64, "n_age 50-59": 16.1,
 "n_age 60 and over": 6.18, "n_profession NHS": 24.31, "n_profession Schools": 23.45, "n_profession Universities": 19.94,
 "n_profession Social Care": 17.06, "n_profession Emergency Services": 15.25, "n_country England": 84.01, "n_country Scotland": 9.06,
 "n_country Northern Ireland": 2.35, "n_country Wales": 4.58, "n_years 0-5": 27.93, "n_years 5-10": 25.05, "n_years 10-20": 27.93,
 "n_years 20+": 19.08}
bad = [k for k, v in SHARES.items() if not fits(P[tuple(k.split(" ", 1))][0], N, v, 2)]
say(f"   {len(SHARES) - len(bad)} of {len(SHARES)} agree. {'Differ: ' + ', '.join(bad) if bad else 'passed'}")
for g in ("n_profession", "n_age", "n_country", "n_years"):
    s = sum(v[0] for k, v in P.items() if k[0] == g); say(f"   {g[2:]} groups add to {s:.0f}: {'passed' if s == N else 'differs'}")

say("2. Users by profession, turned to whole people")
for item, total in (("use_gen", 209), ("use_dec", 92), ("use_perc", 80)):
    c = {p: people(n[p], *P[item, p]) for p in PROF}
    lo, hi = sum(min(v) for v in c.values()), sum(max(v) for v in c.values())
    say(f"   {item}: between {lo} and {hi}, printed total {total}: {'passed' if lo <= total <= hi else 'differs'}   {({p: (min(v), max(v)) for p, v in c.items()})}")

say("3. ChatGPT by profession")
c = {p: people(n[p], *P["chatgpt", p]) for p in PROF}
say(f"   whole people: {c}")
none = [p for p in PROF if not c[p]]
if none:
    for p in none:
        k = round(P["chatgpt", p][0] / 100 * n[p]); say(f"   {p}: nearest whole count used, {k} of {n[p]} = {100*k/n[p]:.2f} (printed {P['chatgpt', p][0]})")
        c[p] = [k]
combos = list(itertools.product(*[c[p] for p in PROF]))
for k in combos:
    f = F(k, [n[p] for p in PROF]); say(f"   counts {k} add to {sum(k)} (printed 132); F = {f:.2f} (printed 13.4)")
say("4. ChatGPT by gender: 634 women; the number of men is not printed; taken here: nobody else named ChatGPT")
fem, hits, fs = people(634, *P["chatgpt", "Female"]), [], []
for men in range(200, 305):
    for km in people(men, *P["chatgpt", "Male"]):
        for kf in fem:
            if km + kf > 132: continue
            f = F([km, kf], [men, 634]); fs.append((men, km, kf, f))
            if abs(f - 10.5) <= 0.05: hits.append((men, km, kf, round(f, 2)))
say(f"   {len(fs)} combinations agree with both shares; {len(hits)} of them give F = 10.5: {hits}")
say(f"   with 132 in total: {[(a, b, d, round(f, 2)) for a, b, d, f in fs if b + d == 132]}")

open(os.path.join(ROOT, "out", "checks_printed.txt"), "w").write("\n".join(out) + "\n")
