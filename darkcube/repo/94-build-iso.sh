#!/bin/bash
# Сборка установочного ISO DarkCube через lorax (панель 121).
# Адаптировано со старой ВМ 113 (/old/tools/94-build-iso.sh).
# Использование: 94-build-iso.sh <version> <product>
set -uo pipefail

VER="${1:-10}"
PROD="${2:-DarkCube OS}"

ROOT=/home/user/PycharmProjects/DarkCube
TREES="$ROOT/storage/dcrepo-data/trees/rpm/10"
OUT="$ROOT/storage/dcrepo-data/iso"
WORK="$OUT/build"
LOG="$OUT/build.log"
REPO_TAG="p10.darkcube.1"
NAME="DarkCube-${VER}-${REPO_TAG}-x86_64.iso"

mkdir -p "$OUT" "$OUT/repos"
for comp in BaseOS AppStream; do
  cat > "$OUT/repos/$comp.repo" <<EOF
[dc-${comp,,}]
name=DarkCube $comp
baseurl=file://$TREES/$comp/x86_64/os
enabled=1
gpgcheck=0
EOF
done

rm -rf "$WORK"
echo "=== $(date '+%F %T') сборка $NAME"
lorax -p "$PROD" -v "$VER" -r "${VER}.${REPO_TAG}" \
  --repo "$OUT/repos/BaseOS.repo" \
  --repo "$OUT/repos/AppStream.repo" \
  --volid "DarkCube-${VER}-x86_64" --isfinal --force "$WORK" 2>&1 | tail -5
RC=${PIPESTATUS[0]}

if [ -f "$WORK/images/boot.iso" ]; then
  mv -f "$WORK/images/boot.iso" "$OUT/$NAME"
  # добавить inst.repo в kernel cmdline (источник установки по умолчанию)
  REPO_URL="http://192.168.1.121:8000/rpm/10/composite/"
  mkksiso -c "inst.repo=$REPO_URL" "$OUT/$NAME" "$OUT/$NAME.tmp" 2>&1 | tail -2 \
    && mv -f "$OUT/$NAME.tmp" "$OUT/$NAME" || rm -f "$OUT/$NAME.tmp"
  implantisomd5 "$OUT/$NAME" >/dev/null 2>&1 && echo "  контрольная сумма ISO записана"
  (cd "$OUT" && sha256sum "$NAME" > "$NAME.sha256")
  echo "=== $(date '+%F %T') готово: $NAME ($(du -h "$OUT/$NAME" | cut -f1))"
  rm -rf "$WORK"
  exit 0
fi
echo "=== $(date '+%F %T') ОШИБКА: boot.iso не создан (rc=$RC)"
exit 1
