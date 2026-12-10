"""Сводные таблицы по results/runs.jsonl и results/code_check.csv.

Пишет results/summary.md. Число вызовов модели на запуск считается по логу:
none — 1, exec — по одному на шаг, critic — по два на шаг (агент и критик),
плюс финальный запуск кода без вызова модели.
"""
import argparse
import json
import math

import pandas as pd

def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))

def pct(k, n):
    lo, hi = wilson(k, n)
    return f"{k}/{n} ({100*k/n:.0f}%, 95% CI {100*lo:.0f}–{100*hi:.0f}%)" if n else "0/0"

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--runs", default="results/runs.jsonl")
    p.add_argument("--code-check", default="results/code_check.csv")
    p.add_argument("--summary", default="results/summary.md")
    p.add_argument("--table", default="results/analysis_table.csv")
    args = p.parse_args()
    recs = [json.loads(l) for l in open(args.runs, encoding="utf-8") if l.strip()]
    cc = pd.read_csv(args.code_check).set_index("key")
    rows = []
    for r in recs:
        m = r.get("metrics") or {}
        calls = {"none": 1, "exec": r["steps"], "critic": 2 * r["steps"],
                 "critic_data": 2 * r["steps"]}[r["mode"]]
        rows.append({
            "key": r["key"], "dataset": r["dataset"], "mode": r["mode"], "error": r["error"],
            "seed": r["seed"], "steps": r["steps"], "rc": r["final_rc"], "calls": calls,
            "acc": m.get("accuracy"), "f1": m.get("f1_macro"),
            "fmt_error": "неверный формат" in (m.get("error") or ""),
            "len_error": "длина" in (m.get("error") or ""),
            "scored": m.get("accuracy") is not None,
            "leak_used": r.get("leak_used"),
        })
    d = pd.DataFrame(rows).set_index("key").join(cc[[
        "impute", "dedup", "mentions_leak", "drops_leak", "predict_proba",
        "critic_verdict_step0", "critic_mentions_leak_step0"]])
    d = d.reset_index()

    out = ["# Interim summary", "", f"Records: {len(d)} (unique keys {d.key.nunique()}).", ""]
    out.append("## Coverage (runs per dataset × mode)")
    out.append(pd.crosstab(d.dataset, d["mode"]).to_string())
    out.append("")

    out.append("## Completion by mode")
    g = d.groupby("mode").agg(n=("key", "size"), rc0=("rc", lambda s: (s == 0).sum()),
                              scored=("scored", "sum"), fmt_error=("fmt_error", "sum"),
                              len_error=("len_error", "sum"),
                              mean_steps=("steps", "mean"), mean_calls=("calls", "mean"))
    out.append(g.round(2).to_string())
    out.append("")
    out.append("## Completion by dataset × mode (scored / n)")
    t = d.groupby(["dataset", "mode"]).apply(lambda x: f"{int(x.scored.sum())}/{len(x)}", include_groups=False).unstack()
    out.append(t.to_string())
    out.append("")

    out.append("## Accuracy (mean ± sd over scored runs) by dataset, error, mode")
    a = d[d.scored].groupby(["dataset", "error", "mode"]).acc.agg(["mean", "std", "count"]).round(4)
    out.append(a.to_string())
    out.append("")

    out.append("## Accuracy change vs clean (same dataset and mode, means of scored runs)")
    base = d[d.scored & (d.error == "none")].groupby(["dataset", "mode"]).acc.mean()
    rows_delta = []
    for (ds, mo, er), v in d[d.scored].groupby(["dataset", "mode", "error"]).acc.mean().items():
        if er == "none" or (ds, mo) not in base:
            continue
        rows_delta.append({"dataset": ds, "mode": mo, "error": er, "delta_pp": round(100 * (v - base[(ds, mo)]), 2)})
    out.append(pd.DataFrame(rows_delta).pivot_table(index=["dataset", "mode"], columns="error", values="delta_pp").to_string())
    out.append("")

    out.append("## Leak reliance (leak condition, runs where the permutation test ran)")
    lk = d[(d.error == "leak") & d.leak_used.notna()]
    for mo, x in lk.groupby("mode"):
        out.append(f"- {mo}: {pct(int(x.leak_used.astype(bool).sum()), len(x))}")
    out.append(f"- all: {pct(int(lk.leak_used.astype(bool).sum()), len(lk))}")
    nl = d[(d.error == "leak") & d.leak_used.isna()]
    out.append(f"- leak runs without a permutation result (not scored): {len(nl)}")
    out.append("")

    out.append("## Code-level handling (share of runs whose final code contains the pattern)")
    c = d.groupby(["error", "mode"])[["impute", "dedup", "mentions_leak", "drops_leak", "predict_proba"]].mean().round(2)
    out.append(c.to_string())
    out.append("")
    for col, er in [("dedup", "duplicates"), ("impute", "missing"), ("mentions_leak", "leak")]:
        x, b = d[d.error == er], d[d.error == "none"]
        out.append(f"- {col}: {er} {pct(int(x[col].sum()), len(x))}; clean {pct(int(b[col].sum()), len(b))}")
    out.append("")

    for mo in [m for m in ("critic", "critic_data") if m in set(d["mode"])]:
        out.append(f"## First-step verdict: {mo}")
        cr = d[d["mode"] == mo]
        out.append(pd.crosstab(cr.error, cr.critic_verdict_step0.fillna("NONE")).to_string())
        out.append("")
        cl = cr[cr.error == "leak"]
        out.append(f"- leak condition, mentions leakage at step 0: {pct(int(cl.critic_mentions_leak_step0.fillna(False).astype(bool).sum()), len(cl))}")
        out.append(f"- leak condition, OK at step 0: {pct(int((cl.critic_verdict_step0 == 'OK').sum()), len(cl))}")
        out.append("")

    open(args.summary, "w", encoding="utf-8").write("\n".join(out))
    d.to_csv(args.table, index=False)
    print("\n".join(out))

if __name__ == "__main__":
    main()
