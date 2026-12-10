"""Рисунки для статьи: paper/figures/fig1_leak_reliance и fig2_accuracy_change (PNG и PDF).

Цвета — первые два слота проверенной категориальной палитры (синий — партия A,
оранжевый — партия B); проверка: dataviz/scripts/validate_palette.js, все пункты PASS.
"""
import argparse
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from analyze import wilson
from stats import boot_mean, load, paired_deltas

SURFACE, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df"
COLORS = {"A": "#2a78d6", "B": "#eb6834"}
MODES = ["none", "exec", "critic", "critic_data"]
LABELS = ["No feedback", "Execution\nfeedback", "Critic\n(code only)", "Critic\n(code + data)"]
NAMES = {"A": "Batch A (API)", "B": "Batch B (Claude Code)"}
TEXT = {
    "en": {"labels": LABELS, "names": NAMES, "not_run": "not run", "suffix": "",
           "y1": "Leak runs where the model\nrelied on the leak (%)",
           "y2": "Accuracy change under the\nleak vs clean (pp)"},
    "ru": {"labels": ["Без обратной\nсвязи", "Исполнение\nкода", "Критик\n(только код)", "Критик\n(код + данные)"],
           "names": {"A": "Серия А (API)", "B": "Серия Б (Claude Code)"}, "not_run": "не проводилось",
           "suffix": "_ru",
           "y1": "Доля прогонов с утечкой, где\nмодель опиралась на неё, %",
           "y2": "Изменение точности при утечке\nотносительно чистых данных, п.п."},
}

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK,
    "xtick.color": INK2, "ytick.color": INK2, "axes.linewidth": 0.8,
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
})

def style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)

def reliance(recs, mode):
    xs = [r for r in recs if r["error"] == "leak" and r["mode"] == mode and r.get("leak_used") is not None]
    return sum(bool(r["leak_used"]) for r in xs), len(xs)

def fig1(batches, out, t):
    fig, ax = plt.subplots(figsize=(6.2, 3.2))
    x = np.arange(len(MODES))
    w = 0.3
    for i, (b, recs) in enumerate(batches.items()):
        off = (i - 0.5) * (w + 0.02)  # зазор между соседними столбцами
        for j, m in enumerate(MODES):
            k, n = reliance(recs, m)
            if n == 0:
                ax.text(x[j] + off, 3, t["not_run"], ha="center", va="bottom", fontsize=7, color=INK2, rotation=90)
                continue
            p = 100 * k / n
            lo, hi = wilson(k, n)
            ax.bar(x[j] + off, p, w, color=COLORS[b], label=t["names"][b] if j == 0 else None, zorder=2)
            ax.errorbar(x[j] + off, p, yerr=[[p - 100 * lo], [100 * hi - p]], fmt="none",
                        ecolor=INK, elinewidth=0.9, capsize=2.5, zorder=3)
            ax.text(x[j] + off, 100 * hi + 2, f"{k}/{n}", ha="center", va="bottom", fontsize=7, color=INK2)
    ax.set_xticks(x, t["labels"])
    ax.set_ylim(0, 118)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_ylabel(t["y1"])
    style(ax)
    ax.legend(frameon=False, loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.12), fontsize=8)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(out / f"fig1_leak_reliance{t['suffix']}.{ext}", dpi=300)
    plt.close(fig)

def fig2(batches, out, t):
    fig, ax = plt.subplots(figsize=(6.2, 3.0))
    x = np.arange(len(MODES))
    for i, (b, recs) in enumerate(batches.items()):
        off = (i - 0.5) * 0.36
        for j, m in enumerate(MODES):
            d = paired_deltas([r for r in recs if r["mode"] == m], "leak")
            if not d:
                continue
            mu, lo, hi = boot_mean(d)
            ax.errorbar(x[j] + off, mu, yerr=[[mu - lo], [hi - mu]], fmt="o", ms=6, color=COLORS[b],
                        mec=SURFACE, mew=1.5, ecolor=COLORS[b], elinewidth=1.5, capsize=2.5,
                        label=t["names"][b] if j == 0 else None, zorder=3)
            # Подпись n над верхним усом, чтобы не задевать соседнюю серию
            ax.text(x[j] + off, hi + 0.7, f"n={len(d)}", ha="center", va="bottom", fontsize=7, color=INK2)
    ax.axhline(0, color=INK2, linewidth=0.9, zorder=1)
    ax.set_xlim(-0.6, len(MODES) - 0.4)
    ax.set_ylim(-5, 23)
    ax.set_xticks(x, t["labels"])
    ax.set_ylabel(t["y2"])
    style(ax)
    ax.legend(frameon=False, loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.12), fontsize=8)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(out / f"fig2_accuracy_change{t['suffix']}.{ext}", dpi=300)
    plt.close(fig)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--batch-a", default="results/runs.jsonl")
    p.add_argument("--batch-b", default="results/runs_cli.jsonl")
    p.add_argument("--b-seeds", default="0,1,2")
    p.add_argument("--out", default="../paper/figures")
    p.add_argument("--lang", choices=["en", "ru"], default="en")
    args = p.parse_args()
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    seeds = {int(s) for s in args.b_seeds.split(",")}
    batches = {"A": load(args.batch_a), "B": load(args.batch_b, seeds)}
    fig1(batches, out, TEXT[args.lang])
    fig2(batches, out, TEXT[args.lang])
    print("figures ->", out.resolve())

if __name__ == "__main__":
    main()
