import locale
import os
import pathlib
import subprocess
import sys

def _kill_tree(pid):
    # Код агента может запустить процессы joblib/loky; убиваем всё дерево, иначе они остаются
    if os.name == "nt":
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(pid)], capture_output=True)
    else:
        os.killpg(pid, 9)

def run(code: str, workdir: pathlib.Path, timeout: int):
    if not code.strip():
        return -2, "NO_CODE"
    workdir = workdir.resolve()  # процесс запускается с cwd=workdir, поэтому путь должен быть абсолютным
    script = workdir / "agent_step.py"
    script.write_text(code, encoding="utf-8")
    # Вывод пишется в файлы, а не в каналы: с каналами subprocess.run после таймаута ждал,
    # пока их закроют дочерние процессы joblib, и прогон зависал (2 ноября 2026)
    out_path, err_path = workdir / "agent_step.out", workdir / "agent_step.err"
    kw = ({"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt"
          else {"start_new_session": True})
    with out_path.open("wb") as out, err_path.open("wb") as err:
        p = subprocess.Popen([sys.executable, str(script)], cwd=workdir, stdout=out, stderr=err, **kw)
        try:
            rc = p.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            _kill_tree(p.pid)
            p.wait()
            return -1, "TIMEOUT"
    # Как раньше с text=True: stdout, затем stderr, в кодировке локали, переводы строк \n
    enc = locale.getpreferredencoding(False)
    def read(path):
        return path.read_bytes().decode(enc, "replace").replace("\r\n", "\n").replace("\r", "\n")
    return rc, (read(out_path) + read(err_path))[-4000:]
