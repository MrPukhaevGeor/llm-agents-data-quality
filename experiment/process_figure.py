"""Схема процесса приёмки модели «как сейчас» и «как предлагается» (типовая, не конкретной компании)."""
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon

SURFACE, INK, INK2 = "#fcfcfb", "#0b0b0b", "#52514e"
PLAIN, NEW, RISK = "#ffffff", "#d9e8fb", "#fbe0d3"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.2})

fig, ax = plt.subplots(figsize=(7.4, 4.4))
fig.patch.set_facecolor(SURFACE)
ax.set_xlim(0, 100)
ax.set_ylim(0, 66)
ax.axis("off")

def box(x, y, w, h, text, fill=PLAIN):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.2",
                                fc=fill, ec=INK2, lw=0.9))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", color=INK, linespacing=1.25)

def arrow(a, b, style="-|>"):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle=style, mutation_scale=9, color=INK2, lw=0.9))

# Как сейчас
ax.text(0, 63, "Сценарий: приёмка по метрике", color=INK, fontsize=10, fontweight="bold")
xs, w, y, h = [0, 26, 52, 78], 22, 47, 12
box(xs[0], y, w, h, "Заказчик\nставит задачу")
box(xs[1], y, w, h, "Агент строит\nпайплайн\nи модель")
box(xs[2], y, w, h, "Приёмка:\nсмотрят точность\nна тесте", RISK)
box(xs[3], y, w, h, "Модель идёт\nв работу")
for i in range(3):
    arrow((xs[i] + w, y + h / 2), (xs[i + 1], y + h / 2))
ax.text(xs[2] + w / 2, y - 2.6, "утечка выглядит как успех", ha="center", color=INK2, fontsize=8)

# Как предлагается
ax.text(0, 38, "Как предлагается", color=INK, fontsize=10, fontweight="bold")
w2, h2 = 17.6, 14
xs2 = [0, 20.6, 41.2, 61.8, 82.4]
labels = ["Агент строит\nпайплайн и\nмодель", "Проверка 1:\nкод\nзапускается", "Проверка 2:\nкритик видит\nданные",
          "Проверка 3:\nчеловек:\nизвестен ли\nпризнак при\nрешении?", "Модель идёт\nв работу"]
fills = [PLAIN, NEW, NEW, NEW, PLAIN]
for x, t, f in zip(xs2, labels, fills):
    box(x, 19, w2, h2, t, f)
for i in range(4):
    arrow((xs2[i] + w2, 26), (xs2[i + 1], 26))

# Возврат агенту
for x in xs2[1:4]:
    ax.plot([x + w2 / 2, x + w2 / 2], [19, 11], color=INK2, lw=0.9)
ax.plot([xs2[3] + w2 / 2, xs2[0] + w2 / 2], [11, 11], color=INK2, lw=0.9)
arrow((xs2[0] + w2 / 2, 11), (xs2[0] + w2 / 2, 19))
ax.text(50, 7.8, "замечание или падение: пайплайн возвращается на доработку", ha="center", color=INK2, fontsize=8)
ax.text(0, 1.5, "Цветом выделены новые контрольные точки.\nСовместная работа проверок 1 и 2 в эксперименте не проверялась.",
        color=INK2, fontsize=7.5)

out = pathlib.Path(__file__).resolve().parent.parent / "paper" / "figures"
out.mkdir(parents=True, exist_ok=True)
for ext in ("png", "pdf"):
    fig.savefig(out / f"fig3_process_ru.{ext}", dpi=300, bbox_inches="tight", facecolor=SURFACE)
print("ok", out)
