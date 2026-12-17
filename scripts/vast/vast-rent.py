#!/usr/bin/env python3
"""
Аренда инстанса под лабу.

  python scripts/vast/vast-rent.py --offer-id 12345 --yes
  python scripts/vast/vast-rent.py --auto --vm --yes   # топ после фильтров (деньги!)
"""

from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vast_lib import (
    FALLBACK_IMAGE,
    LAB_QUERY,
    VM_IMAGE,
    ensure_ssh_pubkey,
    format_offer,
    parse_json_stdout,
    redact_secrets,
    require_api_key,
    run_vastai,
    search_offers,
)


def main() -> None:
    p = argparse.ArgumentParser(description="Rent Vast instance for the lab")
    p.add_argument("--offer-id", type=int, default=None)
    p.add_argument("--auto", action="store_true", help="топ оффер из поиска")
    p.add_argument("--vm", action="store_true", help="требовать vms_enabled")
    p.add_argument("--docker", action="store_true", help="не требовать VM")
    p.add_argument("--allow-shared", action="store_true")
    p.add_argument("--disk", type=float, default=64.0)
    p.add_argument("--image", default=None)
    p.add_argument("--order", default="dph-")
    p.add_argument("--min-rel", type=float, default=0.95)
    p.add_argument(
        "--ssh-pub",
        default=None,
        help="путь к *.pub (без флага: id_ed25519.pub, затем id_rsa.pub)",
    )
    p.add_argument("--skip-ssh", action="store_true")
    p.add_argument("--yes", action="store_true", help="реально создать")
    args = p.parse_args()
    require_api_key()

    use_vm = not args.docker
    if args.vm:
        use_vm = True
    image = args.image or (VM_IMAGE if use_vm else FALLBACK_IMAGE)

    offer_id = args.offer_id
    if offer_id is None:
        if not args.auto:
            sys.exit("Укажи --offer-id N или --auto")
        rows = search_offers(
            query=LAB_QUERY,
            limit=5,
            order=args.order,
            want_vm=use_vm,
            full_gpu=not args.allow_shared,
            min_reliability=args.min_rel,
        )
        if not rows:
            sys.exit("Нет офферов после фильтров")
        print("candidates:", file=sys.stderr)
        for r in rows:
            print("  " + format_offer(r), file=sys.stderr)
        offer_id = int(rows[0].get("id") or rows[0].get("ask_contract_id"))
        print(f"picked {format_offer(rows[0])}", file=sys.stderr)

    if not args.skip_ssh:
        ensure_ssh_pubkey(args.ssh_pub)

    cmd = [
        "create",
        "instance",
        str(offer_id),
        "--image",
        image,
        "--disk",
        str(args.disk),
        "--ssh",
        "--direct",
    ]
    print("vastai " + " ".join(cmd), file=sys.stderr)
    print(
        "note: запрошенный --disk может быть урезан оффером (факт смотри в show instance)",
        file=sys.stderr,
    )
    if not args.yes:
        print("dry-run: добавь --yes чтобы арендовать", file=sys.stderr)
        return

    proc = run_vastai(cmd, raw=True)
    data = parse_json_stdout(proc)
    print(json.dumps(redact_secrets(data), indent=2, ensure_ascii=False))
    if isinstance(data, dict) and data.get("new_contract"):
        print(f"INSTANCE_ID={data['new_contract']}")


if __name__ == "__main__":
    main()
