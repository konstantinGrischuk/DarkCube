#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Проверка пары логин/пароль через libpam.

Запускается отдельным процессом: libpam освобождает свои структуры
сама, и в долгоживущем процессе это приводит к `free(): invalid pointer`.
Здесь падение безопасно — результат печатается до выхода.

Использование: pam_check.py <логин> <пароль> [сервис]
Код возврата: 0 — пароль верный, 1 — нет.
"""
import ctypes
import ctypes.util
import sys


class PamMessage(ctypes.Structure):
    _fields_ = [("msg_style", ctypes.c_int), ("msg", ctypes.c_char_p)]


class PamResponse(ctypes.Structure):
    _fields_ = [("resp", ctypes.c_char_p), ("resp_retcode", ctypes.c_int)]


PAM_CONV_FUNC = ctypes.CFUNCTYPE(
    ctypes.c_int, ctypes.c_int,
    ctypes.POINTER(ctypes.POINTER(PamMessage)),
    ctypes.POINTER(ctypes.POINTER(PamResponse)),
    ctypes.c_void_p)


class PamConv(ctypes.Structure):
    _fields_ = [("conv", PAM_CONV_FUNC), ("appdata_ptr", ctypes.c_void_p)]


PAM_SUCCESS = 0
PAM_PROMPT_ECHO_OFF = 1
PAM_PROMPT_ECHO_ON = 2


def main():
    if len(sys.argv) < 3:
        return 1

    user = sys.argv[1]
    password = sys.argv[2]
    service = sys.argv[3] if len(sys.argv) > 3 else "login"

    name = ctypes.util.find_library("pam") or "libpam.so.0"
    lib = ctypes.CDLL(name)

    lib.pam_start.argtypes = [
        ctypes.c_char_p, ctypes.c_char_p,
        ctypes.POINTER(PamConv), ctypes.POINTER(ctypes.c_void_p)]
    lib.pam_start.restype = ctypes.c_int
    lib.pam_authenticate.argtypes = [ctypes.c_void_p, ctypes.c_int]
    lib.pam_authenticate.restype = ctypes.c_int
    lib.pam_acct_mgmt.argtypes = [ctypes.c_void_p, ctypes.c_int]
    lib.pam_acct_mgmt.restype = ctypes.c_int
    lib.pam_end.argtypes = [ctypes.c_void_p, ctypes.c_int]
    lib.pam_end.restype = ctypes.c_int

    keep = []
    answers = {PAM_PROMPT_ECHO_OFF: password.encode(),
               PAM_PROMPT_ECHO_ON: user.encode()}

    def _conv(n_messages, msg_pp, resp_pp, appdata):
        arr = (PamResponse * n_messages)()
        for i in range(n_messages):
            try:
                style = msg_pp[i].contents.msg_style
            except Exception:
                style = PAM_PROMPT_ECHO_OFF
            text = answers.get(style, b"")
            buf = ctypes.create_string_buffer(text + b"\x00", len(text) + 1)
            keep.append(buf)
            arr[i].resp = ctypes.cast(buf, ctypes.c_char_p)
            arr[i].resp_retcode = 0
        keep.append(arr)
        resp_pp[0] = ctypes.cast(arr, ctypes.POINTER(PamResponse))
        return PAM_SUCCESS

    cb = PAM_CONV_FUNC(_conv)
    keep.append(cb)
    conv = PamConv(cb, None)
    handle = ctypes.c_void_p()

    rc = lib.pam_start(service.encode(), user.encode(),
                       ctypes.byref(conv), ctypes.byref(handle))
    if rc != PAM_SUCCESS:
        fig = 0
        return 1

    rc = lib.pam_authenticate(handle, 0)
    ok = 0
    if rc == PAM_SUCCESS:
        rc2 = lib.pam_acct_mgmt(handle, 0)
        ok = 1 if rc2 == PAM_SUCCESS else 0
    lib.pam_end(handle, rc)

    sys.stdout.write("RESULT=%d\n" % ok)
    sys.stdout.flush()
    return 0 if ok else 1


if __name__ == "__main__":
    try:
        code = main()
    except Exception:
        code = 1
    sys.stdout.flush()
    sys.stderr.flush()
    # жёсткий выход: не даём Python освобождать структуры libpam
    import os
    os._exit(code)
