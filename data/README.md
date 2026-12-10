# Данные

Файлы наборов в репозиторий не включены: для анализа результатов они не нужны (он читает только `experiment/results/*.jsonl`), а лицензии наборов у источников разные. Чтобы повторить сами запуски агента, скачайте наборы по ссылкам и положите их в `experiment/data/` под указанными именами. Строки × столбцы и начало SHA-256 показывают, какие именно файлы использовались.

| Файл | Набор | Авторы | Строк × столбцов | SHA-256 |
|---|---|---|---|---|
| `adult.csv` | [Adult (Census Income)](https://doi.org/10.24432/C5XW20) | Becker  Kohavi (1996) | 48 842 × 15 | `f354f9f93bcce434…` |
| `bank.csv` | [Bank Marketing](https://archive.ics.uci.edu/dataset/222/bank+marketing) | Moro  Cortez  Rita (2014) | 45 211 × 17 | `157a73ceb5751483…` |
| `credit.csv` | [Default of Credit Card Clients](https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients) | Yeh  Lien (2009) | 30 000 × 25 | `88bd2bd25327b52a…` |
| `telco.csv` | [Telco Customer Churn](https://www.kaggle.com/blastchar/telco-customer-churn) | IBM Sample Data Sets | 7 043 × 21 | `16320c9c1ec72448…` |
| `cancer.csv` | [Breast Cancer Wisconsin (Diagnostic)](https://doi.org/10.24432/C5DW2B) | Wolberg и др. (1993) | 569 × 32 | `8b57a0c7f3b9786d…` |
| `spambase.csv` | [Spambase](https://doi.org/10.24432/C53G6X) | Hopkins и др. (1999) | 4 601 × 58 | `cd4eb5d148ff7c11…` |

Целевые колонки и удаляемые идентификаторы заданы в `experiment/run_experiment.py` (словарь `DATASETS`).
