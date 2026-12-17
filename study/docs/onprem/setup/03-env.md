Этот шаг создаёт файл **`.env`** — настройки вашего стека (`vLLM` + `Open WebUI` + `PostgreSQL`) в формате `КЛЮЧ=ЗНАЧЕНИЕ`. Его читает Docker Compose рядом с `docker-compose.yml`.

Предполагается, что шаг [02-docker-nvidia](02-docker-nvidia.md) выполнен и `deploy/` уже на сервере (шаг 0 или конец главы 2). Если нет:

```bash
git clone https://github.com/rsenaikh/llm-onprem.git
cd llm-onprem/deploy
```

### Для чего нужен `.env`

Он отделяет **настройки** от **описания сервисов** (`docker-compose.yml`):

* **Безопасность** — пароли и ключи не попадают в Git. В репозитории только шаблон `.env.example`, реальный `.env` остаётся на сервере.
* **Переключение без правки compose** — локальный Postgres/vLLM или внешний кластер заказчика меняются строками URL и `COMPOSE_PROFILES`, без пересборки образов.
* **Одна схема на разном железе** — тот же `docker-compose.yml` на RTX 3060 и на более мощной карте; отличаются цифры в `.env` (память, длина контекста).

---

### Как создать `.env` на сервере

Выполняйте шаги из папки `deploy` репозитория.

1. **Скопируйте шаблон**

```bash
cd deploy
cp .env.example .env
```

*Проверка:* `ls -la .env` — файл есть (имя начинается с точки, обычный `ls` его может не показать).

2. **Откройте файл и задайте пароль Postgres**

```bash
nano .env
```

Найдите блок PostgreSQL и придумайте пароль **латиницей** (без пробелов и кириллицы — проще в URL):

```env
POSTGRES_USER=webui
POSTGRES_PASSWORD=zamena_na_svoj_parol
POSTGRES_DB=openwebui
```

В **той же** строке `DATABASE_URL` пользователь, пароль и имя БД должны совпадать:

```env
DATABASE_URL=postgresql://webui:zamena_na_svoj_parol@postgres:5432/openwebui
```

Хост `postgres` — это имя сервиса внутри Compose (локальный контейнер). Для внешней БД позже подставите хост заказчика.

*Проверка:* пароль в `POSTGRES_PASSWORD` и в `DATABASE_URL` один и тот же; в `DATABASE_URL` нет пробелов.

3. **Оставьте локальные профили (первый запуск на своём сервере)**

```env
COMPOSE_PROFILES=local-db,local-vllm
```

Так Compose поднимет и Postgres, и vLLM. Если оба профиля очистить (`COMPOSE_PROFILES=`), останется только Open WebUI — тогда обязательны внешние `DATABASE_URL` и `OPENAI_API_BASE_URL`.

*Проверка:* в `.env` есть строка `COMPOSE_PROFILES=local-db,local-vllm`.

4. **Проверьте блок подключений к API**

Для локального vLLM должно быть:

```env
OPENAI_API_BASE_URL=http://vllm:8000/v1
OPENAI_API_KEY=sk-local
```

`OPENAI_API_KEY` — общий секрет: его же получает Open WebUI и vLLM (`--api-key`). Для закрытой сети достаточно своего значения; главное — одно и то же везде. Запросы к `/v1/...` без `Authorization: Bearer ...` вернут 401; `/health` обычно без ключа.

*Проверка:* URL указывает на `vllm:8000` (имя сервиса Compose), не на `localhost` с хоста.

5. **Проверьте параметры модели под RTX 3060 (стартовые)**

Имена переменных — как в `.env.example` репозитория:

```env
MODEL_ID=Qwen/Qwen2.5-7B-Instruct-AWQ
VLLM_QUANTIZATION=awq
MAX_MODEL_LEN=4096
GPU_MEMORY_UTILIZATION=0.85
VLLM_PORT=8000
HF_TOKEN=
WEBUI_PORT=3000
```

`HF_TOKEN` заполняйте, если Hugging Face просит доступ к модели. `MAX_MODEL_LEN` и `GPU_MEMORY_UTILIZATION` потом подстроите на шаге калибровки VRAM — сейчас достаточно стартовых значений.

*Проверка:* есть `MODEL_ID` (не `MODEL_NAME`); `GPU_MEMORY_UTILIZATION` между 0 и 1 (например `0.85`).

6. **Задайте секрет сессий Open WebUI**

Без постоянного `WEBUI_SECRET_KEY` после пересоздания контейнера `open-webui` всех разлогинит (для продакшена это плохо).

```env
WEBUI_SECRET_KEY=change-me-to-a-long-random-string
```

Подставьте длинную случайную строку (латиница/цифры) и больше её не меняйте без необходимости.

*Проверка:* `grep '^WEBUI_SECRET_KEY=' .env` — строка есть и это не пустое значение.

7. **Сохраните файл и закройте редактор**

В `nano`: `Ctrl+O`, Enter, `Ctrl+X`.

*Проверка:* `grep -E '^(COMPOSE_PROFILES|DATABASE_URL|MODEL_ID|WEBUI_SECRET_KEY)=' .env` — четыре ключа на месте, без опечаток в именах.

---

### Внешний кластер (на будущее)

Когда БД или LLM уже у заказчика, в `.env` достаточно сменить URL и отключить локальные профили — **`docker-compose.yml` не трогать**:

```env
COMPOSE_PROFILES=
DATABASE_URL=postgresql://user:pass@db.example.com:5432/openwebui
OPENAI_API_BASE_URL=https://llm.example.com/v1
OPENAI_API_KEY=...
```

---

### Типичные ошибки

* Пароль в `POSTGRES_PASSWORD` и в `DATABASE_URL` разные → WebUI не подключится к БД.
* Забыли `COMPOSE_PROFILES` → не поднимутся Postgres/vLLM.
* Нет или каждый раз новый `WEBUI_SECRET_KEY` → пользователей выкидывает из сессии после recreate.
* В Git уехал реальный `.env` → сразу сменить пароли и секрет; в репозитории должен быть только `.env.example`.

После этого файл готов. Следующий шаг — поднять стек: [04-compose-up.md](04-compose-up.md).
