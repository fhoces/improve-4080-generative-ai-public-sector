"""Writes made-up answers, for execution only. No number from this file is a result.   python3 test/make_files.py <out.csv> [seed]"""
import csv, random, sys
rnd = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 7)
YN = ["Yes", "No", "I don't know"]
AG = ["Strongly agree", "Agree", "Neither agree nor disagree", "Disagree", "Strongly disagree", "I don't know"]
PROF = ["NHS", "Schools", "Universities", "Social Care", "Emergency Services"]
PLANT = {"NHS": .5, "Schools": .5, "Universities": .95, "Social Care": .5, "Emergency Services": .1}   # planted: use among the aware
COLS = ("id gender age years country profession aware_perc use_perc aware_dec use_dec aware_gen use_gen name_gen freq_gen guidance trust most_used "
        "understand productivity risks accountable admin_share can_reduce reduce_by replace missing_out optimistic").split()
rows = []
for i in range(600):
    r = dict.fromkeys(COLS, ""); p = PROF[i % 5]
    r.update(id=f"m{i}", gender=rnd.choice(["Male", "Female", "Female", "Non-binary"] if i % 40 == 0 else ["Male", "Female", "Female"]),
             age=rnd.choice([18, 29, 30, 34, 35, 40, 45, 49, 50, 59, 60, 71]), years=rnd.choice([0, 0.5, 3, 5, 7, 10, 12, 20, 21, 40]),
             country=rnd.choice(["England", "England", "Scotland", "Wales", "Northern Ireland"]), profession=p)
    used = []
    for k, name in (("perc", "Perceptive"), ("dec", "Decision support"), ("gen", "Generative")):
        r[f"aware_{k}"] = rnd.choice(YN)
        if r[f"aware_{k}"] == "Yes":
            q = PLANT[p] if k == "gen" else .4
            r[f"use_{k}"] = "Yes" if rnd.random() < q else rnd.choice(YN[1:])
            if r[f"use_{k}"] == "Yes": used.append(name)
    if "Generative" in used:
        r["name_gen"] = rnd.choice(["ChatGPT", "chat gpt for emails", "GPT-4", "Bard", "", "Copilot"]); r["freq_gen"] = rnd.choice(["Daily", "Weekly", "Every month", "Only once or twice before"])
        r["guidance"], r["trust"] = rnd.choice(AG), rnd.choice(AG)
    if len(used) > 1: r["most_used"] = rnd.choice(used)
    if used:
        for v in ("understand", "productivity", "risks", "accountable"): r[v] = rnd.choice(AG)
    r["admin_share"] = rnd.randint(0, 100); r["can_reduce"] = rnd.choice(["Yes", "Yes", "No", "Not sure"])
    if r["can_reduce"] == "Yes": r["reduce_by"] = rnd.randint(0, 100)
    for v in ("replace", "missing_out"): r[v] = rnd.choice(AG)
    r["optimistic"] = rnd.choice(AG[:2] + AG if "Generative" in used else AG)                              # planted: users more optimistic
    rows.append(r)
with open(sys.argv[1], "w", newline="") as f:
    f.write("MADE UP, FOR EXECUTION ONLY\n"); w = csv.DictWriter(f, COLS); w.writeheader(); w.writerows(rows)
