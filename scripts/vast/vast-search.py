#!/usr/bin/env python3
"""Поиск офферов под лабу. Пример: python scripts/vast/vast-search.py --vm --limit 10"""

from __future__ import annotations

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vast_lib import LAB_QUERY, format_offer, require_api_key, search_offers


def main() -> None:
    p = argparse.ArgumentParser(description="Search Vast offers for the lab")
    p.add_argument("--vm", action="store_true", help="только VM (клиентский фильтр vms_enabled)")
    p.add_argument("--docker", action="store_true", help="без требования VM")
    p.add_argument("--allow-shared", action="store_true", help="разрешить gpu_frac < 1")
    p.add_argument("--limit", type=int, default=10)
    p.add_argument("-o", "--order", default="dph-")
    p.add_argument("--query", default=LAB_QUERY, help="CLI query (без vms_enabled=)")
    p.add_argument("--min-rel", type=float, default=0.95)
    args = p.parse_args()
    require_api_key()

    want_vm = True
    if args.docker and not args.vm:
        want_vm = False
    elif args.vm:
        want_vm = True
    else:
        want_vm = True  # дефолт лабы — VM

    print(
        f"query={args.query!r} want_vm={want_vm} full_gpu={not args.allow_shared}",
        file=sys.stderr,
    )
    full_gpu = not args.allow_shared
    rows = search_offers(
        query=args.query,
        limit=args.limit,
        order=args.order,
        want_vm=want_vm,
        full_gpu=full_gpu,
        min_reliability=args.min_rel,
    )
    if not rows and full_gpu and want_vm:
        print(
            "Нет VM с gpu_frac=1; показываю shared VM (осторожно: не вся карта).",
            file=sys.stderr,
        )
        rows = search_offers(
            query=args.query,
            limit=args.limit,
            order=args.order,
            want_vm=True,
            full_gpu=False,
            min_reliability=args.min_rel,
        )
    if not rows:
        print("Нет офферов. Попробуй --docker / --allow-shared / --min-rel 0.9")
        sys.exit(1)
    for row in rows:
        print(format_offer(row))


if __name__ == "__main__":
    main()
