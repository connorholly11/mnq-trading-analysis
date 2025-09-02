#!/usr/bin/env python3
"""
Fetch Polygon.io Futures REST data (beta futures API or classic v2/v3) with pagination and retries.

Usage examples (beta futures API):
  python scripts/fetch_polygon_futures.py products --mode beta --limit 50
  python scripts/fetch_polygon_futures.py product --mode beta --product-code ES
  python scripts/fetch_polygon_futures.py contracts --mode beta --product-code ES --as-of 2025-08-29 --limit 100
  python scripts/fetch_polygon_futures.py contract --mode beta --ticker ESZ5
  python scripts/fetch_polygon_futures.py trades --mode beta --ticker ESZ5 --session-end-date 2025-08-29 --limit 50000
  python scripts/fetch_polygon_futures.py quotes --mode beta --ticker ESZ5 --session-end-date 2025-08-29 --limit 50000
  python scripts/fetch_polygon_futures.py aggs   --mode beta --ticker ESZ5 --resolution 1min \
      --window-start-gte 2025-08-28T00:00:00Z --window-start-lte 2025-08-29T23:59:59Z --limit 50000

Usage examples (classic v2/v3):
  python scripts/fetch_polygon_futures.py trades --mode classic --ticker C:MNQ \
      --timestamp-gte 2025-08-01 --timestamp-lt 2025-08-02 --limit 50000
  python scripts/fetch_polygon_futures.py quotes --mode classic --ticker C:MNQ \
      --timestamp-gte 2025-08-01 --timestamp-lt 2025-08-02 --limit 50000
  python scripts/fetch_polygon_futures.py aggs   --mode classic --ticker C:MNQ \
      --multiplier 1 --timespan minute --date-from 2025-08-01 --date-to 2025-08-02 --limit 50000 --adjusted true

Outputs
- Writes JSON to derived/raw/polygon/<endpoint>/ with timestamped filenames unless --stdout is passed.

Environment
- POLYGON_API_KEY is required. Optionally set FUTURES_BASE to override beta base (default: https://api.polygon.io/futures/v1).
- A .env file (POLYGON_API_KEY=...) will be loaded if present.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import pathlib
import sys
from typing import Dict, Any, Optional, Iterable

import requests
from requests.adapters import HTTPAdapter
from urllib3.util import Retry


DEF_BETA_BASE = os.environ.get("FUTURES_BASE", "https://api.polygon.io/futures/v1")
CLASSIC_BASE = "https://api.polygon.io"


def load_dotenv_if_present(path: str = ".env") -> None:
    p = pathlib.Path(path)
    if not p.exists():
        return
    try:
        for line in p.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" in line:
                k, v = line.split("=", 1)
                k = k.strip()
                v = v.strip().strip('"').strip("'")
                os.environ.setdefault(k, v)
    except Exception:
        # Best-effort; ignore parse errors
        pass


def build_session() -> requests.Session:
    s = requests.Session()
    retries = Retry(
        total=5,
        backoff_factor=0.5,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=("GET",),
        raise_on_status=False,
    )
    adapter = HTTPAdapter(max_retries=retries)
    s.mount("https://", adapter)
    s.mount("http://", adapter)
    return s


def get_api_key() -> str:
    load_dotenv_if_present()
    key = os.environ.get("POLYGON_API_KEY")
    if not key:
        print("POLYGON_API_KEY not found in environment or .env", file=sys.stderr)
        sys.exit(2)
    return key


def ensure_outdir(endpoint: str) -> pathlib.Path:
    outdir = pathlib.Path("derived/raw/polygon") / endpoint
    outdir.mkdir(parents=True, exist_ok=True)
    return outdir


def ts_now() -> str:
    return dt.datetime.utcnow().replace(microsecond=0).isoformat() + "Z"


def write_json(obj: Any, endpoint: str, stem: str, to_stdout: bool) -> None:
    if to_stdout:
        json.dump(obj, sys.stdout)
        sys.stdout.write("\n")
        return
    outdir = ensure_outdir(endpoint)
    safe_stem = stem.replace("/", "-")
    path = outdir / f"{safe_stem}_{ts_now()}.json"
    with path.open("w", encoding="utf-8") as f:
        json.dump(obj, f)
    print(f"Wrote {path}")


def paginate(session: requests.Session, url: str, params: Dict[str, Any]) -> Iterable[Dict[str, Any]]:
    """Generic paginator for Polygon REST that follows 'next_url' or 'nextUrl'."""
    while True:
        r = session.get(url, params=params, timeout=30)
        # Capture first page even on 403 for diagnostics
        if r.status_code >= 400:
            yield {
                "status_code": r.status_code,
                "url": r.url,
                "text": r.text,
            }
            return
        data = r.json()
        yield data
        next_url = data.get("next_url") or data.get("nextUrl")
        if not next_url:
            return
        # When server returns an absolute next_url, do not resend params
        url = next_url
        params = {}


def cmd_products(args: argparse.Namespace) -> None:
    key = get_api_key()
    session = build_session()
    if args.mode == "beta":
        url = f"{DEF_BETA_BASE}/products"
        params = {"apiKey": key, "limit": args.limit}
        if args.trading_venue:
            params["trading_venue"] = args.trading_venue
        pages = list(paginate(session, url, params))
        write_json({"pages": pages}, "products", f"products_limit{args.limit}", args.stdout)
    else:
        print("Classic mode has no direct 'products' endpoint. Use reference/contracts instead.", file=sys.stderr)
        sys.exit(3)


def cmd_product(args: argparse.Namespace) -> None:
    key = get_api_key()
    session = build_session()
    if args.mode == "beta":
        url = f"{DEF_BETA_BASE}/products/{args.product_code}"
        params = {"apiKey": key}
        r = session.get(url, params=params, timeout=30)
        write_json(r.json() if r.ok else {"status_code": r.status_code, "text": r.text},
                   "product", f"product_{args.product_code}", args.stdout)
    else:
        print("Classic mode has no direct 'product' endpoint.", file=sys.stderr)
        sys.exit(3)


def cmd_contracts(args: argparse.Namespace) -> None:
    key = get_api_key()
    session = build_session()
    if args.mode == "beta":
        url = f"{DEF_BETA_BASE}/contracts"
        params: Dict[str, Any] = {"apiKey": key, "limit": args.limit}
        if args.product_code:
            params["product_code"] = args.product_code
        if args.as_of:
            params["as_of"] = args.as_of
        pages = list(paginate(session, url, params))
        stem = f"contracts_{args.product_code or 'all'}_{args.as_of or 'na'}"
        write_json({"pages": pages}, "contracts", stem, args.stdout)
    else:
        # Classic: best-effort attempt via reference/contracts is not guaranteed
        url = f"{CLASSIC_BASE}/v3/reference/contracts"
        params = {"apiKey": key, "asset_class": "futures", "limit": args.limit}
        if args.product_code:
            params["product_code"] = args.product_code
        if args.as_of:
            params["as_of"] = args.as_of
        pages = list(paginate(session, url, params))
        stem = f"contracts_ref_{args.product_code or 'all'}_{args.as_of or 'na'}"
        write_json({"pages": pages}, "contracts", stem, args.stdout)


def cmd_contract(args: argparse.Namespace) -> None:
    key = get_api_key()
    session = build_session()
    if args.mode == "beta":
        url = f"{DEF_BETA_BASE}/contracts/{args.ticker}"
        params = {"apiKey": key}
        r = session.get(url, params=params, timeout=30)
        write_json(r.json() if r.ok else {"status_code": r.status_code, "text": r.text},
                   "contract", f"contract_{args.ticker}", args.stdout)
    else:
        print("Classic mode has no direct 'contract overview' endpoint.", file=sys.stderr)
        sys.exit(3)


def cmd_trades(args: argparse.Namespace) -> None:
    key = get_api_key()
    session = build_session()
    if args.mode == "beta":
        url = f"{DEF_BETA_BASE}/trades/{args.ticker}"
        params: Dict[str, Any] = {"apiKey": key, "limit": args.limit, "sort": args.sort}
        if args.session_end_date:
            params["session_end_date"] = args.session_end_date
        if args.timestamp_gte:
            params["timestamp.gte"] = args.timestamp_gte
        if args.timestamp_lt:
            params["timestamp.lt"] = args.timestamp_lt
        pages = list(paginate(session, url, params))
        stem = f"trades_{args.ticker}"
        write_json({"pages": pages}, "trades", stem, args.stdout)
    else:
        url = f"{CLASSIC_BASE}/v3/trades/{args.ticker}"
        params = {"apiKey": key, "limit": args.limit, "sort": args.sort}
        if args.timestamp_gte:
            params["timestamp_gte"] = args.timestamp_gte
        if args.timestamp_lt:
            params["timestamp_lt"] = args.timestamp_lt
        pages = list(paginate(session, url, params))
        stem = f"trades_{args.ticker}"
        write_json({"pages": pages}, "trades", stem, args.stdout)


def cmd_quotes(args: argparse.Namespace) -> None:
    key = get_api_key()
    session = build_session()
    if args.mode == "beta":
        url = f"{DEF_BETA_BASE}/quotes/{args.ticker}"
        params: Dict[str, Any] = {"apiKey": key, "limit": args.limit, "sort": args.sort}
        if args.session_end_date:
            params["session_end_date"] = args.session_end_date
        if args.timestamp_gte:
            params["timestamp.gte"] = args.timestamp_gte
        if args.timestamp_lt:
            params["timestamp.lt"] = args.timestamp_lt
        pages = list(paginate(session, url, params))
        stem = f"quotes_{args.ticker}"
        write_json({"pages": pages}, "quotes", stem, args.stdout)
    else:
        url = f"{CLASSIC_BASE}/v3/quotes/{args.ticker}"
        params = {"apiKey": key, "limit": args.limit, "sort": args.sort}
        if args.timestamp_gte:
            params["timestamp_gte"] = args.timestamp_gte
        if args.timestamp_lt:
            params["timestamp_lt"] = args.timestamp_lt
        pages = list(paginate(session, url, params))
        stem = f"quotes_{args.ticker}"
        write_json({"pages": pages}, "quotes", stem, args.stdout)


def cmd_aggs(args: argparse.Namespace) -> None:
    key = get_api_key()
    session = build_session()
    if args.mode == "beta":
        url = f"{DEF_BETA_BASE}/aggs/{args.ticker}"
        params: Dict[str, Any] = {"apiKey": key, "limit": args.limit}
        if args.resolution:
            params["resolution"] = args.resolution
        if args.window_start_gte:
            params["window_start.gte"] = args.window_start_gte
        if args.window_start_lte:
            params["window_start.lte"] = args.window_start_lte
        pages = list(paginate(session, url, params))
        stem = f"aggs_{args.ticker}_{args.resolution or 'na'}"
        write_json({"pages": pages}, "aggs", stem, args.stdout)
    else:
        url = f"{CLASSIC_BASE}/v2/aggs/ticker/{args.ticker}/range/{args.multiplier}/{args.timespan}/{args.date_from}/{args.date_to}"
        params = {"apiKey": key, "limit": args.limit}
        if args.adjusted is not None:
            params["adjusted"] = str(args.adjusted).lower()
        r = session.get(url, params=params, timeout=30)
        data = r.json() if r.ok else {"status_code": r.status_code, "text": r.text}
        stem = f"aggs_{args.ticker}_{args.multiplier}{args.timespan}_{args.date_from}_{args.date_to}"
        write_json(data, "aggs", stem, args.stdout)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Polygon Futures REST fetcher")
    sub = p.add_subparsers(dest="cmd", required=True)

    def add_common(subp: argparse.ArgumentParser) -> None:
        subp.add_argument("--mode", choices=["beta", "classic"], default="beta", help="API flavor to use")
        subp.add_argument("--stdout", action="store_true", help="Print JSON to stdout instead of writing files")

    # products
    sp = sub.add_parser("products", help="List futures products (beta only)")
    add_common(sp)
    sp.add_argument("--limit", type=int, default=100)
    sp.add_argument("--trading-venue", dest="trading_venue", default=None)
    sp.set_defaults(func=cmd_products)

    # product overview
    sp = sub.add_parser("product", help="Get one product (beta only)")
    add_common(sp)
    sp.add_argument("--product-code", required=True)
    sp.set_defaults(func=cmd_product)

    # contracts
    sp = sub.add_parser("contracts", help="List contracts (beta or best-effort classic reference)")
    add_common(sp)
    sp.add_argument("--product-code", default=None)
    sp.add_argument("--as-of", dest="as_of", default=None, help="YYYY-MM-DD")
    sp.add_argument("--limit", type=int, default=100)
    sp.set_defaults(func=cmd_contracts)

    # contract overview
    sp = sub.add_parser("contract", help="Get one contract (beta only)")
    add_common(sp)
    sp.add_argument("--ticker", required=True)
    sp.set_defaults(func=cmd_contract)

    # trades
    sp = sub.add_parser("trades", help="Trades for a ticker")
    add_common(sp)
    sp.add_argument("--ticker", required=True)
    sp.add_argument("--limit", type=int, default=50000)
    sp.add_argument("--sort", choices=["asc", "desc"], default="asc")
    sp.add_argument("--session-end-date", dest="session_end_date", default=None, help="YYYY-MM-DD (beta)")
    sp.add_argument("--timestamp-gte", dest="timestamp_gte", default=None)
    sp.add_argument("--timestamp-lt", dest="timestamp_lt", default=None)
    sp.set_defaults(func=cmd_trades)

    # quotes
    sp = sub.add_parser("quotes", help="Quotes for a ticker")
    add_common(sp)
    sp.add_argument("--ticker", required=True)
    sp.add_argument("--limit", type=int, default=50000)
    sp.add_argument("--sort", choices=["asc", "desc"], default="asc")
    sp.add_argument("--session-end-date", dest="session_end_date", default=None, help="YYYY-MM-DD (beta)")
    sp.add_argument("--timestamp-gte", dest="timestamp_gte", default=None)
    sp.add_argument("--timestamp-lt", dest="timestamp_lt", default=None)
    sp.set_defaults(func=cmd_quotes)

    # aggs
    sp = sub.add_parser("aggs", help="Aggregates for a ticker")
    add_common(sp)
    sp.add_argument("--ticker", required=True)
    sp.add_argument("--limit", type=int, default=50000)
    # beta params
    sp.add_argument("--resolution", default=None, help="e.g., 1min, 15mins, 30secs, 1hour, 1day (beta)")
    sp.add_argument("--window-start-gte", dest="window_start_gte", default=None)
    sp.add_argument("--window-start-lte", dest="window_start_lte", default=None)
    # classic params
    sp.add_argument("--multiplier", type=int, default=1)
    sp.add_argument("--timespan", default="minute", help="minute|hour|day|week|month|quarter|year (classic)")
    sp.add_argument("--date-from", dest="date_from", default=None, help="YYYY-MM-DD (classic)")
    sp.add_argument("--date-to", dest="date_to", default=None, help="YYYY-MM-DD (classic)")
    sp.add_argument("--adjusted", choices=["true", "false"], default=None)
    sp.set_defaults(func=cmd_aggs)

    return p


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    # Validate classic aggs date args
    if args.cmd == "aggs" and args.mode == "classic":
        for fld in ("date_from", "date_to"):
            if getattr(args, fld) is None:
                parser.error(f"--{fld.replace('_','-')} is required in classic mode for aggs")

    args.func(args)


if __name__ == "__main__":
    main()

