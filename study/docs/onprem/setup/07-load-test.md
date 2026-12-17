# 7. Нагрузочный тест (10+)

## Сценарий

- Параллельных клиентов: 10+
- Скрипт: `scripts/load-test.sh`
- Endpoint: OpenAI-compatible API vLLM (`/v1/chat/completions`)

## Что смотреть

1. Latency / tok/s на пользователя
2. Батчинг в логах vLLM
3. Блокировки / slow queries в PostgreSQL
4. OOM / restart контейнеров

## Результаты

| Concurrent | p50 latency | tok/s (avg) | OOM | Batching | Postgres OK |
|---|---|---|---|---|---|
| 1 | | | | | |
| 5 | | | | | |
| 10 | | | | | |
| 15 | | | | | |

## Вывод

-

Ок → [08-freeze-env.md](08-freeze-env.md)

