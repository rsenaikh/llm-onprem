#!/usr/bin/env python3
"""Ждать status=running. Пример: python scripts/vast/vast-wait.py 12345678"""

from __future__ import annotations

import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vast_lib import parse_json_stdout, require_api_key, run_vastai

BAD = {"exited", "offline", "unknown", "error"}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("instance_id", type=int)
    p.add_argument("--timeout", type=int, default=900, help="секунд")
    p.add_argument("--interval", type=int, default=15)
    args = p.parse_args()
    require_api_key()

    deadline = time.time() + args.timeout
    while time.time() < deadline:
        proc = run_vastai(["show", "instance", str(args.instance_id)], raw=True)
        data = parse_json_stdout(proc)
        status = None
        if isinstance(data, dict):
            # actual_status часто null, пока смотрим cur_state
            raw = data.get("actual_status") or data.get("cur_state") or data.get("status") or ""
            status = str(raw).lower()
            disk = data.get("disk_space")
            gpu = data.get("gpu_name")
            dph = data.get("dph_total")
        else:
            disk = gpu = dph = None
        print(
            f"instance={args.instance_id} status={status!r} gpu={gpu} disk={disk} $/h={dph}"
        )
        if status == "running":
            # Prefer direct IP:mapped-port — proxy sshN.vast.ai:ssh_port often Connection refused.
            direct = None
            proxy_host = proxy_port = None
            if isinstance(data, dict):
                ip = data.get("public_ipaddr")
                mapped = None
                ports = data.get("ports") or {}
                for entry in ports.get("22/tcp") or []:
                    if entry.get("HostPort"):
                        mapped = entry["HostPort"]
                        break
                if ip and mapped:
                    direct = f"ssh -p {mapped} root@{ip}"
                proxy_host, proxy_port = data.get("ssh_host"), data.get("ssh_port")
            url = run_vastai(["ssh-url", str(args.instance_id)])
            raw_url = (url.stdout or "").strip()
            if direct:
                print(direct)
            elif raw_url.startswith("ssh://"):
                # ssh://root@host:port → OpenSSH one-liner
                rest = raw_url[len("ssh://") :]
                user_host, _, port = rest.rpartition(":")
                print(f"ssh -p {port} {user_host}")
            elif raw_url:
                print(raw_url)
            if proxy_host and proxy_port:
                print(
                    f"# proxy (часто refused): ssh -p {proxy_port} root@{proxy_host}",
                    file=sys.stderr,
                )
            return
        if status in BAD:
            sys.exit(f"Плохой статус {status!r}: destroy и другой оффер")
        time.sleep(args.interval)
    sys.exit("timeout waiting for running")


if __name__ == "__main__":
    main()
