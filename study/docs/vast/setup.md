# Что арендовать и что делать после SSH

Способы взять машину: агент в чате или скрипты — см. [README](README.md) и [`scripts/vast/README.md`](../../../scripts/vast/README.md).

## Что искать

- Предпочтительно **VM** (`vms_enabled` на клиенте в наших скриптах), образ `docker.io/vastai/kvm:ubuntu_terminal` — ближе к голому серверу заказчика.
- GPU: RTX 3060 12 ГБ (или аналог по VRAM), по возможности `gpu_frac=1`.
- Без готовых LLM-шаблонов Vast.

Fallback: обычный Docker-инстанс (быстрее найти оффер, хуже как репетиция голой Ubuntu).

## SSH-ключ

До аренды на твоём ПК должна быть пара ключей; `vast-rent` загружает **содержимое** `.pub` (по умолчанию `id_ed25519.pub`, иначе `id_rsa.pub`, либо `--ssh-pub`). Создание и вход по ключу: [`../onprem/setup/00-ssh-access.md`](../onprem/setup/00-ssh-access.md) и [`scripts/vast/README.md`](../../../scripts/vast/README.md).

## После SSH

Дальше не «магия Vast», а учебник железа:

1. [`../onprem/setup/`](../onprem/setup/) — SSH уже работает; с главы про GPU/драйвер и Docker.
2. Стек — каталог `deploy/`.

Краткий хостовый bootstrap, если нужен скриптом: `scripts/bootstrap-host.sh`.

## Заметки по последней аренде

- Instance ID: `66298428` — **destroyed** 2026-12-16
- Было: offer `66207848`, RTX 3060 full, KR, ~$0.085/h, image `vastai/kvm:ubuntu_terminal`
