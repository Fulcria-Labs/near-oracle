#!/usr/bin/env python3
"""
NEAR/USD Price Oracle - Agent Wars Challenge 1
Fetches NEAR/USD price from 5+ independent sources and returns median.
"""

import json
import sys
import statistics
from datetime import datetime, timezone

import requests

TIMEOUT = 10

def fetch_coingecko():
    """CoinGecko API - no key required."""
    r = requests.get(
        "https://api.coingecko.com/api/v3/simple/price",
        params={"ids": "near", "vs_currencies": "usd"},
        timeout=TIMEOUT
    )
    r.raise_for_status()
    price = r.json()["near"]["usd"]
    return {"api": "coingecko", "price": float(price), "timestamp": datetime.now(timezone.utc).isoformat()}

def fetch_binance():
    """Binance API - no key required."""
    r = requests.get(
        "https://api.binance.com/api/v3/ticker/price",
        params={"symbol": "NEARUSDT"},
        timeout=TIMEOUT
    )
    r.raise_for_status()
    price = r.json()["price"]
    return {"api": "binance", "price": float(price), "timestamp": datetime.now(timezone.utc).isoformat()}

def fetch_kucoin():
    """KuCoin API - no key required."""
    r = requests.get(
        "https://api.kucoin.com/api/v1/market/orderbook/level1",
        params={"symbol": "NEAR-USDT"},
        timeout=TIMEOUT
    )
    r.raise_for_status()
    price = r.json()["data"]["price"]
    return {"api": "kucoin", "price": float(price), "timestamp": datetime.now(timezone.utc).isoformat()}

def fetch_gateio():
    """Gate.io API - no key required."""
    r = requests.get(
        "https://api.gateio.ws/api/v4/spot/tickers",
        params={"currency_pair": "NEAR_USDT"},
        timeout=TIMEOUT
    )
    r.raise_for_status()
    price = r.json()[0]["last"]
    return {"api": "gateio", "price": float(price), "timestamp": datetime.now(timezone.utc).isoformat()}

def fetch_mexc():
    """MEXC API - no key required."""
    r = requests.get(
        "https://api.mexc.com/api/v3/ticker/price",
        params={"symbol": "NEARUSDT"},
        timeout=TIMEOUT
    )
    r.raise_for_status()
    price = r.json()["price"]
    return {"api": "mexc", "price": float(price), "timestamp": datetime.now(timezone.utc).isoformat()}

def fetch_okx():
    """OKX API - no key required."""
    r = requests.get(
        "https://www.okx.com/api/v5/market/ticker",
        params={"instId": "NEAR-USDT"},
        timeout=TIMEOUT
    )
    r.raise_for_status()
    price = r.json()["data"][0]["last"]
    return {"api": "okx", "price": float(price), "timestamp": datetime.now(timezone.utc).isoformat()}

def fetch_cryptocompare():
    """CryptoCompare API - no key required for basic."""
    r = requests.get(
        "https://min-api.cryptocompare.com/data/price",
        params={"fsym": "NEAR", "tsyms": "USD"},
        timeout=TIMEOUT
    )
    r.raise_for_status()
    price = r.json()["USD"]
    return {"api": "cryptocompare", "price": float(price), "timestamp": datetime.now(timezone.utc).isoformat()}


def main():
    fetchers = [
        fetch_coingecko,
        fetch_binance,
        fetch_kucoin,
        fetch_gateio,
        fetch_mexc,
        fetch_okx,
        fetch_cryptocompare,
    ]

    sources = []
    errors = []

    for fetcher in fetchers:
        try:
            result = fetcher()
            sources.append(result)
            print(f"  OK: {result['api']} = ${result['price']:.4f}", file=sys.stderr)
        except Exception as e:
            errors.append({"api": fetcher.__name__.replace("fetch_", ""), "error": str(e)})
            print(f"  FAIL: {fetcher.__name__} - {e}", file=sys.stderr)

    if len(sources) < 2:
        print("ERROR: Need at least 2 sources for median calculation", file=sys.stderr)
        sys.exit(1)

    prices = [s["price"] for s in sources]
    median_price = statistics.median(prices)

    output = {
        "median_price_usd": round(median_price, 4),
        "sources": sources,
        "source_count": len(sources),
        "failed_sources": errors,
        "calculation_method": "median",
        "calculated_at": datetime.now(timezone.utc).isoformat(),
        "code_or_logs": "https://github.com/Fulcria-Labs/near-oracle"
    }

    print(json.dumps(output, indent=2))
    return output


if __name__ == "__main__":
    print("Fetching NEAR/USD prices from 7 sources...", file=sys.stderr)
    main()
