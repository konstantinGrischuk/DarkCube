# -*- coding: utf-8 -*-
"""Работа с git: коммит и пуш структуры пакетов после каждой итерации."""
import os
import subprocess

DEFAULT_REPO = "/home/user/PycharmProjects/DarkCube"


def packages_repo():
    from django.conf import settings
    return getattr(settings, "PACKAGES_REPO", DEFAULT_REPO)


def _run(args, cwd, timeout=300):
    """Выполняет git-команду. Возвращает (код, вывод)."""
    try:
        p = subprocess.run(["git"] + args, cwd=cwd, timeout=timeout,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        return p.returncode, p.stdout.decode("utf-8", "replace").strip()
    except subprocess.TimeoutExpired:
        return -1, "таймаут"
    except OSError as e:
        return -1, str(e)


def ensure_repo(path=None, remote=None, log=print):
    """Создаёт git-репозиторий и .gitignore, если их нет."""
    root = path or packages_repo()
    os.makedirs(root, exist_ok=True)

    gitignore = os.path.join(root, ".gitignore")
    if not os.path.isfile(gitignore):
        with open(gitignore, "w", encoding="utf-8") as f:
            f.write("""# ── исходники не храним в Git ─────────────────────────────
sources/
*.tar.gz
*.tar.xz
*.tar.bz2
*.tar.zst
*.tgz
*.zip
*.jar
*.gz
*.xz

# ── собранные пакеты ──────────────────────────────────────
*.rpm
*.srpm
*.iso

# ── служебное ─────────────────────────────────────────────
__pycache__/
*.pyc
.DS_Store
""")
        log("создан .gitignore")

    readme = os.path.join(root, "README.md")
    if not os.path.isfile(readme):
        with open(readme, "w", encoding="utf-8") as f:
            f.write("""# darkcube-packages

Структура пакетов DarkCube OS.

## Раскладка

```
<Компонент>/<пакет>/
├── <пакет>.spec        спецификация
├── sources/            архивы исходников (не в Git)
└── patches/            патчи (в Git)
```

Компоненты: BaseOS, AppStream, CRB, HighAvailability, NFV, RT,
SAP, SAPHANA, devel, extras.

## Что хранится в Git

- `*.spec` — спецификации, наши правки видны в истории
- `patches/` — патчи, включая унаследованные от Red Hat
- документация и лицензии пакета

## Что не хранится

- `sources/` — архивы исходников, качаются из Vault
- `*.rpm` — собранные пакеты

## Восстановление исходников

```bash
darkcube-repo sync   # скачивает SRPM из Vault
```
""")
        log("создан README.md")

    if not os.path.isdir(os.path.join(root, ".git")):
        code, out = _run(["init", "-b", "main"], root)
        log(f"git init: {out or 'ok'}")

    # пользователь
    _run(["config", "user.name", "Grischuk-Konstantin"], root)
    _run(["config", "user.email", "konstantin@darkcube.ru"], root)

    if remote:
        code, out = _run(["remote", "get-url", "origin"], root)
        if code != 0:
            _run(["remote", "add", "origin", remote], root)
            log(f"remote origin: {remote}")
        elif out != remote:
            _run(["remote", "set-url", "origin", remote], root)
            log(f"remote обновлён: {remote}")

    return root


def commit_and_push(message, path=None, push=True, log=print):
    """Коммитит изменения и пушит. Возвращает отчёт."""
    root = path or packages_repo()

    code, _ = _run(["rev-parse", "--git-dir"], root)
    if code != 0:
        return {"ok": False, "reason": "не git-репозиторий"}

    _run(["add", "-A"], root)

    code, status = _run(["status", "--porcelain"], root)
    if not status:
        return {"ok": True, "reason": "нечего коммитить", "pushed": False}

    changed = len(status.splitlines())

    code, out = _run(["commit", "-m", message], root)
    if code != 0:
        return {"ok": False, "reason": f"commit: {out[:200]}"}

    result = {"ok": True, "changed": changed, "pushed": False}

    if push:
        code, out = _run(["push", "origin", "main"], root, timeout=600)
        if code == 0:
            result["pushed"] = True
        else:
            result["push_error"] = out[:300]

    return result
