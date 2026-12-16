# Калибровка VRAM (RTX 3060 12 ГБ)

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
