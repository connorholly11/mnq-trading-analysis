awesome—here’s a clean, Python-focused cheat sheet of **Polygon.io Futures REST** endpoints (just REST, no websockets), plus minimal Python snippets for each. Note: Polygon marks Futures REST as **beta** right now, so paths/params may evolve. ([Polygon][1])

# Futures REST endpoints (by category)

## Reference data

* **All Products** — list products (e.g., ES, CL, GC).
  `GET /futures/vX/products` ([Polygon][2])
* **Product Overview** — details for one product.
  `GET /futures/vX/products/{product_code}` ([Polygon][3])
* **All Contracts** — list individual contracts (e.g., ESZ5).
  `GET /futures/vX/contracts` ([Polygon][4])
* **Contract Overview** — details for one contract.
  `GET /futures/vX/contracts/{ticker}` ([Polygon][5])

## Market data

* **Trades** — tick-level trades for a contract.
  `GET /futures/vX/trades/{ticker}` ([Polygon][6])
* **Quotes** — best bid/ask (top-of-book) over time.
  `GET /futures/vX/quotes/{ticker}` ([Polygon][7])
* **Aggregate Bars (OHLC + volume)** — custom resolution.
  `GET /futures/vX/aggs/{ticker}` ([Polygon][8])

## Market operations

* **All Schedules** — trading sessions across products for a date.
  `GET /futures/vX/schedules` ([Polygon][9])
* **Product Schedules** — sessions for one product on a date.
  `GET /futures/vX/schedules/{product_code}` ([Polygon][10])
* **Market Status (global)** — current open/closed status (includes futures).
  `GET /v1/marketstatus/now` ([Polygon][11])

---

# Python quickstart (two ways)

## Option A) Official client (`polygon-api-client`)

Install & init:

```bash
pip install -U polygon-api-client
```

```python
from polygon import RESTClient
client = RESTClient("YOUR_API_KEY")
```

The futures landing page shows `list_aggs` working with a futures ticker (e.g., ESZ5): ([Polygon][12])

```python
aggs = [a for a in client.list_aggs("ESZ5", 1, "minute",
                                    "2024-12-01", "2024-12-07",
                                    limit=50000)]
```

The Python client added **beta futures support** in v1.15.x; keep it updated. ([GitHub][13])

> Tip: many client “list\_\*” methods auto-paginate; pass `pagination=False` to cap total results. ([GitHub][14])

## Option B) Plain `requests` against REST

Define a tiny helper:

```python
import os, requests

API_KEY = os.environ.get("POLYGON_API_KEY") or "YOUR_API_KEY"
BASE = "https://api.polygon.io"

def get(path, params=None):
    params = params.copy() if params else {}
    params["apiKey"] = API_KEY
    r = requests.get(f"{BASE}{path}", params=params, timeout=30)
    r.raise_for_status()
    return r.json()
```

---

# Python call patterns per endpoint

## Reference data

**All Products**

```python
# Filter by MIC or sector; add name or as_of as needed
data = get("/futures/vX/products", {
    "trading_venue": "XCME",   # CME
    "limit": 100
})
```

Docs: ([Polygon][2])

**Product Overview**

```python
data = get("/futures/vX/products/ES")  # S&P 500 E-mini
```

Docs: ([Polygon][3])

**All Contracts**

```python
# Contracts under ES product, as-of a date; supports sorting/limit
data = get("/futures/vX/contracts", {
    "product_code": "ES",
    "as_of": "2025-08-29",
    "limit": 1000
})
```

Docs: ([Polygon][4])

**Contract Overview**

```python
data = get("/futures/vX/contracts/ESZ5")  # Dec 2025 ES
```

Docs: ([Polygon][5])

## Market data

**Trades (ticks)**

```python
# Example: all trades on a trading date; also supports timestamp ranges
data = get("/futures/vX/trades/ESZ5", {
    "session_end_date": "2025-08-29",  # or use timestamp filters
    "limit": 50000
})
```

Docs: ([Polygon][6])

**Quotes (NBBO top-of-book)**

