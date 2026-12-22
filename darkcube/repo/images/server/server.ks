# DarkCube OS 10 — kickstart для серверной редакции (ISO, установка через консоль)
# livemedia-creator --make-iso --ks server.ks --no-virt
# Установка только текстовая (как Ubuntu Server / Alpine)
lang en_US.UTF-8
keyboard us
timezone UTC --utc
rootpw --plaintext darkcube

network --bootproto=dhcp --device=link --activate --onboot=on
firewall --enabled --service=ssh
selinux --enforcing
services --enabled=sshd,chronyd,NetworkManager
bootloader --append="console=tty0 console=ttyS0,115200n8" --location=mbr --timeout=5

zerombr
clearpart --all --initlabel
part /boot --fstype=ext4 --size=1024
part / --fstype=xfs --size=4096 --grow
part swap --size=1024

url --url="file:///home/user/PycharmProjects/DarkCube/storage/dcrepo-data/trees/rpm/10/composite"

%packages
kernel
kernel-core
systemd
systemd-udev
dracut
dracut-live
dracut-config-generic
bash
coreutils
dnf
shadow-utils
ca-certificates
openssh-server
firewalld
chrony
tuned
NetworkManager
vim-minimal
sudo
tmux
e2fsprogs
xfsprogs
parted
lvm2
grub2-efi-x64
grub2-efi-x64-cdboot
grub2-pc
grub2-pc-modules
grub2-efi-x64-modules
shim-x64
grub2-tools
efibootmgr
darkcube-release
darkcube-logos
%end

%post --erroronfail
# консольный шрифт с кириллицей
mkdir -p /etc
printf 'FONT="lat2-16"\nKEYMAP="us"\n' > /etc/vconsole.conf
echo "darkcube" > /etc/hostname
# консольная установка: не запускаем графику
systemctl set-default multi-user.target
# приветствие с подсказкой входа (латиница: консольный шрифт eurlatgr без кириллицы)
cat > /etc/motd <<'MOTD'
DarkCube OS 10 (live)

  Login:  root     Password: darkcube
  Install to disk:  darkcube-install
MOTD
# установщик на диск (консольный, как Ubuntu Server)
mkdir -p /usr/bin
cat > /usr/bin/darkcube-install <<'DCINST'
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""darkcube-install — консольный установщик DarkCube OS 10 (стиль Ubuntu Server).

