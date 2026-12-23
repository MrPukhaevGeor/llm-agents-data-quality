import pandas as pd
from sklearn.metrics import accuracy_score, f1_score

def score(pred_path, y_test):
    # Неверный формат предсказаний — это результат агента, а не сбой эксперимента
    try:
        pred = pd.read_csv(pred_path)["prediction"]
        if len(pred) != len(y_test):
            return {"error": f"длина предсказаний {len(pred)} != {len(y_test)}"}
        return {
            "accuracy": accuracy_score(y_test, pred),
            "f1_macro": f1_score(y_test, pred, average="macro"),
        }
    except (OSError, ValueError, KeyError, TypeError) as e:
        return {"error": f"неверный формат предсказаний: {e}"}