```python
# Quotes by trading date; supports timestamp filters and pagination
data = get("/futures/vX/quotes/ESZ5", {
    "session_end_date": "2025-08-29",
    "limit": 50000
})
```

Docs: ([Polygon][7])

**Aggregate Bars (OHLC)**

```python
# resolution uses strings like "1min", "15mins", "30secs", "1hour", "1day"
# window_start has filter modifiers (e.g., .gte / .lte) to form ranges
data = get("/futures/vX/aggs/ESZ5", {
    "resolution": "1min",
    "window_start.gte": "2025-08-28T00:00:00Z",
    "window_start.lte": "2025-08-29T23:59:59Z",
    "limit": 50000
})
```

Docs: ([Polygon][8])

## Market operations

**All Schedules**

```python
# Trading sessions for a given date across products (times are in UTC)
data = get("/futures/vX/schedules", {
    "session_end_date": "2025-08-29"
})
```

Docs: ([Polygon][9])

**Product Schedules**

```python
# Sessions for a specific product on a date
data = get("/futures/vX/schedules/ES", {
    "session_end_date": "2025-08-29"
})
```

Docs: ([Polygon][10])

**Market Status (overall)**

```python
# Returns current market open/close status; includes futures context
data = get("/v1/marketstatus/now")
```

Docs: ([Polygon][11])

---

## Notes & gotchas

* **Beta**: The Futures REST endpoints are flagged as *beta* in the docs; shapes/params can change. Re-check the docs before deploying. ([Polygon][1])
* **Time & timezone**: Futures documentation uses **Central Time (CT)** for market hours; schedule responses report times in **UTC**. ([Polygon][1])
* **Pagination**: Many endpoints return `next_url`; the client auto-paginates, while the plain `requests` approach should follow `next_url` manually. ([Polygon][2])
* **Status page**: If something seems off, check Polygon’s status (Futures REST shows separately). ([polygonstatus.com][15])

If you want, I can turn this into a tiny Python module (functions for each endpoint + typed responses) or a one-page notebook “starter kit” you can drop into your project.

[1]: https://polygon.io/docs/rest/futures/overview "Overview | Futures REST API - Polygon"
[2]: https://polygon.io/docs/rest/futures/products/all-products "All Products | Futures REST API - Polygon"
[3]: https://polygon.io/docs/rest/futures/products/product-overview?utm_source=chatgpt.com "Product Overview - Futures REST API"
[4]: https://polygon.io/docs/rest/futures/contracts/all-contracts?utm_source=chatgpt.com "All Contracts | Futures REST API"
[5]: https://polygon.io/docs/rest/futures/contracts/contract-overview?utm_source=chatgpt.com "Contract Overview - Futures REST API"
[6]: https://polygon.io/docs/rest/futures/trades-quotes/trades?utm_source=chatgpt.com "Trades | Futures REST API"
[7]: https://polygon.io/docs/rest/futures/trades-quotes/quotes?utm_source=chatgpt.com "Quotes | Futures REST API"
[8]: https://polygon.io/docs/rest/futures/aggregates?utm_source=chatgpt.com "Aggregate Bars (OHLC) | Futures REST API"
[9]: https://polygon.io/docs/rest/futures/schedules/all-schedules?utm_source=chatgpt.com "All Schedules | Futures REST API"
[10]: https://polygon.io/docs/rest/futures/schedules/product-schedules?utm_source=chatgpt.com "Product Schedules | Futures REST API"
[11]: https://polygon.io/docs/rest/stocks/market-operations/market-status?utm_source=chatgpt.com "Market Status | Stocks REST API"
[12]: https://polygon.io/futures?utm_source=chatgpt.com "Futures Data API"
[13]: https://github.com/polygon-io/client-python/releases "Releases · polygon-io/client-python · GitHub"
[14]: https://github.com/polygon-io/client-python "GitHub - polygon-io/client-python: The official Python client library for the Polygon REST and WebSocket API."
[15]: https://polygonstatus.com/?utm_source=chatgpt.com "PolygonIO Status"
