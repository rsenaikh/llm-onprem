# Vast.ai: аренда и хост

CLI/SDK: [cli-sdk.md](cli-sdk.md) · Serverless: [serverless.md](serverless.md) · агент: `.cursor/rules/vast-ops.mdc`

После SSH на хосте — мануал железа: [`../onprem/setup/`](../onprem/setup/).

Быстрый поиск: `python scripts/vast/vast-search.py --vm`

## Что арендовать

- Предпочтительно **VM** (`vms_enabled=true`, образ `docker.io/vastai/kvm:ubuntu_terminal`) — systemd + Docker внутри
- GPU: RTX 3060 12 ГБ (или эквивалент по VRAM)
- Без готовых LLM-шаблонов — цель: условия как на голом сервере
- Fallback: обычный Docker-инстанс (хуже как репетиция голого сервера)

## После входа по SSH

1. Проверить GPU: `nvidia-smi`
2. Запустить `scripts/bootstrap-host.sh`
3. Проверить Docker + GPU: `docker run --rm --gpus all nvidia/cuda:12.4.1-base-ubuntu22.04 nvidia-smi`

## Заметки по офферу

- Instance ID: `66298428` — **destroyed** 2026-12-16
- Было: offer `66207848`, RTX 3060 full, KR, ~$0.085/h, image `vastai/kvm:ubuntu_terminal`
