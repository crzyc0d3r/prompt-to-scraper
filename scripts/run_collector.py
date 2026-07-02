#!/usr/bin/env python3
"""Trigger a published Bright Data collector, poll for results, write JSON.

This is the standalone client half of the prompt-to-scraper workflow: once
Scraper Studio has generated and published a collector for your target site,
this script turns it into a callable data feed.

Usage:
    export BRIGHTDATA_API_TOKEN="..."
    python scripts/run_collector.py --collector-id c_abc123 \
        --input '{"url": "https://example.com/page"}' --out records.json

Endpoint defaults follow Bright Data's collector API conventions; override
them with --trigger-url / --dataset-url if your account uses a different
surface (see their docs).
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time

import requests

DEFAULT_TRIGGER_URL = "https://api.brightdata.com/dca/trigger"
DEFAULT_DATASET_URL = "https://api.brightdata.com/dca/dataset"


def _headers(token: str) -> dict:
    return {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }


def trigger(token: str, trigger_url: str, collector_id: str, payload: list) -> str:
    """Start a collector run and return the collection/response id."""
    resp = requests.post(
        trigger_url,
        params={"collector": collector_id, "queue_next": 1},
        headers=_headers(token),
        json=payload,
        timeout=60,
    )
    resp.raise_for_status()
    body = resp.json()
    for key in ("collection_id", "response_id", "id"):
        if key in body:
            return body[key]
    raise RuntimeError(f"Unexpected trigger response: {body}")


def poll(token: str, dataset_url: str, run_id: str,
         interval: float = 5.0, timeout: float = 600.0) -> list:
    """Poll the dataset endpoint until records are ready (or we time out)."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        resp = requests.get(
            dataset_url,
            params={"id": run_id},
            headers=_headers(token),
            timeout=60,
        )
        # 202 (or a pending status body) means the run is still working.
        if resp.status_code == 202:
            time.sleep(interval)
            continue
        resp.raise_for_status()
        body = resp.json()
        if isinstance(body, dict) and body.get("status") in {"building", "collecting", "pending"}:
            time.sleep(interval)
            continue
        return body if isinstance(body, list) else [body]
    raise TimeoutError(f"Collector run {run_id} did not finish within {timeout}s")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collector-id", required=True, help="Published collector id")
    parser.add_argument("--input", default='{"url": ""}',
                        help='JSON object (or list of objects) of collector inputs')
    parser.add_argument("--out", default="records.json", help="Output JSON file")
    parser.add_argument("--trigger-url", default=DEFAULT_TRIGGER_URL)
    parser.add_argument("--dataset-url", default=DEFAULT_DATASET_URL)
    parser.add_argument("--poll-interval", type=float, default=5.0)
    parser.add_argument("--timeout", type=float, default=600.0)
    args = parser.parse_args()

    token = os.environ.get("BRIGHTDATA_API_TOKEN")
    if not token:
        print("error: set the BRIGHTDATA_API_TOKEN environment variable", file=sys.stderr)
        return 1

    payload = json.loads(args.input)
    if isinstance(payload, dict):
        payload = [payload]

    print(f"triggering collector {args.collector_id} ...")
    run_id = trigger(token, args.trigger_url, args.collector_id, payload)
    print(f"run id: {run_id}; polling every {args.poll_interval}s ...")
    records = poll(token, args.dataset_url, run_id,
                   interval=args.poll_interval, timeout=args.timeout)

    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(records, fh, indent=2, ensure_ascii=False)
    print(f"wrote {len(records)} record(s) to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
