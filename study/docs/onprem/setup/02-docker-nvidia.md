Этот шаг подготавливает «голый» Linux-сервер (Ubuntu) к запуску нейросетей в изолированных контейнерах с доступом к вашей видеокарте NVIDIA.

### Для чего нужны оба компонента:

* **Docker (и Docker Compose)** — движок контейнеров, который позволяет запускать `vLLM`, `Open WebUI`, `PostgreSQL` и `Qdrant` в отдельных изолированных «коробках» и управлять ими одним файлом `docker-compose.yml`.
* **NVIDIA Container Toolkit** — «мост» между Docker и драйвером видеокарты на самом сервере. Без него контейнеры будут видеть только процессор (CPU), а `vLLM` не сможет задействовать видеопамять (VRAM).

---

### Как установить на Ubuntu 24.04 / 22.04

Поскольку процедура требует ввода команд в терминале, выполняйте шаги последовательно.

1. **Обновите пакеты и установите Docker с плагином Compose**
Самый быстрый официальный способ для Ubuntu — через скрипт от Docker:
```bash
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER
newgrp docker

```


*Проверка:* введите `docker --version` и `docker compose version` — в терминале должны появиться номера версий без ошибок.
2. **Добавьте репозиторий NVIDIA Container Toolkit**
Эти команды прописывают официальный источник пакетов NVIDIA в вашу систему:
```bash
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey | sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg \
  && curl -s -L https://nvidia.github.io/libnvidia-container/stable/deb/nvidia-container-toolkit.list | \
  sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' | \
  sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list

```


*Проверка:* команда должна завершиться без сообщений об ошибках (`Permission denied` или `curl: failed`).
3. **Установите NVIDIA Container Toolkit**
Обновите список пакетов и установите сам тулкит:
```bash
sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit

```


*Проверка:* в конце вывода должно быть написано, что пакет `nvidia-container-toolkit` настроен.
4. **Подключите тулкит к Docker и перезапустите службу**
Эта команда прописывает конфигурацию видеокарты внутрь настроек Docker:
```bash
sudo nvidia-ctk runtime configure --runtime=docker
sudo systemctl restart docker

```


*Проверка:* выполните `sudo systemctl status docker` — статус должен быть **`active (running)`**.
5. **Финальная проверка проброса видеокарты**
Запустите тестовый мини-контейнер, который попробует увидеть вашу видеокарту:
```bash
docker run --rm --gpus all nvidia/cuda:12.4.0-base-ubuntu22.04 nvidia-smi

```


*Проверка:* в терминале должна вывестись знакомая таблица `nvidia-smi` с моделью вашей карты (например, RTX 3060) и объемом памяти. После этого сервер полностью готов к развертыванию `vLLM`.
