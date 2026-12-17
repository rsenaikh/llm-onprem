"""Общие хелперы для scripts/vast/*.py (Windows + Py3.9, vastai==0.2.5)."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from typing import Any, Dict, List, Optional

# CLI 0.2.5 не принимает vms_enabled= в query → фильтруем на клиенте.
LAB_QUERY = (
    "gpu_name=RTX_3060 num_gpus=1 gpu_ram>=11 "
    "rentable=true direct_port_count>=1"
)
# устаревшие имена — для совместимости импортов
LAB_QUERY_DOCKER = LAB_QUERY
LAB_QUERY_VM = LAB_QUERY

VM_IMAGE = "docker.io/vastai/kvm:ubuntu_terminal"
FALLBACK_IMAGE = "nvidia/cuda:12.4.1-devel-ubuntu22.04"

API_KEY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vast-api-key.txt")
_KEY_RE = re.compile(r"^[a-f0-9]{64}$")


def ensure_vastai() -> str:
    exe = shutil.which("vastai")
    if not exe:
        sys.exit("vastai CLI не найден. pip install -r scripts/vast/requirements-vast.txt")
    return exe


def _normalize_key(raw: str) -> Optional[str]:
    line = raw.strip().lstrip("\ufeff")
    if not line or line.startswith("#"):
        return None
    if line in ("123456", "YOUR_API_KEY_HERE", "paste-key-here"):
        return None
    # иногда копируют с пробелами/переносами
    hex_only = "".join(c for c in line.lower() if c in "0123456789abcdef")
    if _KEY_RE.match(hex_only):
        return hex_only
    if _KEY_RE.match(line.lower()):
        return line.lower()
    return None


def _read_key_file(path: str) -> Optional[str]:
    if not os.path.isfile(path):
        return None
    with open(path, "r", encoding="utf-8-sig") as f:
        for line in f:
            key = _normalize_key(line)
            if key:
                return key
    return None


def load_api_key() -> Optional[str]:
    """Порядок: VAST_API_KEY → scripts/vast/vast-api-key.txt → ~/.vast_api_key."""
    env = _normalize_key(os.environ.get("VAST_API_KEY", "") or "")
    if env:
        return env
    from_file = _read_key_file(API_KEY_FILE)
    if from_file:
        return from_file
    return _read_key_file(os.path.join(os.path.expanduser("~"), ".vast_api_key"))


def has_api_key() -> bool:
    return load_api_key() is not None


def run_vastai(args: List[str], raw: bool = False) -> subprocess.CompletedProcess:
    cmd = [ensure_vastai(), *args]
    if raw and "--raw" not in args:
        cmd.append("--raw")
    key = load_api_key()
    if key and "--api-key" not in args:
        cmd.extend(["--api-key", key])
    env = os.environ.copy()
    if key:
        env["VAST_API_KEY"] = key
    return subprocess.run(cmd, capture_output=True, text=True, env=env)


def require_api_key() -> None:
    if not has_api_key():
        sys.exit(
            "Нет валидного API key (ожидается 64 hex).\n"
            f"Запиши одной строкой в:\n  {API_KEY_FILE}\n"
            "Сохраняй UTF-8 без BOM. В чат ключ не вставляй."
        )


def parse_json_stdout(proc: subprocess.CompletedProcess):
    if proc.returncode != 0:
        err = (proc.stderr or proc.stdout or "").strip()
        sys.exit(f"vastai failed ({proc.returncode}): {err[:500]}")
    text = (proc.stdout or "").strip()
    if not text:
        return None
    # CLI иногда пишет warning перед JSON
    if text[0] not in "[{":
        for i, ch in enumerate(text):
            if ch in "[{":
                text = text[i:]
                break
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return text


def redact_secrets(obj: Any) -> Any:
    """Убрать instance_api_key и похожие поля перед печатью."""
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            if "api_key" in k.lower() or k.lower().endswith("_key") and k.lower() != "bundle_id":
                out[k] = "***"
            else:
                out[k] = redact_secrets(v)
        return out
    if isinstance(obj, list):
        return [redact_secrets(x) for x in obj]
    return obj


def search_offers(
    *,
    query: str = LAB_QUERY,
    limit: int = 30,
    order: str = "dph-",
    want_vm: Optional[bool] = None,
    full_gpu: bool = True,
    min_reliability: float = 0.95,
) -> List[Dict[str, Any]]:
    """
    Search + клиентские фильтры.
    want_vm=True → только vms_enabled (поле есть в JSON, но не в query 0.2.5).
    full_gpu=True → gpu_frac == 1.0 (иначе делят карту).
    """
    # VM+full_gpu редки: дешёвый топ часто shared → нужна большая выборка до клиент-фильтра
    fetch = max(limit * 5, 80)
    if want_vm and full_gpu:
        fetch = max(fetch, 150)
    proc = run_vastai(
        ["search", "offers", query, "--limit", str(fetch), "-o", order],
        raw=True,
    )
    data = parse_json_stdout(proc)
    if not isinstance(data, list):
        return []
    out: List[Dict[str, Any]] = []
    for row in data:
        if want_vm is True and not row.get("vms_enabled"):
            continue
        if want_vm is False and row.get("vms_enabled"):
            continue
        if full_gpu and float(row.get("gpu_frac") or 0) < 1.0:
            continue
        rel = float(row.get("reliability2") or row.get("reliability") or 0)
        if rel and rel < min_reliability:
            continue
        out.append(row)
        if len(out) >= limit:
            break
    return out


def format_offer(row: Dict[str, Any]) -> str:
    oid = row.get("id") or row.get("ask_contract_id") or "?"
    dph = row.get("dph_total") or row.get("dph_base")
    try:
        dph_s = f"{float(dph):.4f}"
    except (TypeError, ValueError):
        dph_s = str(dph)
    rel = row.get("reliability2") or row.get("reliability")
    try:
        rel_s = f"{float(rel):.4f}"
    except (TypeError, ValueError):
        rel_s = str(rel)
    return (
        f"id={oid}  gpu={row.get('gpu_name')}  frac={row.get('gpu_frac')}  "
        f"vm={bool(row.get('vms_enabled'))}  $/h={dph_s}  rel={rel_s}  "
        f"disk={row.get('disk_space')}  geo={row.get('geolocation')}"
    )


def default_ssh_pubkey() -> str:
    """Без --ssh-pub: сначала id_ed25519.pub, иначе id_rsa.pub (существующий файл)."""
    ssh_dir = os.path.join(os.path.expanduser("~"), ".ssh")
    for name in ("id_ed25519.pub", "id_rsa.pub"):
        candidate = os.path.join(ssh_dir, name)
        if os.path.isfile(candidate):
            return candidate
    # ни одного файла — сообщение про основной (новый дефолт)
    return os.path.join(ssh_dir, "id_ed25519.pub")


def ensure_ssh_pubkey(path: Optional[str] = None) -> None:
    """
    Загрузить содержимое pub-ключа в аккаунт.
    На Windows `vastai create ssh-key C:\\...\\id_ed25519.pub` сохраняет ПУТЬ как ключ — нельзя.
    """
    if path is None:
        path = default_ssh_pubkey()
    if not os.path.isfile(path):
        sys.exit(
            f"SSH pub key не найден: {path}\n"
            "Создай пару: ssh-keygen -t ed25519  (или передай --ssh-pub к существующему .pub)"
        )
    with open(path, "r", encoding="utf-8") as f:
        material = f.read().strip()
    if not material.startswith(("ssh-", "ecdsa-", "sk-")):
        sys.exit(f"Не похоже на OpenSSH public key: {path}")
    proc = run_vastai(["create", "ssh-key", material], raw=True)
    # успех или уже есть — оба ок; ошибки покажем
    if proc.returncode != 0:
        err = ((proc.stderr or "") + (proc.stdout or "")).strip()
        # дубликат ключа не всегда failure — печатаем кратко
        print(f"ssh-key: {err[:300]}", file=sys.stderr)
    else:
        print("ssh-key: uploaded (material, not path)", file=sys.stderr)
