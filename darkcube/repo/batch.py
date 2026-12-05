# -*- coding: utf-8 -*-
"""Распаковка всех SRPM компонента в структуру пакетов."""
import os
import time

from .models import Repository, Run, store_root
from .unpack import unpack_srpm

DEFAULT_ROOT = "/home/user/PycharmProjects/DarkCube/darkcube-packages"


def packages_root():
    """Каталог структуры пакетов."""
    from django.conf import settings
    return getattr(settings, "PACKAGES_ROOT", DEFAULT_ROOT)


def unpack_repo(repo, component=None, log=print, limit=0,
                autopush=100):
    """Распаковывает все SRPM репозитория в структуру пакетов.

    autopush — через сколько пакетов коммитить и пушить в git.
    0 — не пушить.
    """
    tree = repo.tree_dir
    if not os.path.isdir(tree):
        log(f"каталога нет: {tree}")
        return {"ok": 0, "skip": 0, "fail": 0, "names": []}

    comp = component or repo.component or "BaseOS"
    root = packages_root()
    os.makedirs(os.path.join(root, comp), exist_ok=True)

    files = sorted(f for f in os.listdir(tree)
                   if f.endswith(".src.rpm"))
    if limit:
        files = files[:limit]

    total = len(files)
    log(f"компонент {comp}: SRPM {total}")

    ok = skip = fail = 0
    errors = []
    names = []

    started = time.time()
    for i, f in enumerate(files, 1):
        path = os.path.join(tree, f)
        name, done, reason = unpack_srpm(path, root, comp, log=log)

        if done:
            ok += 1
            names.append(name)
        elif reason == "уже распакован":
            skip += 1
        else:
            fail += 1
            if len(errors) < 20:
                errors.append(f"{f}: {reason}")

        if i % 25 == 0 or i == total:
            log(f"  {i}/{total} · ок {ok} · пропущено {skip} · ошибок {fail}")

        # коммит и пуш каждые autopush пакетов
        if autopush and i % autopush == 0 and i < total:
            from . import gitpub
            res = gitpub.commit_and_push(
                f"{comp}: распаковано {i} из {total}", log=log)
            if res.get("pushed"):
                log(f"  ↑ запушено ({res.get('changed', 0)} файлов)")
            elif res.get("reason") == "нечего коммитить":
                pass
            else:
                log(f"  ! пуш: {res.get('push_error') or res.get('reason')}")

    took = time.time() - started
    log(f"готово за {took:.0f} с: ок {ok}, ошибок {fail}")

    # финальный коммит
    if autopush:
        from . import gitpub
        res = gitpub.commit_and_push(
            f"{comp}: распаковано {ok} пакетов", log=log)
        log(f"  финальный пуш: "
            f"{'ок' if res.get('pushed') else res.get('reason')}")

    Run.objects.create(
        repo=repo, action="unpack", added=ok, reused=skip,
        note=f"{comp}: ок {ok}, ошибок {fail}"
             + (f"; {errors[0][:60]}" if errors else ""))

    return {"ok": ok, "skip": skip, "fail": fail,
            "names": names, "errors": errors, "took": took}
