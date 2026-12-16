# Vast Serverless (обзор)

Источники: [Serverless](https://docs.vast.ai/guides/serverless) · [Quickstart](https://docs.vast.ai/guides/serverless/quickstart) · [Setting Up Endpoints](https://docs.vast.ai/guides/serverless/setting-up-endpoints)

## Чем это отличается от нашей лабы

| | **Instance / VM (наш план)** | **Serverless** |
|---|---|---|
| Платишь за | аренду GPU ($/час) | execution / нагрузку |
| Кто ставит стек | мы (Docker Compose) | Vast (workers + template) |
| Цель | повторить голый Ubuntu заказчика | быстрый managed inference |
| Артефакт | `deploy/docker-compose.yml` | endpoint name + SDK-клиент |

Serverless — **второй** режим («и не только аренда машины»). Для тренировки переносимого Compose — не замена шагам 1–6 в `plan.mdc`.

## Идея Serverless

- Burst / on-demand inference без ручного lifecycle инстансов.
- Benchmark-driven scaling: подбирает GPU по price/performance под workload (нужен evaluation period на новый endpoint).
- Один endpoint — смешанный железо; SDK на Python.

## Quickstart (кратко)

1. Аккаунт + кредиты на [cloud.vast.ai](https://cloud.vast.ai), API key → `VAST_API_KEY` / `vastai set api-key`.
2. Для gated-моделей: в Account → Environment Variables добавить `HF_TOKEN`.
3. Dashboard → Serverless → Get Started → workload **LLM Inference** (или Advanced setup).
4. Ждать workers 3–5+ мин: `Loading` → `Stopped` (cold) / `Ready`.
5. Запросы через SDK:

```python
import asyncio
from vastai import Serverless

async def main():
    async with Serverless() as client:  # или Serverless("KEY")
        endpoint = await client.get_endpoint(name="vLLM-Qwen3-8B")
        result = await endpoint.request(
            "/v1/completions",
            {
                "model": "Qwen/Qwen3-8B",
                "prompt": "Explain quantum computing in simple terms",
                "max_tokens": 100,
                "temperature": 0.7,
            },
            cost=100,
        )
        print(result["response"]["choices"][0]["text"])

asyncio.run(main())
```

На новых пакетах `vastai` нужен Python ≥ 3.10 (`match`). На этой машине сейчас Py 3.9 → для CLI инстансов pinned `vastai==0.2.5`; Serverless-клиент из свежего пакета может не импортироваться.

## Endpoint parameters (Advanced)

Defaults в консоли (API/CLI могут отличаться):

| Parameter | Default | Смысл |
|---|---|---|
| Minimum Workers | 5 | минимум workers (active + inactive) |
| Max Workers | 16 | потолок |
| Minimum Load | 1 | держать ≥1 active |
| Target Utilization | 0.9 | ниже = больше запас |
| Cold Multiplier | 3 | cold capacity относительно active |
| Max / Target Queue Time | 30s / 10s | когда scale-up |
| Inactivity Timeout | unset | когда гасить active до Minimum Load |

Workergroup: template **vLLM (Serverless)** (пример модели Qwen3-8B), затем выбор GPU. CLI: `vastai create endpoint --endpoint_name ...`.

## Troubleshooting

- Workers в `Loading` вечно → VRAM / имя модели / логи / `HF_TOKEN`.
- `No workers available` → смотреть dashboard; SDK ретраит, но лучше дождаться Ready/Stopped.
- Медленно → cold start; подкрутить `max_workers`, `min_load`, `cold_workers`, region.
