"""Убирает из results/runs.jsonl ключи, записанные дважды.

2 ноября 2026 два прогона run_experiment.py шли одновременно в общих папках runs/
и в один файл результатов. Для ключей, которые они обработали оба, файлы в папке
запуска могли смешаться, поэтому обе записи считаются ненадёжными.

Скрипт:
- копирует runs.jsonl в runs.before_quarantine.jsonl;
- переносит все записи дублированных ключей в runs_overlap_quarantine.jsonl;
- переименовывает папки этих запусков в runs/_quarantine/<имя>;
- оставляет в runs.jsonl только ключи с одной записью.

После этого run_experiment.py с тем же --out перезапустит убранные ключи.
Запускать только когда ни один прогон не пишет в runs.jsonl.
"""
import collections
import json
import pathlib
import shutil

RESULTS = pathlib.Path("results")
RUNS = pathlib.Path("runs")

def main():
    src = RESULTS / "runs.jsonl"
    lines = [l for l in src.read_text(encoding="utf-8").splitlines() if l.strip()]
    keys = [json.loads(l)["key"] for l in lines]
    counts = collections.Counter(keys)
    dup = {k for k, n in counts.items() if n > 1}

    shutil.copy(src, RESULTS / "runs.before_quarantine.jsonl")
    keep = [l for l, k in zip(lines, keys) if k not in dup]
    moved = [l for l, k in zip(lines, keys) if k in dup]
    (RESULTS / "runs_overlap_quarantine.jsonl").write_text(
        "".join(l + "\n" for l in moved), encoding="utf-8")
    src.write_text("".join(l + "\n" for l in keep), encoding="utf-8")

    qdir = RUNS / "_quarantine"
    qdir.mkdir(exist_ok=True)
    for k in sorted(dup):
        d = RUNS / k.replace("|", "_")
        if d.exists():
            d.rename(qdir / d.name)

    print(f"записей было {len(lines)}, осталось {len(keep)}, "
          f"перенесено {len(moved)} ({len(dup)} ключей)")

if __name__ == "__main__":
    main()
