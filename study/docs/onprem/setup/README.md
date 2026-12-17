# Настройка (setup)

Чеклисты по порядку развёртывания. Применимы на голой Ubuntu с GPU.

| # | Файл | Пункт плана |
|---|---|---|
| 1 | [01-gpu-driver.md](01-gpu-driver.md) | Проверить GPU и драйвер |
| 2 | [02-docker-nvidia.md](02-docker-nvidia.md) | Установить Docker и NVIDIA toolkit |
| 3 | [03-env.md](03-env.md) | Подготовить `.env` (URL и секреты) |
| 4 | [04-compose-up.md](04-compose-up.md) | Поднять стек через compose profiles |
| 5 | [05-smoke-check.md](05-smoke-check.md) | Проверить Postgres / vLLM / WebUI |
| 6 | [06-vram.md](06-vram.md) | Откалибровать VRAM под нагрузку |
| 7 | [07-load-test.md](07-load-test.md) | Прогнать тест 10+ пользователей |
| 8 | [08-freeze-env.md](08-freeze-env.md) | Зафиксировать рабочие параметры в `.env` |
| 9 | [09-hand-off.md](09-hand-off.md) | Сдать `deploy/` заказчику |
