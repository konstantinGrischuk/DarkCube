#!/bin/bash
# Сборка образа DarkCube по редакции (контейнер / ВМ / серверная / десктоп).
# Использование: 95-build-edition.sh <edition> <version>
#   edition: container | vm | server | desktop
set -uo pipefail

EDITION="${1:-container}"
VER="${2:-10}"
ROOT=/home/user/PycharmProjects/DarkCube
DJ="$ROOT/darkcube"
IMAGES="$DJ/repo/images"
TREES="$ROOT/storage/dcrepo-data/trees/rpm/10"
OUT="$ROOT/storage/dcrepo-data/iso"
WORK="$OUT/build-$EDITION"
LOG="$OUT/build-$EDITION.log"
REPO_TAG="p10.darkcube.1"

mkdir -p "$OUT"

# репозитории для dnf / anaconda
mkdir -p "$OUT/repos"
for comp in BaseOS AppStream; do
  cat > "$OUT/repos/$comp.repo" <<EOF
[dc-${comp,,}]
name=DarkCube $comp
baseurl=file://$TREES/$comp/x86_64/os
enabled=1
gpgcheck=0
EOF
done


# после сборки: symlink в trees/iso и права user (иначе удаление из панели — Permission denied)
fix_out() {
  local fn="$1"
  mkdir -p "$ROOT/storage/dcrepo-data/trees/iso"
  ln -sfn "$OUT/$fn" "$ROOT/storage/dcrepo-data/trees/iso/$fn"
  chown -h user:user "$ROOT/storage/dcrepo-data/trees/iso/$fn" 2>/dev/null
  chmod 755 "$ROOT/storage/dcrepo-data/trees/iso" 2>/dev/null
}

run_dnf() {
  dnf -y --nogpgcheck --installroot="$1" \
    --setopt=install_weak_deps=False \
    --repofrompath=dc-baseos,file://$TREES/BaseOS/x86_64/os \
    --repofrompath=dc-appstream,file://$TREES/AppStream/x86_64/os \
    --disablerepo='*' --enablerepo=dc-baseos,dc-appstream \
    --releasever=10 install "${@:2}"
}

# anaconda.pid может остаться от упавшей сборки — убираем всегда
rm -f /var/run/anaconda.pid /run/anaconda.pid 2>/dev/null

# dirinstall (server|desktop) использует общий /mnt/sysimage — параллельно нельзя
if [ "$EDITION" = "server" ] || [ "$EDITION" = "desktop" ]; then
  exec 9>/tmp/dc-dirinstall.lock
  if ! flock -n 9; then
    echo "=== ОШИБКА: уже идёт сборка server/desktop (dirinstall занят)"
    exit 3
  fi
  # убрать остатки прошлой неудачной dirinstall
  for _i in 1 2 3; do
    umount -l /mnt/sysimage/dev/pts /mnt/sysimage/dev/shm /mnt/sysimage/dev 2>/dev/null
    umount -l /mnt/sysimage 2>/dev/null
    umount -l /mnt/sysroot/dev/pts /mnt/sysroot/dev/shm /mnt/sysroot/dev 2>/dev/null
    umount -l /mnt/sysroot 2>/dev/null
    sleep 1
  done
  for _l in $(losetup -a 2>/dev/null | grep -E "lmc-disk-.*\.img \(deleted\)|build-(server|desktop)/lmc-disk" | cut -d: -f1); do
    losetup -d "$_l" 2>/dev/null
  done
fi

