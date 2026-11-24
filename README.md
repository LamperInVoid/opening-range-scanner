# Opening Range Scanner

A reconstructed Python research utility for monitoring NSE symbols from an Excel watchlist. No order placement. The simulation uses synthetic prices, not historical performance evidence.

## Setup (PowerShell, Python 3.11+)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m scanner
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Edit `watchlist.xlsx`, sheet `Watchlist`, column `Symbol`. Plain tickers map to NSE equity symbols; explicit NSE contract symbols are accepted but not verified for F&O eligibility. Restart to reload. Only listed symbols are monitored.

## Live mode (experimental, unverified)

Install `requirements-live.txt` instead. Obtain a valid client ID and access token through your Fyers app's official authorization flow. Set `FYERS_CLIENT_ID` and `FYERS_ACCESS_TOKEN` as session environment variables without committing or logging their values. Run `python -m scanner --live --interval 10` using the virtual environment interpreter. Start after 09:30 IST; stop with Ctrl+C. No automatic login, holiday calendar, quote freshness verification or order execution. Check exchange session and broker permissions manually. History is requested once per symbol; quote requests are batched by ten, with a one-second pause per live batch. Actual broker quotas must be verified. Missing opening ranges are skipped until restart.

## Strategy

Use the 09:15 IST 15-minute candle high/low. Strict breakout beyond a 0.10 INR buffer generates a signal at observed price, with stop at the opposite range boundary and target at twice the risk distance. These are theoretical levels, not fills or tick-rounded orders. Reentry clears active signal; opposite breakout while active emits reversal. Same-side repeats suppressed while active. Stop and target execution are not tracked. Terminal output is append-only, not an in-place dashboard. Cash equity prices are not option prices. No profitability claims.

Options: `--watchlist`, `--interval`, `--steps` (offline only), `--buffer`, `--reward`. See docs for architecture and validation.

Keep the local watchlist.xlsx private. To share an example, use a separately named workbook containing only sanitized data. The declared tzdata package supplies Asia/Kolkata on Windows.

Run without a private workbook using python -m scanner --watchlist data/watchlist.sample.xlsx --steps 8. The sample symbols are fictional and intended for simulation.

For the exact offline dependency versions validated on Windows, install requirements-windows.lock.txt into the project virtual environment.

## License

Project code uses MIT. Third-party packages retain their respective licenses.
