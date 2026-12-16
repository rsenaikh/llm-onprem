#!/usr/bin/env python3
"""Уничтожить инстанс. Пример: python scripts/vast/vast-destroy.py 12345678 --yes"""

from __future__ import annotations

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vast_lib import parse_json_stdout, require_api_key, run_vastai


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("instance_id", type=int)
    p.add_argument("--yes", action="store_true")
    args = p.parse_args()
    require_api_key()

    cmd = ["destroy", "instance", str(args.instance_id)]
    print("vastai " + " ".join(cmd), file=sys.stderr)
    if not args.yes:
        print("dry-run: добавь --yes", file=sys.stderr)
        return
    proc = run_vastai(cmd, raw=True)
    print(parse_json_stdout(proc))


if __name__ == "__main__":
    main()