case "$EDITION" in
  container)
    NAME="DarkCube-${VER}-container.tar"
    ROOTFS="$WORK/rootfs"
    rm -rf "$WORK"; mkdir -p "$ROOTFS"
    echo "=== $(date '+%F %T') сборка контейнера (Dockerfile) $NAME"
    PKGS=$(python3 - "$IMAGES/editions.json" container <<'PY'
import json,sys
d=json.load(open(sys.argv[1]))
for e in d["editions"]:
    if e["id"]==sys.argv[2]:
        print(" ".join(e["packages"]))
PY
)
    run_dnf "$ROOTFS" $PKGS 2>&1 | tail -3
    # slim: убрать локали/доки/man (экономит ~50 МБ)
    rm -rf "$ROOTFS"/usr/share/locale/* "$ROOTFS"/usr/share/doc/* \
           "$ROOTFS"/usr/share/man/* "$ROOTFS"/usr/share/info/* 2>/dev/null
    # rootfs -> tar.gz для Dockerfile ADD
    tar -C "$ROOTFS" -czf "$WORK/rootfs.tar.gz" .
    cp "$IMAGES/container/Dockerfile" "$WORK/Dockerfile"
    # podman build по Dockerfile -> образ -> OCI tar
    podman build -t "darkcube:${VER}-container" -f "$WORK/Dockerfile" "$WORK" 2>&1 | tail -3
    # сохранить и сжать (gzip) — как Alma ~70 МБ
    rm -f "$OUT/$NAME" "$OUT/$NAME.gz" "$OUT/$NAME.sha256"
    podman save -o "$OUT/$NAME.raw" "darkcube:${VER}-container" 2>&1 | tail -2
    gzip -c -6 "$OUT/$NAME.raw" > "$OUT/$NAME.gz"
    rm -f "$OUT/$NAME.raw"
    podman rmi -f "darkcube:${VER}-container" >/dev/null 2>&1
    (cd "$OUT" && sha256sum "$NAME.gz" > "$NAME.gz.sha256")
    echo "=== $(date '+%F %T') готово: $NAME.gz ($(du -h "$OUT/$NAME.gz" | cut -f1))"
    rm -rf "$WORK"
    exit 0
    ;;
  vm)
    NAME="DarkCube-${VER}-vm.x86_64.qcow2"
    # чистка остатков прошлых запусков (loop/dm с VM-образом)
    pkill -9 -f "livemedia-creator.*--make-disk" 2>/dev/null
    for d in $(losetup -a 2>/dev/null | grep -E "DarkCube-.*-vm|build-vm" | cut -d: -f1); do
      losetup -d "$d" 2>/dev/null
    done
    for dm in $(dmsetup ls 2>/dev/null | grep -E "^DarkCube-.*-vm" | cut -f1); do
      dmsetup remove -f "$dm" 2>/dev/null
    done
    rm -f /var/run/anaconda.pid /var/run/anaconda.pid 2>/dev/null
    rm -rf "$WORK"
    echo "=== $(date '+%F %T') сборка ВМ $NAME"
        # установочный ISO (lorax) содержит anaconda/grub2/shim — всегда пересобираем,
    # чтобы ВМ брала актуальные пакеты (старый мог быть с прошлыми багами)
    ISO_FILE="$OUT/DarkCube-${VER}-${REPO_TAG}-x86_64.iso"
    rm -f "$ISO_FILE" "$ISO_FILE.sha256"
    echo "=== собираю установочный ISO (lorax) для ВМ"
    bash "$ROOT/darkcube/repo/94-build-iso.sh" "$VER" "DarkCube OS" 2>&1 | tail -3
    ISO_FILE="$OUT/DarkCube-${VER}-${REPO_TAG}-x86_64.iso"
    if [ ! -f "$ISO_FILE" ]; then echo "=== ОШИБКА: установочный ISO не собран"; exit 1; fi
    livemedia-creator --make-disk --ks "$IMAGES/vm/vm.ks" \
      --iso "$ISO_FILE" --image-type qcow2 --image-name "$NAME" \
      --resultdir "$WORK" --logfile "$LOG" 2>&1 | tail -5
    if [ -f "$WORK/$NAME" ]; then
      mv -f "$WORK/$NAME" "$OUT/$NAME"
      (cd "$OUT" && sha256sum "$NAME" > "$NAME.sha256")
      echo "=== $(date '+%F %T') готово: $NAME ($(du -h "$OUT/$NAME" | cut -f1))"
      fix_out "$NAME"
      rm -rf "$WORK"; exit 0
    fi
    echo "=== $(date '+%F %T') ОШИБКА: образ ВМ не создан"
    exit 1
    ;;
  server|desktop)
    NAME="DarkCube-${VER}-${EDITION}-x86_64.iso"
    # SELinux Enforcing на хосте мешает chpasswd писать в /mnt/sysroot (mnt_t) при dirinstall
    OLD_ENFORCE="$(getenforce 2>/dev/null || echo Enforcing)"
    if [ "$OLD_ENFORCE" = "Enforcing" ]; then setenforce 0; fi
    rm -rf "$WORK"
    echo "=== $(date '+%F %T') сборка ISO $NAME"
    livemedia-creator --make-iso --ks "$IMAGES/$EDITION/$EDITION.ks" \
      --no-virt --iso-name "$NAME" --project "DarkCube OS" --releasever "$VER" --resultdir "$WORK" --logfile "$LOG" 2>&1 | tail -5
    # livemedia кладёт результат в $WORK/images/boot.iso (iso-name — только для --iso-only)
    ISO_BUILT="$WORK/images/boot.iso"
    [ -f "$ISO_BUILT" ] || ISO_BUILT="$WORK/$NAME"
    if [ -f "$ISO_BUILT" ]; then
      mv -f "$ISO_BUILT" "$OUT/$NAME"
      implantisomd5 "$OUT/$NAME" >/dev/null 2>&1
      (cd "$OUT" && sha256sum "$NAME" > "$NAME.sha256")
      echo "=== $(date '+%F %T') готово: $NAME ($(du -h "$OUT/$NAME" | cut -f1))"
      fix_out "$NAME"
      [ "$OLD_ENFORCE" = "Enforcing" ] && setenforce 1
      rm -rf "$WORK"; exit 0
    fi
    [ "$OLD_ENFORCE" = "Enforcing" ] && setenforce 1
    echo "=== $(date '+%F %T') ОШИБКА: ISO не создан"
    exit 1
    ;;
  *)
    echo "неизвестная редакция: $EDITION"; exit 2
    ;;
esac
