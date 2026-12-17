# Взять / сдать машину на Vast

Единственный способ в этом проекте (и для тебя, и для агента).

## Один раз

```bash
pip install -r scripts/vast/requirements-vast.txt
```

Ключ — одна строка 64 hex, UTF-8 **без BOM**, в файл:

```text
scripts/vast/vast-api-key.txt
```

Не коммитить. Не вставлять в чат.

## Цикл

```bash
# 1) посмотреть офферы
python scripts/vast/vast-search.py --vm

# 2) арендовать выбранный id (деньги!)
python scripts/vast/vast-rent.py --offer-id <ID> --yes

# 3) дождаться running и SSH
python scripts/vast/vast-wait.py <INSTANCE_ID>

# 4) на хосте — учебник onprem/setup/
# 5) сдать стенд
python scripts/vast/vast-destroy.py <INSTANCE_ID> --yes
```

`--auto --yes` у `vast-rent` берёт топ оффер без выбора руками — только если осознанно согласен тратить деньги.

Агенту для того же цикла говори: «возьми машину» / «уничтожь» — он вызывает эти же команды.
