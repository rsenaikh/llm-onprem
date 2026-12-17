# Deploy: vLLM + Open WebUI + PostgreSQL

Стек для чистой Ubuntu с NVIDIA GPU. Подключения к БД и LLM API — только через `.env` (без правки compose и без пересборки).

## Принцип

- `DATABASE_URL`, `OPENAI_API_BASE_URL`, ключи и параметры модели — в `.env`
- Локальные Postgres/vLLM — profiles `local-db` / `local-vllm` (`COMPOSE_PROFILES`)
- Внешний кластер: сменить URL в `.env`, очистить `COMPOSE_PROFILES`, `docker compose up -d`

## Требования на хосте

- Docker + Docker Compose (нужен `depends_on.required` — Compose v2.20+)
- NVIDIA Container Toolkit (если поднимаете local-vllm)
- GPU видна в `nvidia-smi`

На голом сервере: `../scripts/bootstrap-host.sh`

## Запуск (локальный стек)

```bash
cd deploy
cp .env.example .env
# пароль в POSTGRES_* и тот же в DATABASE_URL
docker compose up -d
```

- Open WebUI: `http://<host>:3000`
- vLLM API: `http://<host>:8000/v1`

## Внешние DB / API

В `.env`:

```env
COMPOSE_PROFILES=
DATABASE_URL=postgresql://...
OPENAI_API_BASE_URL=https://.../v1
OPENAI_API_KEY=...
```

```bash
docker compose up -d
```

Подняется только Open WebUI.

## Остановка

```bash
docker compose down
```
