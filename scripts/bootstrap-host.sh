#!/usr/bin/env bash
# Установка Docker, Compose plugin и NVIDIA Container Toolkit на Ubuntu.
# Запускать от root или через sudo на голой VM / сервере.

set -euo pipefail

if [[ "${EUID}" -ne 0 ]]; then
  echo "Запусти от root: sudo $0" >&2
  exit 1
fi

export DEBIAN_FRONTEND=noninteractive

apt-get update
apt-get install -y ca-certificates curl gnupg

# --- Docker ---
install -m 0755 -d /etc/apt/keyrings
if [[ ! -f /etc/apt/keyrings/docker.asc ]]; then
  curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
  chmod a+r /etc/apt/keyrings/docker.asc
fi

. /etc/os-release
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu ${VERSION_CODENAME} stable" \
  > /etc/apt/sources.list.d/docker.list

apt-get update
apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# --- NVIDIA Container Toolkit ---
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey \
  | gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg

curl -s -L https://nvidia.github.io/libnvidia-container/stable/deb/nvidia-container-toolkit.list \
  | sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' \
  > /etc/apt/sources.list.d/nvidia-container-toolkit.list

apt-get update
apt-get install -y nvidia-container-toolkit

nvidia-ctk runtime configure --runtime=docker

# systemctl enable/restart на части VM (Vast и др.) падает; service docker start часто живой.
restart_docker() {
  if command -v systemctl >/dev/null 2>&1 && systemctl restart docker 2>/dev/null; then
    return 0
  fi
  if command -v service >/dev/null 2>&1 && service docker restart 2>/dev/null; then
    return 0
  fi
  service docker start 2>/dev/null || true
}

restart_docker
sleep 2
if ! docker info >/dev/null 2>&1; then
  echo "Docker daemon не отвечает. Попробуй: service docker start" >&2
  exit 1
fi

echo "OK: docker $(docker --version)"
echo "Проверка GPU в контейнере:"
docker run --rm --gpus all nvidia/cuda:12.4.1-base-ubuntu22.04 nvidia-smi
