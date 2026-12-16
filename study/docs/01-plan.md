# План

## Цель

Развернуть `Qwen/Qwen2.5-7B-Instruct-AWQ` на RTX 3060 (12 ГБ VRAM) для 10+ одновременных пользователей так, чтобы стек повторял голый Ubuntu-сервер.

## Этапы

1. Арендовать VM / базовый Ubuntu с Docker на Vast.ai
2. Установить Docker, Compose, NVIDIA Container Toolkit
3. Поднять vLLM + Open WebUI + PostgreSQL через `deploy/docker-compose.yml`
4. Откалибровать `--max-model-len` и `--gpu-memory-utilization` под 12 ГБ
5. Нагрузочный тест 10+ параллельных запросов
6. Забрать артефакты в Git и уничтожить инстанс

## Критерии успеха

- Нет OOM при 10–15 одновременных диалогах
- Батчинг виден в логах vLLM
- PostgreSQL без блокировок под нагрузкой
- `docker compose up -d` поднимает стек на чистой Ubuntu
