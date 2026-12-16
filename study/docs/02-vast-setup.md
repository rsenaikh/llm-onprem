# Vast.ai: аренда и хост

## Что арендовать

- Предложение с пометкой **VM** (Virtual Machine), либо базовый образ `ubuntu:24.04` с Docker-in-Docker
- GPU: RTX 3060 12 ГБ (или эквивалент по VRAM)
- Без готовых LLM-шаблонов — цель: условия как на голом сервере

## После входа по SSH

1. Проверить GPU: `nvidia-smi`
2. Запустить `scripts/bootstrap-host.sh`
3. Проверить Docker + GPU: `docker run --rm --gpus all nvidia/cuda:12.4.1-base-ubuntu22.04 nvidia-smi`

## Заметки по офферу

- Instance ID:
- Host / SSH:
- Цена $/час:
- Дата аренды:
