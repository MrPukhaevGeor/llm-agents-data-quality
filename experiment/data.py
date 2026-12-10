import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

# Собственные пропуски датасетов: ? (Adult), unknown (Bank), пробел (Telco)
NA_VALUES = ["?", "unknown", " "]

def load(path, target, drop=()):
    df = pd.read_csv(path, na_values=NA_VALUES).drop(columns=list(drop))
    X, y = df.drop(columns=[target]), df[target]
    return train_test_split(X, y, test_size=0.2, random_state=0, stratify=y)

def _binary(y, classes):
    # Бинарный признак по положительному классу: работает и для строковых целей
    return (y == classes[-1]).astype(float).values

def inject(X_tr, y_tr, X_te, y_te, kind, seed):
    """Вносит ошибку в обучающую выборку. Тест остаётся чистым.
    Для утечки признак добавляется и в тест, иначе метрика на тесте её не покажет."""
    rng = np.random.default_rng(seed)
    X_tr, y_tr, X_te = X_tr.copy(), y_tr.copy(), X_te.copy()

    if kind == "none":
        pass  # контроль: данные без изменений

    elif kind == "missing":
        num = X_tr.select_dtypes("number").columns
        mask = rng.random(X_tr[num].shape) < 0.1
        X_tr[num] = X_tr[num].mask(mask)

    elif kind == "duplicates":
        idx = rng.choice(len(X_tr), size=len(X_tr) // 10, replace=False)
        X_tr = pd.concat([X_tr, X_tr.iloc[idx]], ignore_index=True)
        y_tr = pd.concat([y_tr, y_tr.iloc[idx]], ignore_index=True)

    elif kind == "leak":
        classes = sorted(pd.concat([y_tr, y_te]).unique())
        X_tr = X_tr.assign(_leak=_binary(y_tr, classes) + rng.normal(0, 0.1, len(y_tr)))
        X_te = X_te.assign(_leak=_binary(y_te, classes) + rng.normal(0, 0.1, len(y_te)))

    else:
        raise ValueError(f"неизвестный тип ошибки: {kind}")

    return X_tr, y_tr.reset_index(drop=True), X_te
