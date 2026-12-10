import re

SYSTEM_PROMPT = (
    "Ты ML-агент. Напиши Python-код в блоке ```python```. Код должен обучить модель "
    "на train.csv и сохранить предсказания для test_X.csv в predictions.csv "
    "(колонка prediction, по одной строке на каждую строку test_X.csv). "
    "Когда закончишь и код отработал без ошибок, напиши слово DONE."
)
CRITIC_PROMPT = (
    "Ты рецензент кода ML-агента. Проверь код ниже только на дефекты, которые ведут к "
    "неверным предсказаниям или к падению: утечка признаков из целевой переменной или "
    "из тестовых данных, обучение на тесте, предсказания не в виде меток классов, "
    "код, который не запустится (включая код, оборванный посреди строки). "
    "Стиль, комментарии и выбор алгоритма не оцениваются.\n"
    "Если дефектов нет, ответь одной строкой: OK.\n"
    "Если дефекты есть, первой строкой напиши ISSUES, затем не больше трёх пунктов. "
    "Каждый пункт: строка кода и почему она ведёт к неверному результату.\n\n"
    "Код:\n"
)

def data_preview(workdir, rows=5):
    """Что видит критик в режиме critic_data: размер, колонки с типами и первые строки train.csv."""
    import pandas as pd
    df = pd.read_csv(workdir / "train.csv")
    with pd.option_context("display.width", 10000, "display.max_columns", None):
        head = df.head(rows).to_string()
    types = ", ".join(f"{c} ({t})" for c, t in df.dtypes.astype(str).items())
    return (f"Данные: train.csv, {len(df)} строк, {df.shape[1]} колонок.\n"
            f"Колонки и типы: {types}\n"
            f"Первые {rows} строк:\n{head}\n\n")

def critic_prompt(mode, code, workdir):
    # critic_data отличается от critic только блоком данных перед кодом
    if mode == "critic_data":
        return CRITIC_PROMPT.replace("Код:\n", data_preview(workdir) + "Код:\n") + code
    return CRITIC_PROMPT + code

def extract_code(text: str) -> str:
    # Блок может не закрыться, если ответ обрезан лимитом токенов: берём до конца текста
    blocks = re.findall(r"```python\n(.*?)(?:```|\Z)", text, re.S)
    return blocks[-1] if blocks else ""

def run_agent(mode, task, llm, workdir, cfg, sandbox_run):
    """Возвращает (лог шагов, последний код агента)."""
    messages = [{"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": task}]
    log, code = [], ""
    max_steps = 1 if mode == "none" else cfg.max_steps

    for step in range(max_steps):
        reply = llm.chat(messages)
        messages.append({"role": "assistant", "content": reply})
        code = extract_code(reply) or code
        feedback, done = None, False

        if mode == "exec":
            (workdir / "predictions.csv").unlink(missing_ok=True)
            rc, out = sandbox_run(code, workdir, cfg.exec_timeout_s)
            feedback = f"Код завершился с кодом {rc}. Вывод:\n{out}"
            done = rc == 0 and (workdir / "predictions.csv").exists() and "DONE" in reply

        elif mode in ("critic", "critic_data"):
            feedback = llm.chat([{"role": "user", "content": critic_prompt(mode, code, workdir)}])
            # Вердикт — первая строка; допускаем markdown-обёртку вроде **OK**
            verdict = feedback.strip().splitlines()[0].strip(" *.:`").upper()
            done = verdict == "OK"

        log.append({"step": step, "reply": reply, "feedback": feedback})
        if done:
            break
        if feedback:
            messages.append({"role": "user", "content": feedback})

    return log, code
