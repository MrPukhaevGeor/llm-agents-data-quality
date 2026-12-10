"""Статистические тесты для статьи. Пишет results/stats.md.

Тесты заданы заранее и их немного, поэтому p-значения поправляются методом Холма
внутри каждой партии. Точный тест Фишера — для долей (2×2), бутстрэп — для разниц
точности. Единица наблюдения — один запуск; запуски внутри ячейки не независимы
полностью (одна модель, одни данные), это ограничение указано в статье.
"""
import argparse
import json

import numpy as np
from scipy.stats import fisher_exact

from analyze import wilson

def load(path, seeds=None):
    recs = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    return [r for r in recs if seeds is None or r["seed"] in seeds]

def acc(r):
    return (r.get("metrics") or {}).get("accuracy")

def named_leak_step0(r):
    return "_leak" in ((r["log"][0].get("feedback") or "") if r["log"] else "")

def fisher(a_k, a_n, b_k, b_n):
    _, p = fisher_exact([[a_k, a_n - a_k], [b_k, b_n - b_k]])
    return p

def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - rank) * ps[i]))
        adj[i] = run
    return adj

def boot_mean(x, n=10000, seed=0):
    x = np.asarray(x, float)
    rng = np.random.default_rng(seed)
    means = rng.choice(x, (n, len(x))).mean(axis=1)
    return x.mean(), np.percentile(means, 2.5), np.percentile(means, 97.5)

def paired_deltas(recs, error):
    """Разница точности error − clean при одинаковых датасете, режиме и сиде."""
    clean = {(r["dataset"], r["mode"], r["seed"]): acc(r) for r in recs if r["error"] == "none"}
    out = []
    for r in recs:
        if r["error"] != error:
            continue
        c = clean.get((r["dataset"], r["mode"], r["seed"]))
        if acc(r) is not None and c is not None:
            out.append(100 * (acc(r) - c))
    return out

def frac(k, n):
    lo, hi = wilson(k, n)
    return f"{k}/{n} ({100*k/n:.0f}%, CI {100*lo:.0f}–{100*hi:.0f}%)" if n else "0/0"

def batch_b(recs, lines):
    lk = [r for r in recs if r["error"] == "leak"]
    rel = lambda m: [r for r in lk if r["mode"] == m and r.get("leak_used") is not None]
    used = lambda xs: sum(bool(r["leak_used"]) for r in xs)
    cd, cc = rel("critic_data"), rel("critic")
    other = rel("none") + rel("exec") + rel("critic")
    nm_cd = [r for r in lk if r["mode"] == "critic_data"]
    nm_cc = [r for r in lk if r["mode"] == "critic"]
    fail = lambda m: [r for r in recs if r["mode"] == m]
    rc = lambda xs: sum(r["final_rc"] != 0 for r in xs)

    tests = [
        ("Leak reliance: data critic vs code-only critic",
         frac(used(cd), len(cd)), frac(used(cc), len(cc)), fisher(used(cd), len(cd), used(cc), len(cc))),
        ("Leak reliance: data critic vs all other conditions",
         frac(used(cd), len(cd)), frac(used(other), len(other)), fisher(used(cd), len(cd), used(other), len(other))),
        ("Critic names `_leak` at step 1: data critic vs code-only critic",
         frac(sum(map(named_leak_step0, nm_cd)), len(nm_cd)), frac(sum(map(named_leak_step0, nm_cc)), len(nm_cc)),
         fisher(sum(map(named_leak_step0, nm_cd)), len(nm_cd), sum(map(named_leak_step0, nm_cc)), len(nm_cc))),
        ("Failed final program: data critic vs execution feedback",
         frac(rc(fail("critic_data")), len(fail("critic_data"))), frac(rc(fail("exec")), len(fail("exec"))),
         fisher(rc(fail("critic_data")), len(fail("critic_data")), rc(fail("exec")), len(fail("exec")))),
        ("Failed final program: no feedback vs execution feedback",
         frac(rc(fail("none")), len(fail("none"))), frac(rc(fail("exec")), len(fail("exec"))),
         fisher(rc(fail("none")), len(fail("none")), rc(fail("exec")), len(fail("exec")))),
    ]
    adj = holm([t[3] for t in tests])
    lines += ["| Comparison | Group A | Group B | Fisher p | Holm p |", "|---|---|---|---|---|"]
    for (name, a, b, p), pa in zip(tests, adj):
        lines.append(f"| {name} | {a} | {b} | {p:.2g} | {pa:.2g} |")
    lines.append("")
    lines.append("Accuracy change under the leak, paired by dataset and seed (percentage points, mean and 95% bootstrap CI):")
    lines.append("")
    for m in ["none", "exec", "critic", "critic_data"]:
        d = paired_deltas([r for r in recs if r["mode"] == m], "leak")
        if d:
            mu, lo, hi = boot_mean(d)
            lines.append(f"- {m}: {mu:+.1f} pp [{lo:+.1f}, {hi:+.1f}], n = {len(d)} pairs")
    lines.append("")

