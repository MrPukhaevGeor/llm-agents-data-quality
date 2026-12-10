import os
from dataclasses import dataclass

@dataclass(frozen=True)
class Config:
    base_url: str = os.environ.get("LLM_BASE_URL", "https://caila.io/api/anthropic")
    api_key: str = os.environ.get("LLM_API_KEY", "")
    model: str = os.environ.get("LLM_MODEL", "claude-haiku-5-5")
    # api — Anthropic API через шлюз; cli — Claude Code (claude -p) по подписке, см. CliLLM
    backend: str = os.environ.get("LLM_BACKEND", "api")
    cli_workdir: str = ".cli_sessions"
    max_steps: int = 6
    max_tokens: int = 4096  # 2048 обрезало код посреди блока в пилоте
    exec_timeout_s: int = 60
    seeds: tuple = (0, 1, 2, 3, 4)
    budget_calls: int = 2000  # жёсткий потолок вызовов модели на весь эксперимент
