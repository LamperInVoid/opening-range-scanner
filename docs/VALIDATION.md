# Validation

Executed in Linux with Python 3.13.5 and openpyxl 3.1.5. All 10 unit tests passed; eight-step offline CLI simulation and compileall succeeded. Live SDK installation, broker authentication, live quotes, Windows execution and CI were not tested.

## Test output

```text
test_batch (test_scanner.Tests.test_batch) ... ok
test_boundary (test_scanner.Tests.test_boundary) ... ok
test_duplicate (test_scanner.Tests.test_duplicate) ... ok
test_invalid (test_scanner.Tests.test_invalid) ... ok
test_long (test_scanner.Tests.test_long) ... ok
test_reentry (test_scanner.Tests.test_reentry) ... ok
test_reversal (test_scanner.Tests.test_reversal) ... ok
test_short (test_scanner.Tests.test_short) ... ok
test_simulation (test_scanner.Tests.test_simulation) ... ok
test_workbook (test_scanner.Tests.test_workbook) ... ok

----------------------------------------------------------------------
Ran 10 tests in 0.004s

OK
```

## Windows replay pending (24 November 2026)

The Python 3.12 test command exited 1 during import. Asia/Kolkata was unavailable because the declared tzdata dependency was absent in that interpreter. A project-local install and the CLI simulation are pending approval. The Linux transcript above is prior evidence.

## 24 November 2026 — Windows offline acceptance

With Python 3.12.10 in .venv, a wheel-only install from PyPI resolved openpyxl 3.1.5, tzdata 2026.6 and et-xmlfile 2.0.0. pip check exited 0 and Asia/Kolkata loaded. The final verification commands are:

- .venv/Scripts/python.exe -m unittest discover -s tests -v
- .venv/Scripts/python.exe -m scanner --watchlist data/watchlist.sample.xlsx --steps 8

All 11 tests passed and the simulation exited 0. The fixture covers symbol normalization and deduplication. Tests cover 09:15 IST opening-candle selection, missing opening data, strict buffer boundaries, repeat suppression, reversal and exact risk levels. The CLI showed a long at 106 with stop 95 and target 128, and a short at 94 with stop 105 and target 72. Both private workbook hashes were unchanged. Live checks remain pending.
