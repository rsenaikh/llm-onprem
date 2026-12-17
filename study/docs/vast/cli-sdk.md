# Vast.ai CLI & SDK

Инструменты для аренды и управления инстансами. Лаба: поиск (VM / RTX 3060) → create → SSH → destroy.

Официально: [CLI Hello World](https://docs.vast.ai/cli) · [PyPI](https://pypi.org/project/vastai/) · skill: `npx skills add vast-ai/vast-cli`  
Serverless: [serverless.md](serverless.md) · агент-плейбук: `.cursor/rules/vast-ops.mdc`

## Install (эта машина)

```bash
pip install -r scripts/vast/requirements-vast.txt
# = vastai==0.2.5
```

На **Python 3.9** пакет `vastai>=1.0` падает (`match` → нужен ≥3.10). Для аренды инстансов через CLI достаточно `0.2.5`.

Linux/macOS/WSL (свежий install.sh может тянуть новый пакет — на 3.10+ ок):

```bash
curl -fsSL https://vast.ai/install.sh | bash
```

## API key (не в чат)

1. [Manage Keys](https://cloud.vast.ai/account/) → New key  
2. Запиши **одной строкой** в файл:

```text
scripts/vast/vast-api-key.txt
```

Замени плейсхолдер `123456` на настоящий ключ (**64 hex**, UTF-8 без BOM). Файл в `.gitignore`. Скрипты читают сами.

Альтернативы: `VAST_API_KEY` или `vastai set api-key` → `~/.vast_api_key`.  
Проверка без печати ключа: `python scripts/vast/vast-search.py --limit 1`.

## Быстрый цикл лабы (скрипты)

Всё Vast-related лежит в `scripts/vast/`.

```bash
python scripts/vast/vast-search.py --vm
python scripts/vast/vast-rent.py --offer-id <ID> --vm --yes
python scripts/vast/vast-wait.py <INSTANCE_ID>
# ssh из вывода / vastai ssh-url <INSTANCE_ID>
# ... bootstrap + deploy ...
python scripts/vast/vast-destroy.py <INSTANCE_ID> --yes
```

`--auto --yes` у `vast-rent` берёт топ оффер — только с согласия (деньги).

Эквивалент вручную:

```bash
vastai search offers 'vms_enabled=true gpu_name=RTX_3060 num_gpus=1 gpu_ram>=11 reliability>=0.95 verified=true rentable=true direct_port_count>=1' --limit 10 -o 'dph-'

vastai create instance <offer_id> --image docker.io/vastai/kvm:ubuntu_terminal --disk 64 --ssh --direct

vastai show instances
vastai ssh-url <instance_id>
vastai destroy instance <instance_id>
```

One-shot топ оффер: `vastai launch instance -g RTX_3060 -n 1 -i docker.io/vastai/kvm:ubuntu_terminal -d 64 --ssh --direct`

## VM vs Docker-инстанс

См. [Virtual Machines](https://docs.vast.ai/guides/instances/virtual-machines).

- **VM** (`vms_enabled=true`, образ `docker.io/vastai/kvm:…`): systemd, Docker внутри — ближе к серверу заказчика. Beta: дольше старт, чаще fail, только consumer GPU, SSH only.
- **Docker-инстанс**: уже контейнер с GPU; nested Docker ограничен. Быстрее найти оффер, хуже как репетиция «голой Ubuntu».

SSH key до create (на VM потом не добавить): `vastai create ssh-key ~/.ssh/id_ed25519.pub`

Статусы: `loading` → `running`. При `exited` / `offline` / `unknown` — destroy и другой оффер. `stop` оставляет disk $.

## Python SDK (инстансы)

```python
from vastai import VastAI  # зависит от версии пакета

vast = VastAI()
vast.search_offers(query="gpu_name=RTX_3060 num_gpus=1")
vast.show_instances()
```

Serverless-клиент (`from vastai import Serverless`) — в свежих пакетах; см. [serverless.md](serverless.md).

## Чеклист

- [ ] `vastai==0.2.5` (или 3.10+ и свежий пакет)
- [ ] API key / `show user`
- [ ] SSH key в аккаунте
- [ ] search VM RTX 3060 → rent → wait → bootstrap
- [ ] teardown: `destroy`
