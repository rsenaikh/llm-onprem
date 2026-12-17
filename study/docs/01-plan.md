# План

## Цель

Развернуть `Qwen/Qwen2.5-7B-Instruct-AWQ` на RTX 3060 (12 ГБ) для 10+ пользователей так, будто это голый Ubuntu-сервер. Vast — полигон; итог — переносимый `deploy/`.

## Принцип конфигурации

БД и внешние сервисы — только через `.env`. Смена локальный стек ↔ внешний кластер без правки compose и без пересборки.

## Порядок развёртывания

Мануал на реальном железе: [`onprem/setup/`](onprem/setup/).

1. [Проверить GPU и драйвер](onprem/setup/01-gpu-driver.md)
2. [Установить Docker и NVIDIA toolkit](onprem/setup/02-docker-nvidia.md)
3. [Подготовить `.env` (URL и секреты)](onprem/setup/03-env.md)
4. [Поднять стек через compose profiles](onprem/setup/04-compose-up.md)
5. [Проверить Postgres / vLLM / WebUI](onprem/setup/05-smoke-check.md)
6. [Откалибровать VRAM под нагрузку](onprem/setup/06-vram.md)
7. [Прогнать тест 10+ пользователей](onprem/setup/07-load-test.md)
8. [Зафиксировать рабочие параметры в `.env`](onprem/setup/08-freeze-env.md)
9. [Сдать `deploy/` заказчику](onprem/setup/09-hand-off.md)

## Цикл лабы на Vast

Полигон: [`vast/`](vast/). После SSH — тот же `onprem/setup/`.

1. Арендовать VM / базовый Ubuntu
2. Пройти порядок развёртывания (выше)
3. Забрать артефакты в Git
4. Уничтожить инстанс

## Критерии успеха

- Нет OOM при 10–15 диалогах
- Батчинг в логах vLLM
- Postgres без блокировок
- `docker compose up -d` на чистой Ubuntu
- Внешний DB/API — смена `.env`, compose не трогаем
