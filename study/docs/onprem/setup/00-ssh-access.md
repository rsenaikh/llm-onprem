1. Нужен пользователь и пароль **на сервере**. Логин — твой (ник, не `admin`); в примерах `ivan`. На свежей Ubuntu — при установке ОС или один раз с консоли/IPMI под root:

```bash
adduser ivan
usermod -aG sudo ivan
apt update && apt install -y openssh-server
```

2. Узнай IP сервера (на нём `ip a` или у админа). С твоего ПК:

```bash
ssh ivan@IP_сервера
```

Должен пустить по паролю.

3. На ПК, если ключа ещё нет:

```bash
ssh-keygen -t ed25519
ssh-copy-id -i ~/.ssh/id_ed25519.pub ivan@IP_сервера
```

Без `ssh-copy-id`: в SSH-сессии вставь содержимое `.pub` одной строкой в `~/.ssh/authorized_keys`, затем:

```bash
chmod 700 ~/.ssh
chmod 600 ~/.ssh/authorized_keys
```

4. *Проверка:* снова `ssh ivan@IP_сервера` — без пароля.

5. На сервере забери репозиторий — так появится папка `deploy/`. Публичный GitHub: аккаунт не нужен.

```bash
git clone https://github.com/rsenaikh/llm-onprem.git
cd llm-onprem/deploy
ls
```

*Проверка:* видны `docker-compose.yml`, `.env.example`, `README.md`. Нет своего remote (локальный Git) — с ноутбука `scp -r deploy ivan@IP_сервера:/home/ivan/`.

На **Vast** шаги 1–3 делает `vast-rent` + образ: логин `root`, SSH из `vast-wait`; шаг 5 тот же `git clone`. Сразу сохраните `INSTANCE_ID` из вывода `vast-rent` (строка `INSTANCE_ID=…`): `vast-wait.py` и `vast-destroy.py` принимают его аргументом, а отдельного скрипта «покажи все мои инстансы» в проекте нет. Повторный вход: `python scripts/vast/vast-wait.py <INSTANCE_ID>` — он же печатает готовый `ssh -p …`.

Если вы гоняете команды на сервер **из Windows PowerShell** одной строкой `ssh … 'сложный bash'`, кавычки внутри часто ломаются (`syntax error near unexpected token`). Интерактивная SSH-сессия и команды из этой главы внутри неё — нормальный путь; для автоматизации надёжнее передать скрипт через файл или `base64 -d | bash`.

Дальше → [01-gpu-driver.md](01-gpu-driver.md).
