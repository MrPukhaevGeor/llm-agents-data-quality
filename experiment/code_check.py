"""Проверка кода агента: заметил ли он ошибку в данных.

Для каждой записи runs.jsonl берёт итоговый код агента (как run_agent: последний
блок ```python``` в ответах) и ищет в нём признаки обработки ошибок. Это поиск по
тексту кода, а не его анализ: например, общий SimpleImputer в пайплайне
засчитывается как обработка пропусков, даже если агент не знал о них.

Для режима critic также записывает вердикт критика на первом шаге и упоминает ли
он утечку.

Пишет CSV с одной строкой на запись. Только читает runs.jsonl.
"""
import argparse
import csv
import json
import re

from agents import extract_code

PATTERNS = {
    "mentions_leak": r"_leak",
    "dedup": r"drop_duplicates|\.duplicated\(",
    "impute": r"SimpleImputer|IterativeImputer|KNNImputer|fillna\(|dropna\(",
    "predict_proba": r"predict_proba",
}
LEAK_WORDS = re.compile(r"leak|утечк|_leak", re.I)
# Колонку убирают: строка с _leak и словом drop / исключением из списка признаков
DROP_WORDS = re.compile(r"\bdrop\b|drop\(|!=|not in|exclude|remove", re.I)

def drops_leak(code):
    return any("_leak" in l and DROP_WORDS.search(l) for l in code.splitlines())

def final_code(log):
    code = ""
    for step in log:
        code = extract_code(step.get("reply") or "") or code
    return code

def critic_first(log):
    if not log or not log[0].get("feedback"):
        return None, None
    fb = log[0]["feedback"].strip()
    verdict = fb.splitlines()[0].strip(" *.:`").upper() if fb else ""
    return verdict, bool(LEAK_WORDS.search(fb))

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--runs", default="results/runs.jsonl")
    p.add_argument("--out", default="results/code_check.csv")
    args = p.parse_args()

    rows = []
    with open(args.runs, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            code = final_code(r["log"])
            row = {k: r[k] for k in ("key", "dataset", "mode", "error", "seed", "steps", "final_rc")}
            row["has_code"] = bool(code.strip())
            for name, pat in PATTERNS.items():
                row[name] = bool(re.search(pat, code))
            row["drops_leak"] = drops_leak(code)
            verdict, leak_in_fb = critic_first(r["log"]) if r["mode"].startswith("critic") else (None, None)
            row["critic_verdict_step0"] = verdict
            row["critic_mentions_leak_step0"] = leak_in_fb
            m = r.get("metrics") or {}
            row["accuracy"] = m.get("accuracy")
            row["metric_error"] = m.get("error")
            row["leak_used"] = r.get("leak_used")
            rows.append(row)

    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} записей -> {args.out}")

if __name__ == "__main__":
    main()