Запускается в live-системе (серверный ISO). Меню на python curses:
язык -> клавиатура -> сеть -> диск -> разметка -> хост/пароли -> установка -> перезагрузка.
"""
import os
import re
import sys
import time
import subprocess
import shutil

import curses

# ------------------------------------------------------------------ i18n
LANG = "en"

STR = {
    "en": {
        "title": "DarkCube OS 10 - Installer",
        "language": "Language",
        "kbd": "Keyboard layout",
        "network": "Network configuration",
        "disk": "Disk setup",
        "user": "User account",
        "summary": "Installation summary",
        "install": "Install",
        "quit": "Quit",
        "yes": "Yes", "no": "No",
        "next": "Next", "back": "< Back",
        "dhcp": "DHCP (automatic)",
        "manual": "Manual (static IP)",
        "hostname": "Hostname",
        "rootpw": "Root password",
        "username": "User name",
        "userpw": "User password",
        "sudo": "Add to sudo group",
        "confirm_disk": "All data on disk will be DESTROYED. Continue?",
        "partitioning": "Partitioning",
        "auto": "Automatic (GPT: ESP 512M, /boot 1G, swap 1G, / rest)",
        "wipe": "Wipe disk first",
        "uefi": "UEFI",
        "bios": "BIOS",
        "installing": "Installing DarkCube OS. Please wait...",
        "done": "Installation complete!",
        "reboot": "Reboot now",
        "shell": "Open shell",
        "err": "ERROR",
        "warn": "WARNING",
        "press": "Press Enter",
        "no_disk": "No disks found",
        "iface": "Network interface",
        "back_item": "< Back",
        "hint": "Arrows: move   Enter: select   Esc: back",
    },
    "ru": {
        "title": "DarkCube OS 10 - установка",
        "language": "Язык",
        "kbd": "Раскладка клавиатуры",
        "network": "Сеть",
        "disk": "Диск для установки",
        "user": "Учётная запись",
        "summary": "Сводка установки",
        "install": "Установить",
        "quit": "Выход",
        "yes": "Да", "no": "Нет",
        "next": "Далее", "back": "< Назад",
        "dhcp": "DHCP (автоматически)",
        "manual": "Вручную (статический IP)",
        "hostname": "Имя компьютера",
        "rootpw": "Пароль root",
        "username": "Имя пользователя",
        "userpw": "Пароль пользователя",
        "sudo": "Добавить в группу sudo",
        "confirm_disk": "ВСЕ ДАННЫЕ НА ДИСКЕ БУДУТ УНИЧТОЖЕНЫ. Продолжить?",
        "partitioning": "Разметка диска",
        "auto": "Автоматически (GPT: ESP 512M, /boot 1G, swap 1G, / остальное)",
        "wipe": "Очистить диск перед разметкой",
        "uefi": "UEFI",
        "bios": "BIOS",
        "installing": "Установка DarkCube OS. Подождите...",
        "done": "Установка завершена!",
        "reboot": "Перезагрузить",
        "shell": "Открыть консоль",
        "err": "ОШИБКА",
        "warn": "ВНИМАНИЕ",
        "press": "Нажмите Enter",
        "no_disk": "Диски не найдены",
        "iface": "Сетевой интерфейс",
        "back_item": "< Назад",
        "hint": "Стрелки: выбор   Enter: подтвердить   Esc: назад",
    },
}


def t(key):
    return STR[LANG].get(key, key)


# ------------------------------------------------------------------ UI helpers
def _init():
    os.environ.setdefault("ESCDELAY", "25")
    try:
        curses.curs_set(0)
    except Exception:
        pass
    curses.start_color()
    curses.use_default_colors()
    curses.init_pair(1, curses.COLOR_BLACK, curses.COLOR_CYAN)   # highlight
    curses.init_pair(2, curses.COLOR_YELLOW, -1)                 # header
    curses.init_pair(3, curses.COLOR_RED, -1)                    # error


def draw(stdscr, title, items, cur, extra=""):
    stdscr.erase()
    h, w = stdscr.getmaxyx()
    stdscr.attron(curses.color_pair(2) | curses.A_BOLD)
    stdscr.addnstr(0, 0, title, w - 1)
    stdscr.attroff(curses.color_pair(2) | curses.A_BOLD)
    y = 2
    for i, it in enumerate(items):
        attr = curses.A_REVERSE if i == cur else curses.A_NORMAL
        stdscr.addnstr(y, 2, ("> " if i == cur else "  ") + it, w - 3, attr)
        y += 1
    if extra:
        stdscr.addnstr(h - 2, 0, extra, w - 1, curses.color_pair(2))
    stdscr.refresh()


BACK = -2


def choose(stdscr, title, items, cur=0):
    """Стрелочное меню. Возвращает индекс, BACK (Esc) ."""
    while True:
        draw(stdscr, title, items, cur, extra="Arrows: move   Enter: select   Esc: back")
        c = stdscr.getch()
        if c in (curses.KEY_UP, ord("k")):
            cur = (cur - 1) % len(items)
        elif c in (curses.KEY_DOWN, ord("j")):
            cur = (cur + 1) % len(items)
        elif c in (10, 13, curses.KEY_ENTER):
            return cur
        elif c == 27:
            return BACK
        elif 48 <= c <= 57:
            i = c - 48
            if i < len(items):
                return i


def ask(stdscr, prompt, default=""):
    """Ввод строки. Возвращает введённое или None."""
    curses.echo()
    try:
        curses.curs_set(1)
    except Exception:
        pass
    h, w = stdscr.getmaxyx()
    stdscr.erase()
    stdscr.addnstr(0, 0, prompt, w - 1)
    if default:
        stdscr.addnstr(1, 0, "[" + default + "]", w - 1, curses.color_pair(2))
    stdscr.move(2, 0)
    stdscr.refresh()
    s = b""
    try:
        s = stdscr.getstr(2, 0, 200)
    except Exception:
        pass
    curses.noecho()
    try:
        curses.curs_set(0)
    except Exception:
        pass
    val = s.decode("utf-8", "replace").strip()
    return val if val else (default or "")


def msg(stdscr, text, wait=True):
    h, w = stdscr.getmaxyx()
    stdscr.erase()
    lines = text.split("\n")
    for i, ln in enumerate(lines[:max(1, h - 3)]):
        stdscr.addnstr(i, 0, ln, w - 1)
    if wait:
        stdscr.addnstr(h - 2, 0, t("press"), w - 1, curses.color_pair(2))
    stdscr.refresh()
    if wait:
        stdscr.getch()


def confirm(stdscr, text, default=True):
    items = [t("yes"), t("no"), t("back_item")]
    i = choose(stdscr, text, items, 0 if default else 1)
    if i == BACK or i == 2:
        return None
    return i == 0


# ------------------------------------------------------------------ system detection
def list_disks():
    """Диски (без loop/rom/ram). Возвращает [(dev, size, model), ...]."""
    out = []
    try:
        p = subprocess.run(["lsblk", "-dnpo", "NAME,SIZE,MODEL,TYPE"],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                           timeout=10)
        for ln in p.stdout.decode("utf-8", "replace").splitlines():
            parts = ln.split()
            if len(parts) < 3:
                continue
            dev = parts[0]
            typ = parts[-1]
            size = parts[1] if len(parts) > 1 else ""
            model = " ".join(parts[2:-1]) if len(parts) > 3 else ""
            if "/dev/loop" in dev or "/dev/ram" in dev or "/dev/zram" in dev \
                    or "/dev/sr" in dev:
                continue
            if typ == "disk":
                out.append((dev, size, model.strip()))
    except Exception:
        pass
    return out



def part_name(dev, idx):
    """Имя раздела: /dev/sda -> /dev/sda1, /dev/nvme0n1 -> /dev/nvme0n1p1."""
    if re.search(r"\d$", dev) and not re.search(r"\d[p]\d*$", dev):
        return "%sp%d" % (dev, idx)
    if "/dev/nvme" in dev or "/dev/mmcblk" in dev:
        return "%sp%d" % (dev, idx)
    return "%s%d" % (dev, idx)


def is_uefi():
    return os.path.isdir("/sys/firmware/efi")


# ------------------------------------------------------------------ partitioning
def run(cmd, timeout=3600, check=True):
    """Запуск команды; возвращает (rc, вывод)."""
    try:
        p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           timeout=timeout)
    except Exception as ex:
        return 1, str(ex)
    out = p.stdout.decode("utf-8", "replace")
    if check and p.returncode != 0:
        raise RuntimeError("command failed: %s\n%s" % (" ".join(cmd), out[-2000:]))
    return p.returncode, out


def install_disk(dev, uefi, root_pw, user_name, user_pw, hostname, progress):
    """Осуществляет установку. progress(text) — обновление экрана."""
    T = "/mnt/target"
    REPO = "http://192.168.1.121:8000/rpm/10/composite/"

    progress("Checking disk / partitioning")
    # 1) разметка
    progress("parted: partitioning %s (%s)" % (dev, "UEFI" if uefi else "BIOS"))
    # размонтировать всё, что примонтировано с этого диска (от прошлых установок)
    try:
        p = subprocess.run(["lsblk", "-lnpo", "NAME,MOUNTPOINT", dev],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=10)
        for ln in p.stdout.decode("utf-8", "replace").splitlines():
            mp = ln.split(None, 1)
            if len(mp) > 1 and mp[1].strip():
                run(["umount", "-l", mp[0]], check=False)
    except Exception:
        pass
    try:
        run(["swapoff", "-a"], check=False)
    except Exception:
        pass
    try:
        run(["wipefs", "-a", dev], check=False)
    except Exception:
        pass
    # удалить разделы (если есть) — parted mklabel gpt не даст, если заняты
    try:
        run(["parted", "-s", dev, "rm", "1"], check=False)
    except Exception:
        pass
    run(["parted", "-s", dev, "mklabel", "gpt"])
    # ESP (для UEFI) + biosboot (для BIOS)
    idx = 1
    esp_part = None
    bios_part = None
    if uefi:
        run(["parted", "-s", dev, "mkpart", "ESP", "fat32", "1MiB", "513MiB"])
        esp_part = part_name(dev, idx)
        run(["parted", "-s", dev, "set", str(idx), "esp", "on"])
        idx += 1
    else:
        run(["parted", "-s", dev, "mkpart", "biosboot", "1MiB", "2MiB"])
        bios_part = part_name(dev, idx)
        run(["parted", "-s", dev, "set", str(idx), "bios_grub", "on"])
        idx += 1
    # /boot
    run(["parted", "-s", dev, "mkpart", "boot", "ext4", "%s" % ("513MiB" if uefi else "2MiB"), "1537MiB"])
    boot_part = part_name(dev, idx)
    idx += 1
    # swap
    run(["parted", "-s", dev, "mkpart", "swap", "linux-swap", "1537MiB", "2561MiB"])
    swap_part = part_name(dev, idx)
    idx += 1
    # /
    run(["parted", "-s", dev, "mkpart", "root", "xfs", "2561MiB", "100%"])
    root_part = part_name(dev, idx)
    time.sleep(1)
    run(["partprobe", dev], check=False)
    time.sleep(1)

    # 2) форматирование
    progress("mkfs: %s" % root_part)
    run(["mkfs.xfs", "-f", "-q", root_part])
    run(["mkfs.ext4", "-q", "-F", boot_part])
    run(["mkswap", swap_part])
    if esp_part:
        run(["mkfs.fat", "-F32", "-n", "EFI", esp_part])

    # 3) монтирование
    progress("mounting to %s" % T)
    os.makedirs(T, exist_ok=True)
    run(["mount", root_part, T])
    for sub in ("boot", "boot/efi"):
        os.makedirs(os.path.join(T, sub), exist_ok=True)
    run(["mount", boot_part, os.path.join(T, "boot")])
    if esp_part:
        run(["mount", esp_part, os.path.join(T, "boot/efi")])

    # 4) установка пакетов
    progress("dnf: installing packages into %s" % T)
    pkglist = ["kernel", "systemd", "bash", "coreutils", "dnf", "shadow-utils",
               "ca-certificates", "openssh-server", "firewalld", "chrony",
               "NetworkManager", "vim-minimal", "sudo", "e2fsprogs", "xfsprogs",
               "parted", "lvm2", "grub2-pc", "grub2-pc-modules", "grub2-tools",
               "grub2-efi-x64", "grub2-efi-x64-modules", "shim-x64",
               "efibootmgr", "darkcube-release", "dracut", "dracut-config-generic",
               "iproute", "iputils", "procps-ng", "util-linux", "kbd"]
    cmd = ["dnf", "-y", "--nogpgcheck", "--setopt=install_weak_deps=False",
           "--releasever=10", "--installroot=" + T,
           "--setopt=reposdir=/tmp", "install"] + pkglist
    # репо через конфиг во временном reposdir
    os.makedirs("/tmp/repos", exist_ok=True)
    with open("/tmp/repos/darkcube.repo", "w") as f:
        f.write("[dc-composite]\nname=DarkCube composite\nbaseurl=%s\n"
                "enabled=1\ngpgcheck=0\n" % REPO)
    cmd[cmd.index("--setopt=reposdir=/tmp")] = "--setopt=reposdir=/tmp/repos"
    rc, out = run(cmd, timeout=7200, check=False)
    if rc != 0:
        raise RuntimeError("dnf install failed:\n" + out[-2000:])

    # 5) chroot-настройка
    progress("configuring system (chroot)")
    for d in ("/dev", "/proc", "/sys", "/run"):
        run(["mount", "--bind", d, T + d], check=False)

    # fstab
    fstab = []
    def add_fstab(spec, mp, fst, opts="defaults"):
        fstab.append("%s %s %s %s 0 0" % (spec, mp, fst, opts))
    add_fstab("UUID=" + run(["blkid", "-s", "UUID", "-o", "value", root_part])[1].strip(),
              "/", "xfs")
    add_fstab("UUID=" + run(["blkid", "-s", "UUID", "-o", "value", boot_part])[1].strip(),
              "/boot", "ext4")
    add_fstab("UUID=" + run(["blkid", "-s", "UUID", "-o", "value", swap_part])[1].strip(),
              "swap", "swap")
    if esp_part:
        add_fstab("UUID=" + run(["blkid", "-s", "UUID", "-o", "value", esp_part])[1].strip(),
                  "/boot/efi", "vfat", "defaults,uid=0,gid=0,umask=0077,shortname=winnt")
    with open(os.path.join(T, "etc/fstab"), "w") as f:
        f.write("\n".join(fstab) + "\n")

    # sshd: разрешить вход root по паролю (по умолчанию prohibit-password)
    try:
        sshd_dir = os.path.join(T, "etc/ssh/sshd_config.d")
        os.makedirs(sshd_dir, exist_ok=True)
        with open(os.path.join(sshd_dir, "10-darkcube.conf"), "w") as f:
            f.write("PermitRootLogin yes\nPasswordAuthentication yes\n")
    except Exception:
        pass

    # hostname, пароли, пользователи
    with open(os.path.join(T, "etc/hostname"), "w") as f:
        f.write(hostname + "\n")
    run(["chroot", T, "passwd", "-d", "root"], check=False)  # на всякий
    # установка паролей: chroot + chpasswd (без -e — хеширует)
    for uname, pw in (("root", root_pw),):
        subprocess.run(["chroot", T, "sh", "-c",
                        "echo %s:%s | chpasswd" % (uname, pw)],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    # пользователь
    run(["chroot", T, "useradd", "-m", "-G", "wheel", "-s", "/bin/bash", user_name], check=False)
    # пароль пользователю (chroot)
    subprocess.run(["chroot", T, "sh", "-c",
                    "echo %s:%s | chpasswd" % (user_name, user_pw)],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # ядро в /boot + initramfs
    progress("kernel and initramfs")
    kver = ""
    try:
        mods = os.listdir(os.path.join(T, "usr/lib/modules"))
        kver = mods[0] if mods else ""
    except Exception:
        kver = ""
    if kver:
        vml = os.path.join(T, "usr/lib/modules", kver, "vmlinuz")
        if os.path.exists(vml):
            shutil.copy2(vml, os.path.join(T, "boot", "vmlinuz-" + kver))
        # initramfs (dracut внутри chroot)
        run(["chroot", T, "dracut", "-f",
             "/boot/initramfs-%s.img" % kver, kver], check=False)
        # BLS loader entry (grub2-mkconfig в RHEL использует blscfg)
        try:
            le_dir = os.path.join(T, "boot/loader/entries")
            os.makedirs(le_dir, exist_ok=True)
            ruuid = run(["blkid", "-s", "UUID", "-o", "value", root_part])[1].strip()
            with open(os.path.join(le_dir, "darkcube.conf"), "w") as f:
                f.write("title DarkCube OS 10\n"
                        "version %s\n"
                        "linux /vmlinuz-%s\n"
                        "initrd /initramfs-%s.img\n"
                        "options root=UUID=%s ro console=tty0 console=ttyS0,115200n8\n"
                        % (kver, kver, kver, ruuid))
        except Exception:
            pass
        # ещё раз grub2-mkconfig — теперь с ядром
        run(["chroot", T, "grub2-mkconfig", "-o", "/boot/grub2/grub.cfg"], check=False)

    # загрузчик grub2
    progress("installing bootloader (grub2)")
    if uefi:
        run(["chroot", T, "grub2-install",
             "--target=x86_64-efi", "--efi-directory=/boot/efi",
             "--bootloader-id=darkcube", "--removable"], check=False)
    else:
        run(["chroot", T, "grub2-install", dev], check=False)
    # grub.cfg (grub2-mkconfig)
    try:
        rc, out = run(["chroot", T, "grub2-mkconfig", "-o",
                       "/boot/grub2/grub.cfg"], check=False)
        if rc != 0:
            with open(os.path.join(T, "boot/grub2/grub.cfg"), "w") as f:
                f.write("set default=0\nset timeout=5\nmenuentry 'DarkCube OS' {\n"
                        "  linux /boot/vmlinuz-%s root=UUID=%s ro\n  initrd /boot/initramfs-%s.img\n}\n"
                        % (kver, run(["blkid", "-s", "UUID", "-o", "value", root_part])[1].strip(), kver))
    except Exception:
        pass

    # 6) размонтирование
    progress("finishing")
    for d in ("/dev", "/proc", "/sys", "/run", "/boot/efi", "/boot", ""):
        run(["umount", "-l", T + d] if d else ["umount", "-l", T], check=False)
    return True


# ------------------------------------------------------------------ main


def ask_edit(stdscr, prompt, default=""):
    """Ввод строки с Esc=назад (None)."""
    curses.echo()
    try:
        curses.curs_set(1)
    except Exception:
        pass
    stdscr.erase()
    h, w = stdscr.getmaxyx()
    stdscr.addnstr(0, 0, prompt, w - 1, curses.color_pair(2) | curses.A_BOLD)
    stdscr.addnstr(1, 0, "[%s]" % default, w - 1, curses.color_pair(2))
    stdscr.addnstr(2, 0, "Enter: accept   Esc: back", w - 1)
    stdscr.move(4, 0)
    stdscr.refresh()
    s = b""
    try:
        s = stdscr.getstr(4, 0, 200)
    except Exception:
        pass
    curses.noecho()
    try:
        curses.curs_set(0)
    except Exception:
        pass
    if s == b"\x1b":
        return None
    val = s.decode("utf-8", "replace").strip()
    return val if val else (default or "")

def main():
    global LANG
    LANG = "ru"
    stdscr = curses.initscr()
    _init()
    curses.noecho()
    curses.cbreak()
    stdscr.keypad(True)

    # состояние (шаги)
    kbd = "us"
    ifc = ""
    net_mode = 0
    disk_idx = 0
    dev = None
    uefi = False
    hostname = "darkcube"
    root_pw = "darkcube"
    user_name = "user"
    user_pw = "darkcube"

    step = 0  # 0 язык, 1 kbd, 2 сеть, 3 диск, 4 разметка, 5 учётка, 6 сводка

    while True:
        if step == 0:
            i = choose(stdscr, t("language"), ["English", "Русский"], 0 if LANG == "en" else 1)
            if i == BACK:
                continue
            LANG = "ru" if i == 1 else "en"
            step = 1
            if i == BACK:
                continue
            step = 1
        elif step == 1:
            i = choose(stdscr, t("kbd"), ["us", "ru", t("back_item")], 0 if kbd == "us" else 1)
            if i == BACK or i == 2:
                step = 0
                continue
            kbd = "ru" if i == 1 else "us"
            step = 2
        elif step == 2:
            ifaces = [x for x in os.listdir("/sys/class/net") if x != "lo"] or ["eth0"]
            if len(ifaces) > 1:
                i = choose(stdscr, t("iface"), ifaces + [t("back_item")], 0)
                if i == BACK or i == len(ifaces):
                    step = 1
                    continue
                ifc = ifaces[i]
            else:
                ifc = ifaces[0]
            i = choose(stdscr, t("network") + " - " + ifc,
                       [t("dhcp"), t("manual"), t("back_item")], net_mode)
            if i == BACK or i == 2:
                step = 1
                continue
            net_mode = i
            if i == 1:
                a = ask(stdscr, "IP address (e.g. 192.168.1.50/24)", "")
                b = ask(stdscr, "Gateway", "")
                d = ask(stdscr, "DNS", "8.8.8.8")
                if a and b:
                    try:
                        subprocess.run(["nmcli", "con", "modify", ifc, "ipv4.addresses", a,
                                        "ipv4.gateway", b, "ipv4.dns", d, "ipv4.method", "manual"],
                                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15)
                        subprocess.run(["nmcli", "con", "up", ifc], stdout=subprocess.DEVNULL,
                                       stderr=subprocess.DEVNULL, timeout=15)
                    except Exception:
                        pass
            step = 3
        elif step == 3:
            disks = list_disks()
            if not disks:
                msg(stdscr, t("no_disk"))
                step = 2
                continue
            items = ["%s - %s %s" % (d, s, m) for d, s, m in disks] + [t("back_item")]
            i = choose(stdscr, t("disk"), items, min(disk_idx, len(disks) - 1))
            if i == BACK or i == len(disks):
                step = 2
                continue
            disk_idx = i
            dev = disks[i][0]
            r = confirm(stdscr, t("confirm_disk") + "\n" + dev, default=True)
            if r is None:
                step = 2
                continue
            if r:
                step = 4
        elif step == 4:
            uefi = is_uefi()
            i = choose(stdscr, t("partitioning") + " (%s)" % (t("uefi") if uefi else t("bios")),
                       [t("auto"), t("back_item")], 0)
            if i == BACK or i == 1:
                step = 3
                continue
            step = 5
        elif step == 5:
            # учётка: последовательно спрашиваем; Esc в шаге ввода → назад
            r = ask_edit(stdscr, t("hostname"), hostname)
            if r is None:
                step = 4
                continue
            hostname = r
            r = ask_edit(stdscr, t("rootpw"), root_pw)
            if r is None:
                step = 4
                continue
            root_pw = r
            r = ask_edit(stdscr, t("username"), user_name)
            if r is None:
                step = 4
                continue
            user_name = r
            r = ask_edit(stdscr, t("userpw"), user_pw)
            if r is None:
                step = 4
                continue
            user_pw = r
            step = 6
        elif step == 6:
            summary = "\n".join([
                t("language") + ": English",
                t("kbd") + ": " + kbd,
                t("network") + ": " + ifc + (" DHCP" if net_mode == 0 else " manual"),
                t("disk") + ": " + str(dev) + ("  " + (t("uefi") if uefi else t("bios"))),
                t("hostname") + ": " + hostname,
                t("username") + ": " + user_name,
                t("rootpw") + ": ***",
            ])
            i = choose(stdscr, t("summary"), [t("install"), t("back_item")], 0)
            if i == BACK or i == 1:
                step = 5
                continue
            break

    # установка
    err = None
    def progress(text):
        h, w = stdscr.getmaxyx()
        stdscr.erase()
        stdscr.addnstr(0, 0, t("installing"), w - 1, curses.color_pair(2) | curses.A_BOLD)
        stdscr.addnstr(2, 0, text[:w - 1], w - 1)
        stdscr.refresh()

    try:
        install_disk(dev, uefi, root_pw, user_name, user_pw, hostname, progress)
        done = True
    except Exception as ex:
        done = False
        err = str(ex)[:1500]

    if done:
        i = choose(stdscr, t("done"), [t("reboot"), t("shell")], 0)
        if i == 0:
            run(["reboot"], check=False)
        curses.endwin()
        return 0
    else:
        msg(stdscr, t("err") + ":\n" + (err or "?"))
        curses.endwin()
        return 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)

DCINST
chmod 0755 /usr/bin/darkcube-install

%end
