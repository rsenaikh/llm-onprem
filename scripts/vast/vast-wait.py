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
            url = run_vastai(["ssh-url", str(args.instance_id)])
            print((url.stdout or "").strip())
            if isinstance(data, dict):
                host = data.get("ssh_host")
                port = data.get("ssh_port")
                if host and port:
                    print(f"ssh -p {port} root@{host}")
            return
        if status in BAD:
            sys.exit(f"Плохой статус {status!r}: destroy и другой оффер")
        time.sleep(args.interval)
    sys.exit("timeout waiting for running")


if __name__ == "__main__":
    main()
