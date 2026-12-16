# Vast.ai CLI wrappers

## Ключ

```text
scripts/vast/vast-api-key.txt
```

Одна строка, 64 hex, UTF-8 **без BOM**. Плейсхолдер `123456` = ключа нет. Не коммитить.

## Команды

```bash
python scripts/vast/vast-search.py --vm
python scripts/vast/vast-rent.py --offer-id <ID> --yes
python scripts/vast/vast-wait.py <INSTANCE_ID>
python scripts/vast/vast-destroy.py <INSTANCE_ID> --yes
```

`--auto --yes` у rent тратит деньги. Фильтры: VM (`vms_enabled` на клиенте), `gpu_frac==1`, reliability.

## Известные ловушки

- BOM в key-файле ломает auth
- `vms_enabled=` нельзя в query CLI 0.2.5
- `create ssh-key <path>` на Windows — передавать содержимое `.pub`
- `--disk` может быть урезан оффером
