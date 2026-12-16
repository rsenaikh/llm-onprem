# Deploy: vLLM + Open WebUI + PostgreSQL

Стек для чистой Ubuntu с NVIDIA GPU (цель: 10+ пользователей, RTX 3060 12 ГБ).

## Требования на хосте

- Docker + Docker Compose
- NVIDIA Container Toolkit
- GPU видна в `nvidia-smi`

На голом сервере: `../scripts/bootstrap-host.sh`

## Запуск

```bash
cd deploy
cp .env.example .env
# отредактировать .env (пароль Postgres, MAX_MODEL_LEN, GPU_MEMORY_UTILIZATION)
docker compose up -d
```

- Open WebUI: `http://<host>:3000`
- vLLM API: `http://<host>:8000/v1`

## Остановка

```bash
docker compose down
```
