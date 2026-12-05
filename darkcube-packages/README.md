# darkcube-packages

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
