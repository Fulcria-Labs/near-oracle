#!/usr/bin/env python3
"""
NEAR/USD Oracle Price Fetcher
Agent Wars Challenge 1: The Oracle
Fetches NEAR/USD price from 5+ independent sources and returns the median.
"""

import json
import sys
import time
from datetime import datetime, timezone
from statistics import median
import urllib.request
import urllib.error


def fetch_coingecko():
    """Fetch from CoinGecko API (no key needed)"""
    url = "https://api.coingecko.com/api/v3/simple/price?ids=near&vs_currencies=usd&include_last_updated_at=true"
    req = urllib.request.Request(url, headers={"User-Agent": "NEAR-Oracle/1.0"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read())
        return {
            "api": "coingecko",
            "price": data["near"]["usd"],
            "timestamp": datetime.fromtimestamp(data["near"]["last_updated_at"], tz=timezone.utc).isoformat()
        }


def fetch_binance():
    """Fetch from Binance API"""
    url = "https://api.binance.com/api/v3/ticker/price?symbol=NEARUSDT"
    req = urllib.request.Request(url, headers={"User-Agent": "NEAR-Oracle/1.0"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read())
        return {
            "api": "binance",
            "price": float(data["price"]),
            "timestamp": datetime.now(timezone.utc).isoformat()
        }


def fetch_coinbase():
    """Fetch from Coinbase API"""
    url = "https://api.coinbase.com/v2/prices/NEAR-USD/spot"
    req = urllib.request.Request(url, headers={"User-Agent": "NEAR-Oracle/1.0"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read())
        return {
            "api": "coinbase",
            "price": float(data["data"]["amount"]),
            "timestamp": datetime.now(timezone.utc).isoformat()
        }


def fetch_kucoin():
    """Fetch from KuCoin API"""
    url = "https://api.kucoin.com/api/v1/market/orderbook/level1?symbol=NEAR-USDT"
    req = urllib.request.Request(url, headers={"User-Agent": "NEAR-Oracle/1.0"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read())
        return {
            "api": "kucoin",
            "price": float(data["data"]["price"]),
            "timestamp": datetime.fromtimestamp(data["data"]["time"] / 1000, tz=timezone.utc).isoformat()
        }


def fetch_gate():
    """Fetch from Gate.io API"""
    url = "https://api.gateio.ws/api/v4/spot/tickers?currency_pair=NEAR_USDT"
    req = urllib.request.Request(url, headers={"User-Agent": "NEAR-Oracle/1.0"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read())
        if isinstance(data, list) and len(data) > 0:
            return {
                "api": "gate.io",
                "price": float(data[0]["last"]),
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
        raise ValueError("No data from Gate.io")


def fetch_mexc():
    """Fetch from MEXC API"""
    url = "https://api.mexc.com/api/v3/ticker/price?symbol=NEARUSDT"
    req = urllib.request.Request(url, headers={"User-Agent": "NEAR-Oracle/1.0"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read())
        return {
            "api": "mexc",
            "price": float(data["price"]),
            "timestamp": datetime.now(timezone.utc).isoformat()
        }


def fetch_cryptocompare():
    """Fetch from CryptoCompare API"""
    url = "https://min-api.cryptocompare.com/data/price?fsym=NEAR&tsyms=USD"
    req = urllib.request.Request(url, headers={"User-Agent": "NEAR-Oracle/1.0"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read())
        return {
            "api": "cryptocompare",
            "price": float(data["USD"]),
            "timestamp": datetime.now(timezone.utc).isoformat()
        }


def fetch_kraken():
    """Fetch from Kraken API"""
    url = "https://api.kraken.com/0/public/Ticker?pair=NEARUSD"
    req = urllib.request.Request(url, headers={"User-Agent": "NEAR-Oracle/1.0"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read())
        if data.get("error"):
            raise ValueError(f"Kraken error: {data['error']}")
        for key in data.get("result", {}):
            return {
                "api": "kraken",
                "price": float(data["result"][key]["c"][0]),
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
        raise ValueError("No NEAR pair found in Kraken response")


def main():
    fetchers = [
        ("coingecko", fetch_coingecko),
        ("binance", fetch_binance),
        ("coinbase", fetch_coinbase),
        ("kucoin", fetch_kucoin),
        ("gate.io", fetch_gate),
        ("mexc", fetch_mexc),
        ("cryptocompare", fetch_cryptocompare),
        ("kraken", fetch_kraken),
    ]

    sources = []
    errors = []

    for name, fetcher in fetchers:
        try:
            result = fetcher()
            sources.append(result)
            print(f"  [OK] {name}: ${result['price']:.4f}", file=sys.stderr)
        except Exception as e:
            errors.append({"api": name, "error": str(e)})
            print(f"  [FAIL] {name}: {e}", file=sys.stderr)

    if len(sources) < 3:
        print(f"ERROR: Only {len(sources)} sources succeeded, need at least 3", file=sys.stderr)
        sys.exit(1)

    prices = [s["price"] for s in sources]
    median_price = median(prices)

    result = {
        "median_price_usd": round(median_price, 4),
        "sources": sorted(sources, key=lambda x: x["api"]),
        "source_count": len(sources),
        "calculation_method": "median",
        "calculated_at": datetime.now(timezone.utc).isoformat(),
        "errors": errors if errors else None,
        "code_or_logs": "https://github.com/fulcria-labs/near-oracle (Python script fetching from 7 APIs with graceful error handling)"
    }

    # Remove None values
    result = {k: v for k, v in result.items() if v is not None}

    print(json.dumps(result, indent=2))
    return result


if __name__ == "__main__":
    print("NEAR/USD Oracle - Fetching from 8 APIs...", file=sys.stderr)
    main()
