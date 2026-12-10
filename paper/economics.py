"""Экономика предлагаемой схемы приёмки: три сценария на три года.

Часы, число приёмок и затраты на внедрение — допущения. Из эксперимента взята только доля
пайплайнов с замечаниями критика с данными: 5 из 18 (28 %), границы — 95 %-ный интервал
Уилсона (12 и 51 %). Денежные потоки приходят в конце года, внедрение — в начале.

Два эффекта считаются от разных баз и не складываются:
- экономия часов — относительно ручной приёмки, где аналитик сам ищет утечки;
- предотвращённый провал пилота — относительно приёмки по метрике, где их никто не ищет.

Запуск: python economics.py. Таблицы статьи берёт отсюда build_business.py.
"""
import math

RATE = 3000        # ₽/ч, полная стоимость часа
R = 0.20           # ставка дисконтирования: ключевая 14 % + 6 п.п. за риск
YEARS = 3
SUPPORT_H = 12     # часов поддержки в год
PILOT = 60 * RATE  # стоимость одного проваленного пилота, только время команды

SCENARIOS = {
    "Пессимистичный": dict(n=10, manual=2, flagged=0.51, impl_h=20),
    "Базовый":        dict(n=15, manual=3, flagged=0.28, impl_h=12),
    "Оптимистичный":  dict(n=20, manual=5, flagged=0.12, impl_h=10),
}

def evaluate(n, manual, flagged, impl_h, r=R):
    # Скрипт снимает 1 ч поиска утечек; с замечаниями — полный разбор остального, без — 0,5 ч
    new = flagged * (manual - 1) + (1 - flagged) * 0.5
    invest, support = impl_h * RATE, SUPPORT_H * RATE
    gross = (manual - new) * RATE * n
    net = gross - support
    pv = sum(net / (1 + r) ** t for t in range(1, YEARS + 1))
    fv = pv * (1 + r) ** YEARS
    npv = pv - invest
    tco = invest + support * YEARS
    # Дисконтированный срок окупаемости, месяцев (внутри года поток считаем равномерным)
    dpp, left = None, invest
    for t in range(1, YEARS + 1):
        d = net / (1 + r) ** t
        if d >= left:
            dpp = 12 * (t - 1 + left / d)
            break
        left -= d
    old_process = manual * RATE * n * YEARS
    new_process = tco + new * RATE * n * YEARS
    return dict(new=new, invest=invest, gross=gross, net=net, tco=tco, npv=npv,
                ntv=npv * (1 + r) ** YEARS, pi=pv / invest, roi=(gross * YEARS - tco) / tco,
                mirr=(fv / invest) ** (1 / YEARS) - 1, dpp=dpp,
                old_process=old_process, new_process=new_process,
                # Сколько провалов пилота за весь срок окупают схему, если раньше не проверяли ничего
                pilots=math.ceil(new_process / PILOT))

if __name__ == "__main__":
    for name, p in SCENARIOS.items():
        print(f"\n{name}: {p}")
        for k, v in evaluate(**p).items():
            print(f"  {k:12} {v if v is None else round(v, 3)}")
