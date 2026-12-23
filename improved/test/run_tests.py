"""All tests. Writes test/RESULT.txt with passed or failed only, never a number.   python3 test/run_tests.py"""
import csv, math, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
from second_calculation import second
tmp = tempfile.mkdtemp(); A = os.path.join(tmp, "a.csv"); lines = []
def r(*a): return subprocess.run(a, capture_output=True, text=True)
def log(name, ok): lines.append(f"{name}: {'passed' if ok else 'FAILED'}"); print(lines[-1])
def run(src, *sw):
    out = os.path.join(tmp, "o" + str(abs(hash((src,) + sw)))); p = r("Rscript", os.path.join(ROOT, "code", "analysis.R"), src, out, *sw)
    if p.returncode: return None, p.stderr
    return {(x["item"], x["group"]): (x["value"], x["base"]) for x in csv.DictReader(open(os.path.join(out, "results.csv")))}, out
def load(f=A): return list(csv.DictReader(open(f).read().splitlines()[1:]))
def same(res, ref):
    for k in set(res) | set(ref):
        if k not in ref: 
            if float(res[k][0]) == 0: continue                    # a group with nobody in it
            print("only in R:", k); return False
        if k not in res: print("only in Python:", k); return False
        a, b = res[k][0], ref[k][0]
        if (a == "NA") != (b is None): print(k, a, b); return False
        if b is not None and not math.isclose(float(a), float(b), rel_tol=1e-8, abs_tol=1e-9) or int(res[k][1]) != ref[k][1]: print(k, a, b); return False
    return True
SW = [("dk", "drop"), ("fig3", "all_users"), ("admin", "points"), ("admin", "yes_only"), ("ttest", "equal"), ("t_on", "scale"), ("years", "right")]
for seed in ("7", "8", "9"):
    r("python3", os.path.join(HERE, "make_files.py"), A, seed); base, o = run(A)
    log(f"runs from start to end, file {seed}", base is not None)
    if base is None: print(o); continue
    log(f"equal to the second calculation, default, file {seed}", same(base, second(load())))
    if seed == "7":
        for k, v in SW:
            x, _ = run(A, f"--{k}={v}"); log(f"--{k}={v} changes the output and equals the second calculation", x is not None and x != base and same(x, second(load(), **{k: v})))
        f = lambda k: float(base[k][0])
        log("planted: more use in universities, less in emergency services", f(("use_gen", "Universities")) > f(("use_gen", "Schools")) > f(("use_gen", "Emergency Services")))
        log("planted: users more optimistic", f(("t_optimistic", "all")) > 0)
        log("main output: base is every respondent", base["use_gen", "all"][1] == "600")
        c = r("Rscript", os.path.join(ROOT, "code", "compare.R"), o, os.path.join(ROOT, "inputs", "printed_targets.csv"))
        cmp_ = list(csv.DictReader(open(os.path.join(o, "comparison.csv")))) if c.returncode == 0 else []
        log("compare.R finds a result for every printed number", len(cmp_) > 0 and all(x["value"] != "NA" for x in cmp_)); print([ (x['item'],x['group']) for x in cmp_ if x["value"]=="NA"])
        log("compare.R says no match on made-up answers", "MAIN OUTPUT: no match" in c.stdout)
        # printed table against itself, then moved values
        def fake(v):
            d = os.path.join(tmp, "f"); os.makedirs(d, exist_ok=True)
            with open(os.path.join(d, "results.csv"), "w") as g: g.write(f"item,group,value,base\nuse_gen,all,{v},938\n")
            return "MAIN OUTPUT: match" in r("Rscript", os.path.join(ROOT, "code", "compare.R"), d, os.path.join(ROOT, "inputs", "printed_targets.csv")).stdout
        log("compare.R: 209 of 938 is a match", fake(100 * 209 / 938))
        log("compare.R: 210 of 938 and 209 of 930 are inside the band and are no match", not fake(100 * 210 / 938) and not fake(100 * 209 / 930))
# small file counted by hand: 4 people
r("python3", os.path.join(HERE, "make_files.py"), A, "7"); good = load(); cols = list(good[0])
def write(rows, name):
    f = os.path.join(tmp, name)
    with open(f, "w", newline="") as g: g.write("MADE UP, FOR EXECUTION ONLY\n"); w = csv.DictWriter(g, cols, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
    return f
def person(i, prof, aw, us, name, share, can, red):
    p = dict.fromkeys(cols, ""); p.update(id=i, gender="Female" if i in "ab" else "Male", age="30", years="5", country="Wales", profession=prof, aware_perc="No", aware_dec="No",
        aware_gen=aw, use_gen=us, name_gen=name, admin_share=share, can_reduce=can, reduce_by=red, replace="Agree", missing_out="Disagree", optimistic="I don't know")
    if us == "Yes": p.update(freq_gen="Daily", guidance="Disagree", trust="Agree", understand="Agree", productivity="Agree", risks="Agree", accountable="I don't know")
    return p
four = [person("a", "NHS", "Yes", "Yes", "Chat GPT", "50", "Yes", "40"), person("b", "NHS", "Yes", "I don't know", "", "40", "No", ""), person("c", "Schools", "I don't know", "", "", "20", "Not sure", ""), person("d", "Schools", "Yes", "Yes", "Bard", "60", "Yes", "50")]
h, e = run(write(four, "four.csv")); v = lambda k: float(h[k][0])
log("four people counted by hand", h is not None and v(("use_gen", "all")) == 50 and v(("aware_gen", "all")) == 75 and v(("n_chatgpt", "all")) == 1 and v(("admin_change", "NHS")) == -10
    and v(("admin_change", "Schools")) == -15 and v(("n_years", "5-10")) == 4 and v(("n_age", "30-34")) == 4 and v(("accountable_middle", "GenAI users")) == 100 and v(("guidance_disagree", "GenAI users")) == 100)
if h is None: print(e)
def broken(name, **ch):
    rows = [dict(x) for x in good]; i = next(j for j, x in enumerate(rows) if x["use_gen"] == "Yes"); rows[i].update(ch); x, _ = run(write(rows, "bad.csv")); log("stops on " + name, x is None)
broken("an unknown answer", use_gen="yes"); broken("a repeated id", id=good[-1]["id"]); broken("a share above 100", admin_share="140"); broken("text in a number", years="ten")
broken("a user with no answer on trust", trust=""); broken("use without awareness", aware_gen="No"); broken("someone under 18", age="17"); broken("an unknown profession", profession="Police"); broken("an empty awareness answer", aware_dec="")
x, _ = run(A, "--dk=none"); log("stops on an unknown switch", x is None)
open(os.path.join(HERE, "RESULT.txt"), "w").write("Tests on made-up files. They test the code and say nothing about the paper.\n" + "\n".join(lines) + "\n")
sys.exit(any("FAILED" in l for l in lines))
