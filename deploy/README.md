# Deploy: vLLM + Open WebUI + PostgreSQL

Стек для чистой Ubuntu с NVIDIA GPU. Подключения к БД и LLM API — только через `.env` (без правки compose и без пересборки).

## Принцип

- `DATABASE_URL`, `OPENAI_API_BASE_URL`, ключи и параметры модели — в `.env`
- Локальные Postgres/vLLM — profiles `local-db` / `local-vllm` (`COMPOSE_PROFILES`)
- Внешний кластер: сменить URL в `.env`, очистить `COMPOSE_PROFILES`, `docker compose up -d`
- Настройки Open WebUI для Tool Search и доступа к модели заданы в `docker-compose.yml` — в `.env` их дублировать не нужно

## Требования на хосте

- Docker + Docker Compose (нужен `depends_on.required` — Compose v2.20+)
- NVIDIA Container Toolkit (если поднимаете local-vllm)
- GPU видна в `nvidia-smi`
- Свободное место: на первом запуске тянутся образы (один `vllm/vllm-openai` на практике **~25+ ГБ**) и веса модели (~5–6 ГБ). Закладывайте **30–40 ГБ**, если образов ещё нет

На голом сервере: `../scripts/bootstrap-host.sh`

## Получить код на сервере

Папка `deploy/` живёт в репозитории. На чистой Ubuntu её нужно склонировать (не создаётся Docker’ом):

```bash
git clone https://github.com/rsenaikh/llm-onprem.git
cd llm-onprem/deploy
```

Полный онбординг с нуля: `../study/docs/onprem/setup/` (шаг 0 — SSH и clone).

## Запуск (локальный стек)

```bash
# уже в каталоге deploy после git clone
cp .env.example .env
# 1) пароль в POSTGRES_* и тот же в DATABASE_URL
# 2) свой WEBUI_SECRET_KEY (длинная случайная строка; без стабильного значения
#    после recreate open-webui всех разлогинит)
chmod 600 .env
docker compose up -d
```

Первый `docker compose up -d` может занять **полчаса и больше** (pull образов + скачивание модели + прогрев GPU). Повторные запуски заметно быстрее.

Доступ к UI:

- На сервере с открытым портом: Open WebUI `http://<host>:3000`, vLLM API `http://<host>:8000/v1` (порты из `WEBUI_PORT` / `VLLM_PORT`)
- На Vast и похожих арендах снаружи часто открыт **только SSH**: `http://<public_ip>:3000` не откроется, хотя внутри хоста `curl http://localhost:3000/health` уже 200. С ПК:

```bash
ssh -p <SSH_PORT> -L 127.0.0.1:13000:127.0.0.1:3000 root@<IP>
```

Затем в браузере: `http://127.0.0.1:13000`. API vLLM наружу без нужды лучше не публиковать.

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
