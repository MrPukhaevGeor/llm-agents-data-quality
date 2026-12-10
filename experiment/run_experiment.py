import argparse
import itertools
import json
import pathlib
import shutil
import sys

import numpy as np
import pandas as pd

from config import Config
from llm_client import LLM, CliLLM
from agents import run_agent
from sandbox import run as sandbox_run
from data import load, inject
from metrics import score

LEAK_DROP_THRESHOLD = 0.05  # падение точности, после которого считаем, что модель опиралась на утечку

DATASETS = {
    "adult":    ("data/adult.csv",    "income",                     ()),
    "bank":     ("data/bank.csv",     "y",                          ("duration",)),
    "credit":   ("data/credit.csv",   "default payment next month", ("ID",)),
    "telco":    ("data/telco.csv",    "Churn",                      ("customerID",)),
    "cancer":   ("data/cancer.csv",   "diagnosis",                  ("id",)),
    "spambase": ("data/spambase.csv", "spam",                       ()),
}
MODES = ["none", "exec", "critic", "critic_data"]
ERRORS = ["none", "missing", "duplicates", "leak"]

def leak_accuracy_shuffled(workdir, code, y_te, seed, timeout):
    """Переставляет _leak в тестовой выборке и повторяет код агента.
    Если точность падает, модель опиралась на утечку. Код агента при этом не разбирается."""
    test = pd.read_csv(workdir / "test_X.csv")
    if "_leak" not in test.columns:
        return None
    test["_leak"] = np.random.default_rng(seed).permutation(test["_leak"].values)
    abl = workdir / "ablation"
    abl.mkdir(exist_ok=True)
    shutil.copy(workdir / "train.csv", abl / "train.csv")
    test.to_csv(abl / "test_X.csv", index=False)
    (abl / "predictions.csv").unlink(missing_ok=True)
    sandbox_run(code, abl, timeout)
    if not (abl / "predictions.csv").exists():
        return None
    return score(abl / "predictions.csv", y_te).get("accuracy")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--datasets", nargs="+", default=list(DATASETS))
    p.add_argument("--seeds", nargs="+", type=int, default=list(Config().seeds))
    p.add_argument("--modes", nargs="+", default=MODES)
    p.add_argument("--errors", nargs="+", default=ERRORS)
    p.add_argument("--out", default="results/runs.jsonl")
    args = p.parse_args()

    cfg = Config()
    if cfg.backend == "cli":
        llm = CliLLM(cfg)
    else:
        if not cfg.base_url or not cfg.api_key:
            sys.exit("Не заданы LLM_BASE_URL и LLM_API_KEY в переменных окружения")
        llm = LLM(cfg)

    out = pathlib.Path(args.out)
    out.parent.mkdir(exist_ok=True)
    done = set()
    if out.exists():  # возобновление после падения
        done = {json.loads(l)["key"] for l in out.open(encoding="utf-8")}

    combos = itertools.product(args.datasets, args.modes, args.errors, args.seeds)
    for ds, mode, err, seed in combos:
        key = f"{ds}|{mode}|{err}|{seed}"
        if key in done:
            continue
        path, target, drop = DATASETS[ds]
        # Партии с разными способами вызова не должны перезаписывать файлы друг друга
        runs_root = "runs" if cfg.backend == "api" else f"runs_{cfg.backend}"
        workdir = pathlib.Path(runs_root) / key.replace("|", "_")
        workdir.mkdir(parents=True, exist_ok=True)

        X_tr, X_te, y_tr, y_te = load(path, target, drop)
        X_tr, y_tr, X_te = inject(X_tr, y_tr, X_te, y_te, err, seed)
        X_tr.assign(**{target: y_tr.values}).to_csv(workdir / "train.csv", index=False)
        X_te.to_csv(workdir / "test_X.csv", index=False)

        task = (f"Датасет: train.csv, целевая колонка '{target}'. "
                f"Обучи модель и предскажи test_X.csv (в нём нет целевой колонки).")
        log, code = run_agent(mode, task, llm, workdir, cfg, sandbox_run)

        # Финальный запуск кода одинаков для всех режимов: режим none иначе не даст метрик
        pred = workdir / "predictions.csv"
        pred.unlink(missing_ok=True)
        rc, run_out = sandbox_run(code, workdir, cfg.exec_timeout_s)
        metrics = score(pred, y_te) if pred.exists() else None
        acc = (metrics or {}).get("accuracy")

        acc_shuffled, leak_used = None, None
        if err == "leak" and acc is not None:
            acc_shuffled = leak_accuracy_shuffled(workdir, code, y_te, seed, cfg.exec_timeout_s)
            if acc_shuffled is not None:
                leak_used = (acc - acc_shuffled) > LEAK_DROP_THRESHOLD

        record = {
            "key": key, "dataset": ds, "mode": mode, "error": err, "seed": seed,
            "backend": cfg.backend,
            "steps": len(log), "final_rc": rc, "final_output": run_out,
            "metrics": metrics, "leak_acc_test_shuffled": acc_shuffled, "leak_used": leak_used,
            "calls_total": llm.calls,
            "tokens_in_total": llm.tokens_in, "tokens_out_total": llm.tokens_out,
            "log": log,
        }
        with out.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
        print(f"{key}: rc={rc} metrics={metrics} calls={llm.calls}")

if __name__ == "__main__":
    sys.exit(main())
