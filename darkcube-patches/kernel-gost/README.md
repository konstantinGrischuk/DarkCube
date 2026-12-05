# DarkCube: ГОСТ-шифры для ядра Linux

Реализации блочных шифров по ГОСТ 34.12-2018 в ядре Linux:

* **Магма** (ГОСТ 34.12-2018, RFC 8891) — блок 64 бит, ключ 256 бит
* **Кузнечик** (ГОСТ 34.12-2018, RFC 7801) — блок 128 бит, ключ 256 бит
* **Streebog** (ГОСТ 34.11-2012) — встроен в upstream, только включается

## Состав

```
magma_generic.c               исходник модуля Магмы
kuznyechik_generic.c          исходник модуля Кузнечика
0001-Add-GOST-ciphers-to-CryptoAPI.patch   патч для ядра 6.12
kernel-spec-6.12.patch        вставка в kernel.spec дистрибутива
kernel-x86_64-server.config   конфиг ядра 6.12 (серверный)

7.3/
  0001-Add-GOST-ciphers-7.3.patch   патч для ядра 7.3
  magma_generic.c                   исходники (те же)
  kuznyechik_generic.c
kernel-x86_64-7.3-server.config     конфиг ядра 7.3
```

## Применение

### Ядро 6.12 (интеграция в SRPM)

Патч вставляется в `kernel.spec` как `Patch2021`.
Готовый фрагмент — в `kernel-spec-6.12.patch`.

### Ядро 7.3 (прямая сборка)

```bash
tar xf linux-7.3.tar.xz
cd linux-7.3
patch -p1 < 0001-Add-GOST-ciphers-7.3.patch
cp kernel-x86_64-7.3-server.config .config
make olddefconfig
make -j$(nproc)
```

### Ядро 6.12 (прямая сборка)

```bash
patch -p1 < 0001-Add-GOST-ciphers-to-CryptoAPI.patch
cp kernel-x86_64-server.config .config
make olddefconfig
make -j$(nproc)
```

## Что регистрируется в Crypto API

Модули регистрируют алгоритмы под несколькими именами, потому что
разные компоненты ищут их по-разному:

| Имя | Кто ищет |
|---|---|
| `kuznyechik`, `magma` | базовый блок |
| `ecb(kuznyechik)`, `cbc(kuznyechik)`, `xts(kuznyechik)` | dm-crypt |
| `kuznyechik-ecb`, `kuznyechik-cbc`, `kuznyechik-xts` | cryptsetup |
| `magma-ecb`, `magma-cbc` | cryptsetup |

Режимы ECB/CBC/XTS реализованы внутри модулей, а не через
стандартные шаблоны (templates) ядра. Причина: в ядре 6.12
шаблоны `ecb`/`cbc` создают `lskcipher`, а `dm-crypt` запрашивает
`skcipher` — из-за этого новые шифры не подхватываются.

## Использование в LUKS2

```bash
# Кузнечик (рекомендуется — поддерживает XTS)
cryptsetup luksFormat --type luks2 \
  --cipher kuznyechik-xts-plain64 --key-size 512 --hash sha256 \
  /dev/sdX

# Магма (только CBC — блок 64 бита несовместим с XTS)
cryptsetup luksFormat --type luks2 \
  --cipher magma-cbc-plain64 --key-size 256 --hash sha256 \
  /dev/sdX
```

ВАЖНО: имя шифра должно состоять из ТРЁХ частей.
`kuznyechik-xts` без `-plain64` не сработает — `libcryptsetup`
в функции `cipher_dm2c()` разбирает строку через `sscanf("%[^-]-%s")`,
и при двух частях принимает вторую за IV-режим, теряя режим шифрования.

## Проверка по эталонным векторам

### Кузнечик (RFC 7801)

```
S(ffeeddccbbaa99881122334455667700) = b66cd8887d38e8d77765aeea0c9a7efc
R(00000000000000000000000000000100) = 94000000000000000000000000000001
L(64a59400000000000000000000000000) = d456584dd0e3e84cc3166e4b7fa2890d
K10                                  = 72e9dd7416bcf45b755dbaa88e4a4043
E(key, 1122334455667700ffeeddccbbaa9988) = 7f679d90bebc24305a468d42b9d4edcd
D(key, 7f679d90bebc24305a468d42b9d4edcd) = 1122334455667700ffeeddccbbaa9988
```

### Магма (RFC 8891)

```
t(fdb97531)              = 2a196f34
g[87654321](fedcba98)    = fdcbc20c
E(key, fedcba9876543210) = 4ee901e5c2d8ca3d
D(key, 4ee901e5c2d8ca3d) = fedcba9876543210
```

Все проверки пройдены.

## Производительность (Intel i7-7700, нативно)

| Алгоритм | Режим | Скорость |
|---|---|---|
| AES-256 | XTS | 3735 МБ/с |
| Кузнечик | ECB | 43.0 МБ/с |
| Магма | ECB | 39.5 МБ/с |

ГОСТ уступает AES из-за отсутствия аппаратного ускорения (AES-NI).
Кузнечик оптимизирован табличным методом для преобразования L —
ускорение 15x относительно прямой реализации.

## Соответствие редакциям стандарта

ГОСТ 34.12-2018 заменил редакцию 2015 года. Криптографическое
ядро Магмы и Кузнечика при этом не изменилось: те же S-боксы,
та же структура раундов, те же тест-векторы. Реализация
соответствует действующей редакции 2018 года.

## Лицензия

GPL-2.0 (как и ядро Linux).
