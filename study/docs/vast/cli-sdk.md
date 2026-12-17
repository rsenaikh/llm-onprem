# Установка CLI и ключа

Нужно один раз, чтобы работали скрипты в `scripts/vast/` (и агент, и ручной запуск). Сами команды аренды — в [`../../../scripts/vast/README.md`](../../../scripts/vast/README.md).

## Install

На этой машине (Windows + Python 3.9):

```bash
pip install -r scripts/vast/requirements-vast.txt
```

Пакет `vastai==0.2.5`: свежий `vastai>=1.0` на Python 3.9 падает. На Linux/macOS с Python ≥3.10 можно и `curl -fsSL https://vast.ai/install.sh | bash`.

## API key

1. Создай ключ на [Manage Keys](https://cloud.vast.ai/account/).
2. Запиши **одной строкой** в `scripts/vast/vast-api-key.txt` (64 hex, UTF-8 без BOM).
3. Проверка без печати ключа:

```bash
python scripts/vast/vast-search.py --limit 1
```

Права ключа: Instances Read+Write, User Read(+Write для SSH), Misc; Billing Write не нужен. См. заметки в `study/notes/` при необходимости.

## Дальше

Цикл search → rent → wait → destroy: [`../../../scripts/vast/README.md`](../../../scripts/vast/README.md).  
Что брать (VM / GPU): [setup.md](setup.md).
