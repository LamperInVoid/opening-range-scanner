# Architecture

Excel reader validates and deduplicates symbols. Provider adapters expose opening ranges and quote batches. Strategy maintains per-symbol in-memory signal state independently of broker APIs. CLI orchestrates the session, pacing, error handling and display. Simulation uses deterministic synthetic prices. No persistence or order execution. Live adapter assumes Fyers v3 response schema; verify against actual SDK before use.

The Excel workbook is opened read-only. Windows deployments use the declared tzdata package for IANA Asia/Kolkata session time.
- Offline fixtures and CI use data/watchlist.sample.xlsx. Broker candle timing is exercised with a mocked provider.
