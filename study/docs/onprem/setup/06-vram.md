# 6. Калибровка VRAM (RTX 3060 12 ГБ)

Чеклист шага плана. Параметры — в `deploy/.env`.

## Параметры vLLM

| Параметр | Стартовое значение | Итог | Комментарий |
|---|---|---|---|
| `--max-model-len` | 4096 | | уменьшить при OOM |
| `--gpu-memory-utilization` | 0.85 | | оставить запас под KV-cache |
| quantization | AWQ | AWQ | фиксировано моделью |

## Наблюдения

- Занято VRAM после старта:
- OOM при concurrent = :
- Рабочий concurrent без OOM:

## Итоговые значения для `.env`

```env
MAX_MODEL_LEN=
GPU_MEMORY_UTILIZATION=
```

Ок → [07-load-test.md](07-load-test.md)