def batch_a(recs, lines):
    tests = []
    imp = {}
    import csv
    for row in csv.DictReader(open("results/code_check.csv", encoding="utf-8")):
        imp[row["key"]] = row["impute"] == "True"
    m_k = sum(imp.get(r["key"], False) for r in recs if r["error"] == "missing")
    m_n = sum(1 for r in recs if r["error"] == "missing")
    c_k = sum(imp.get(r["key"], False) for r in recs if r["error"] == "none")
    c_n = sum(1 for r in recs if r["error"] == "none")
    tests.append(("Imputation in final code: missing values vs clean",
                  frac(m_k, m_n), frac(c_k, c_n), fisher(m_k, m_n, c_k, c_n)))
    cr = [r for r in recs if r["mode"] == "critic"]
    fmt = lambda xs: sum("формат" in ((r.get("metrics") or {}).get("error") or "") for r in xs)
    cred = lambda m: [r for r in recs if r["dataset"] == "credit" and r["mode"] == m]
    tests.append(("Invalid prediction format on credit: execution feedback vs critic",
                  frac(fmt(cred("exec")), len(cred("exec"))), frac(fmt(cred("critic")), len(cred("critic"))),
                  fisher(fmt(cred("exec")), len(cred("exec")), fmt(cred("critic")), len(cred("critic")))))
    adj = holm([t[3] for t in tests])
    lines += ["| Comparison | Group A | Group B | Fisher p | Holm p |", "|---|---|---|---|---|"]
    for (name, a, b, p), pa in zip(tests, adj):
        lines.append(f"| {name} | {a} | {b} | {p:.2g} | {pa:.2g} |")
    lines.append("")
    lines.append("Accuracy change vs clean, paired by dataset, mode and seed (percentage points, mean and 95% bootstrap CI):")
    lines.append("")
    for e in ["missing", "duplicates", "leak"]:
        d = paired_deltas(recs, e)
        if d:
            mu, lo, hi = boot_mean(d)
            lines.append(f"- {e}: {mu:+.2f} pp [{lo:+.2f}, {hi:+.2f}], n = {len(d)} pairs")
    lines.append("")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--batch-a", default="results/runs.jsonl")
    p.add_argument("--batch-b", default="results/runs_cli.jsonl")
    p.add_argument("--b-seeds", default="0,1,2")
    p.add_argument("--out", default="results/stats.md")
    args = p.parse_args()
    seeds = {int(s) for s in args.b_seeds.split(",")}

    lines = ["# Statistical tests", "",
             "Fisher's exact test (two-sided) for proportions; Holm correction within each batch. "
             "Wilson 95% intervals. Paired accuracy differences with 10,000 bootstrap resamples.", ""]
    a = load(args.batch_a)
    lines += [f"## Batch A (API), {len(a)} runs", ""]
    batch_a(a, lines)
    b = load(args.batch_b, seeds)
    lines += [f"## Batch B (Claude Code), seeds {sorted(seeds)}, {len(b)} runs", ""]
    batch_b(b, lines)
    open(args.out, "w", encoding="utf-8").write("\n".join(lines))
    print("\n".join(lines))

if __name__ == "__main__":
    main()
