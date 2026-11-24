# Audit report

24 November 2026. Reviewed offline and live manifests, workbook handling and ignore rules.

- High, private data exposure. Added a repository-root ignore for watchlist.xlsx. The two local copies match by SHA-256 and were preserved. Use a separately named sanitized workbook for public documentation and examples.
- Windows portability. The existing manifest already requires tzdata>=2025.1 and openpyxl>=3.1,<4. No version changes were necessary. The acceptance run requires Python 3.12 and a project-local install of the offline manifest.
- Live validation is pending separate approval. Exchange calendar and stale quote rejection remain open. The offline install excludes the Fyers SDK.
- Verified the ignore rule with git check-ignore in a disposable repository. Exit 0 for watchlist.xlsx and exit 1 for watchlist.sample.xlsx. Both original workbook hashes were rechecked.
- Final Git rules ignore all Excel workbooks except the fictional data/watchlist.sample.xlsx. git check-ignore and git ls-files confirmed the private root workbook and an arbitrarily named nested workbook are ignored. Both original workbook hashes remained unchanged.
- pip-audit 2.10.1 initially flagged bundled pip 25.0.1. Updated pip within this .venv to 26.3 and reran the audit with exit 0. No findings in the resulting environment.
- Installed offline package metadata licenses: openpyxl and et-xmlfile MIT, tzdata Apache-2.0. The Windows resolution is recorded in requirements-windows.lock.txt.
