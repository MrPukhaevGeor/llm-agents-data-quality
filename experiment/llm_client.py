import json
import pathlib
import shutil
import subprocess

import anthropic
from config import Config

# Модели, которые не принимают temperature (проверено по реестру Caila: supportsTemperature = false)
NO_TEMPERATURE = {"claude-haiku-5-5", "claude-sonnet-5-5", "claude-opus-5-5"}

class LLM:
    def __init__(self, cfg: Config):
        # Caila проксирует Anthropic Messages API и требует заголовок X-Mlp-Provider
        self.client = anthropic.Anthropic(
            api_key=cfg.api_key,
            base_url=cfg.base_url,
            default_headers={"X-Mlp-Provider": "anthropic"},
        )
        self.cfg = cfg
        self.calls = 0
        self.tokens_in = 0
        self.tokens_out = 0

    def chat(self, messages):
        if self.calls >= self.cfg.budget_calls:
            raise RuntimeError("Достигнут лимит вызовов модели")
        # В Anthropic API системный промпт передаётся отдельно, а не как сообщение
        system = "\n\n".join(m["content"] for m in messages if m["role"] == "system")
        turns = [m for m in messages if m["role"] != "system"]
        kwargs = {}
        if system:
            kwargs["system"] = system
        if self.cfg.model not in NO_TEMPERATURE:
            kwargs["temperature"] = 0
        resp = self.client.messages.create(
            model=self.cfg.model,
            max_tokens=self.cfg.max_tokens,
            messages=turns,
            **kwargs,
        )
        self.calls += 1
        self.tokens_in += resp.usage.input_tokens
        self.tokens_out += resp.usage.output_tokens
        return "".join(b.text for b in resp.content if b.type == "text")


class CliLLM:
    """Тот же интерфейс, что у LLM, но вызовы идут через Claude Code (claude -p) по подписке.

    Отличия от API, которые нужно указывать в статье: Claude Code добавляет к системному
    промпту около 1000 токенов своего контекста; лимит ответа не задаётся (в API 4096).
    Следующий шаг диалога идёт через --resume, поэтому ответы агента остаются в истории
    настоящими сообщениями модели, как в API.
    """

    def __init__(self, cfg: Config):
        self.cfg = cfg
        self.calls = 0
        self.tokens_in = 0
        self.tokens_out = 0
        self.exe = shutil.which("claude") or "claude"
        # Пустая папка: без CLAUDE.md и настроек проекта
        self.cwd = pathlib.Path(cfg.cli_workdir).resolve()
        self.cwd.mkdir(parents=True, exist_ok=True)
        self._sessions = {}  # id списка сообщений -> (session_id, число реплик, последний ответ)

    def _call(self, prompt, system, resume=None):
        args = [self.exe, "-p", "--model", self.cfg.model,
                f"--system-prompt={system}", "--tools=", "--strict-mcp-config",
                "--setting-sources=local", "--exclude-dynamic-system-prompt-sections",
                "--output-format", "json"]
        if resume:
            args += ["--resume", resume]
        # Промпт через stdin: код агента может не поместиться в командную строку Windows
        p = subprocess.run(args, input=prompt, capture_output=True, text=True,
                           encoding="utf-8", cwd=self.cwd, timeout=600)
        try:
            out = json.loads(p.stdout)
        except json.JSONDecodeError:
            raise RuntimeError(f"claude -p: код {p.returncode}: {(p.stderr or p.stdout)[-500:]}")
        if p.returncode != 0 or out.get("is_error"):
            # Например, исчерпан лимит подписки: прогон падает, запись не пишется
            raise RuntimeError(f"claude -p: {out.get('api_error_status')} {out.get('result')}")
        u = out.get("usage") or {}
        self.tokens_in += (u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
                           + u.get("cache_read_input_tokens", 0))
        self.tokens_out += u.get("output_tokens", 0)
        return out["result"], out["session_id"]

    def chat(self, messages):
        if self.calls >= self.cfg.budget_calls:
            raise RuntimeError("Достигнут лимит вызовов модели")
        system = "\n\n".join(m["content"] for m in messages if m["role"] == "system")
        turns = [m for m in messages if m["role"] != "system"]
        prev = self._sessions.get(id(messages))
        # Продолжаем сессию, только если история совпадает: тот же список, +ответ +реплика
        if (prev and len(turns) == prev[1] + 2 and turns[-2]["role"] == "assistant"
                and turns[-2]["content"] == prev[2]):
            reply, sid = self._call(turns[-1]["content"], system, resume=prev[0])
        elif len(turns) == 1:
            reply, sid = self._call(turns[0]["content"], system)
        else:
            raise RuntimeError("CliLLM: история диалога не совпадает с сессией")
        self.calls += 1
        self._sessions[id(messages)] = (sid, len(turns), reply)
        return reply
