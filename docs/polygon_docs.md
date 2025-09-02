Polygon Futures API — Working Notes

Scope
- Summarize confirmed endpoints/behavior for Polygon futures (contracts, trades, quotes, aggregates) and note current entitlement limits observed with the provided key.

Key Takeaways
- Authentication works: API responds with structured JSON and meaningful errors. No 401s were observed.
- Entitlements: Futures trades and quotes return 403 NOT_AUTHORIZED on this key on classic endpoints. Minute aggregates for continuous futures returned OK but with 0 results in the tested window; reference discovery for futures returned empty sets. This likely indicates the account does not include futures entitlements and/or the requested series is not available under the current plan.
- Continuous ticker format: Polygon uses the `C:` prefix for continuous futures (e.g., `C:MNQ`, `C:NQ`, `C:ES`). Contract‑specific symbols exist as well (see contracts endpoint in docs), but were not retrievable via the reference API with this key.

What We Tested (with outcomes)
- Aggregates (minute): `GET /v2/aggs/ticker/C:MNQ/range/1/minute/2025-08-01/2025-08-02`
  - Result: 200 OK, `resultsCount: 0` (no data returned). Endpoint validated timespan when incorrect (`min` vs `minute`).
- Trades (event‑level): `GET /v3/trades/C:MNQ?timestamp_gte=2025-08-01&timestamp_lt=2025-08-02&limit=1&sort=asc`
  - Result: 403 NOT_AUTHORIZED — “You are not entitled to this data.”
- Quotes (top‑of‑book): `GET /v3/quotes/C:MNQ?timestamp_gte=2025-08-01&timestamp_lt=2025-08-02&limit=1&sort=asc`
  - Result: 403 NOT_AUTHORIZED.
- Reference — tickers: `GET /v3/reference/tickers?market=futures&active=true&limit=3`
  - Result: 200 OK, empty `results`.
- Reference — futures exchanges: `GET /v3/reference/exchanges?asset_class=futures&limit=50`
  - Result: 200 OK, empty `results`.
- Reference — futures conditions: `GET /v3/reference/conditions?asset_class=futures&limit=200`
  - Result: 200 OK, empty `results`.
- Reference — futures contracts:
  - Tried `GET /v3/reference/contracts?asset_class=futures` and `GET /v3/reference/futures/contracts`.
  - Result: 404 Not Found for both paths (the public docs page is client‑rendered; the exact path likely differs).

Notes & Gotchas
- Timespan name for aggregates must be a word (e.g., `minute`, `hour`), not shorthand (`min`). The API returns a clear error if invalid.
- Futures trades/quotes often require paid entitlements; without them, the API returns 403 even if the key itself is valid.
- The `/docs` pages are rendered by client JS; direct scraping yields HTML stubs. Use the REST base (`https://api.polygon.io`) for truth and check your Dashboard for plan scope.

Likely Correct Endpoints (per Polygon patterns)
- Contracts index (per docs slug): “All Contracts | Futures REST API” suggests a path under Reference.
  - Expect something like: `GET /v3/reference/contracts` with `asset_class=futures` and filters like `product_code`, `as_of`, `active`.
- Continuous/event data:
  - Trades: `GET /v3/trades/{ticker}` with `timestamp_gte`, `timestamp_lt`, `limit`, `sort`.
  - Quotes: `GET /v3/quotes/{ticker}` with same params.
  - Minute aggregates: `GET /v2/aggs/ticker/{ticker}/range/{multiplier}/{timespan}/{from}/{to}`.

Beta Futures REST (new base)
- The public docs and your cheat sheet reference beta paths like `/futures/vX/...` (products, contracts, trades, quotes, aggs). We probed `/futures/v1/...` for representative endpoints and received 404 Not Found across products, contracts, trades, quotes, and aggs. This suggests either:
  - The beta futures REST is not enabled for this account or on this cluster, or
  - The version (v1) or exact path differs from the current deployment. Re-check the docs for the active version and base path.

Symbol Conventions (futures)
- Continuous series: `C:ES`, `C:NQ`, `C:MNQ`, etc.
- Contract‑specific series: contract code per exchange month/year (consult the contracts endpoint once accessible).

Next Steps
- Verify plan entitlements in Polygon Dashboard: ensure “Futures” real‑time/historical is included. Without it, trades/quotes will remain 403 and some reference endpoints may return empty results.
- If you do have futures access, try a known in‑plan symbol/date:
  - Quick stock sanity check to validate the key: `GET /v2/aggs/ticker/SPY/range/1/minute/2025-08-01/2025-08-02` should return data on any plan that includes stocks.
  - Then re‑try futures aggs and the contracts index.
- If you want, I can scaffold a `scripts/fetch_polygon_mnq.py` that:
  - Loads `.env`, fetches trades/quotes/aggs with pagination and retries.
  - Writes to `derived/raw/polygon/` as Parquet.
  - Redacts the key in logs and supports `--ticker` (`C:MNQ` or specific contracts) and date ranges.

Appendix — Captured Responses
- See `docs_cache/` for small cached snippets (with the API key redacted in text outputs).
