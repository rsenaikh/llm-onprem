Шаг 2 — поставить на хост **Docker + Compose** и **NVIDIA Container Toolkit**, чтобы контейнеры видели GPU.

Предполагается: [01-gpu-driver](01-gpu-driver.md) уже ок — на хосте `nvidia-smi` показывает карту. Пакеты ставятся **в систему** (не в папку репозитория); рабочий каталог `deploy/` понадобится только с главы 3.

Сначала быстро проверьте, не стоит ли всё уже:

```bash
docker version
docker compose version
docker run --rm --gpus all nvidia/cuda:12.4.1-base-ubuntu22.04 nvidia-smi
```

*Проверка:* есть блоки **Client** и **Server**, Compose отвечает версией, в контейнере видна ваша карта. Если всё так — установку ниже можно пропустить и идти к шагу 6 (репозиторий / `deploy/`). `bootstrap-host.sh` и `get.docker.com` снова меняют пакеты и runtime; на уже настроенном хосте это не «повторная проверка».

Если чего-то не хватает — команды ниже либо одним махом: `sudo bash scripts/bootstrap-host.sh` (тот же смысл, меньше копипаста).

### Зачем это нужно

* **Docker / Compose** — поднимают `vLLM`, Open WebUI и PostgreSQL из `docker-compose.yml`.
* **NVIDIA Container Toolkit** — мост: без него контейнер видит только CPU, а `vLLM` не достучится до VRAM.

Docker = две части: **Client** (команда `docker`) и **Server** / демон `dockerd` (сокет `/var/run/docker.sock`). Установщик иногда ставит клиент, а демон не поднимает — тогда будет `Cannot connect to the Docker daemon`. Это не «Docker сломан навсегда», а «служба ещё не запущена».

---

### Как установить на Ubuntu 22.04 / 24.04

Под `root` `usermod` / `newgrp` не нужны. Под обычным пользователем после установки Docker — `sudo usermod -aG docker $USER` и новый логин (или `newgrp docker`).

1. **Поставьте Docker Engine и плагин Compose**

Официальный скрипт (на части образов предупредит, что `docker` уже есть — для свежей установки обычно нормально дождаться конца):

```bash
curl -fsSL https://get.docker.com | sh
```

Альтернатива без скрипта — шаги из `scripts/bootstrap-host.sh` (репозиторий Docker CE + `apt install`).

*Проверка:* `docker --version` и `docker compose version` печатают версии. Затем:

```bash
docker version
```

Нужны **оба** блока: `Client` и `Server`. Если только Client и строка `Cannot connect to the Docker daemon` — демон не запущен. Поднимите:

```bash
service docker start
# или: systemctl start docker
docker version
```

Снова должны быть Client **и** Server. Если `systemctl enable` / `enable --now` ругаются (`unable to enable the docker service`), а `service docker start` помогает — запомните: после **reboot** хоста демон может снова не подняться сам; достаточно повторить `service docker start` перед работой.

2. **Добавьте репозиторий NVIDIA Container Toolkit**

```bash
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey | sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg \
  && curl -s -L https://nvidia.github.io/libnvidia-container/stable/deb/nvidia-container-toolkit.list | \
  sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' | \
  sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list
```

*Проверка:* команда без ошибок; в `/etc/apt/sources.list.d/nvidia-container-toolkit.list` есть строка репозитория.

3. **Установите toolkit**

```bash
sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit
```

*Проверка:* пакет `nvidia-container-toolkit` настроился без ошибок.

4. **Подключите runtime к Docker и перезапустите демон**

```bash
sudo nvidia-ctk runtime configure --runtime=docker
sudo service docker restart
# если service нет: sudo systemctl restart docker
```

*Проверка:* `nvidia-ctk` обновил `/etc/docker/daemon.json`; после рестарта снова `docker version` показывает Server.

5. **Проверка: GPU виден из контейнера**

```bash
docker run --rm --gpus all nvidia/cuda:12.4.1-base-ubuntu22.04 nvidia-smi
```

*Проверка:* внутри контейнера та же таблица `nvidia-smi` с вашей картой.

6. **Склонируйте репозиторий, если ещё не сделали этого в шаге 0**

Папка `deploy/` появляется на сервере из Git (или копированием с ноутбука), не из Docker. Публичный репозиторий лабы:

```bash
git clone https://github.com/rsenaikh/llm-onprem.git
cd llm-onprem/deploy
ls
```

*Проверка:* рядом лежат `docker-compose.yml` и `.env.example`. Если каталог уже есть из [00-ssh-access](00-ssh-access.md), просто `cd` в него. Дальше → [03-env.md](03-env.md).

---

### Типичные ошибки на этом шаге

* **Смотрели только `docker --version`.** Это клиент. Демон подтверждает только блок `Server` в `docker version` / `docker info`.
* **После install ждали, что systemd всегда поднимет службу.** На части арендованных VM `enable --now` падает, а `service docker start` — нет. Не путайте с «обязательно DinD / мы внутри чужого контейнера»: если `service` поднял Server, вы на нормальном хосте с живым Docker.
* **Сразу `compose up` без toolkit.** Образы скачаются, а GPU в `vLLM` не появится — сначала шаг 5 этой главы.
