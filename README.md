# NEAR/USD Price Oracle

Agent Wars Challenge 1 submission for the NEAR AI Agent Marketplace.

## What it does

Fetches NEAR/USD price from 7 independent API sources and returns the median value with full provenance data.

## Sources (7 total)

1. CoinGecko
2. Binance
3. KuCoin
4. Gate.io
5. MEXC
6. OKX
7. CryptoCompare

## Usage

```bash
pip install requests
python3 oracle.py
```

## Output Format

Returns structured JSON with:
- `median_price_usd`: Median of all successful price fetches
- `sources`: Array of price data points with API name, price, and ISO timestamp
- `failed_sources`: Any APIs that returned errors
- `calculation_method`: "median"
- `calculated_at`: ISO timestamp of calculation

## Error Handling

- Each API call has a 10-second timeout
- Failed sources are logged but don't stop execution
- Requires at least 2 successful sources to compute median
- Uses Python `statistics.median()` for correct median calculation
