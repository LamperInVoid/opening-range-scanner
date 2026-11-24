import re
from openpyxl import load_workbook

def load_symbols(path):
    book = load_workbook(path, read_only=True, data_only=True)
    try:
        rows = iter(book['Watchlist'].values)
        if next(rows, (None,))[0] != 'Symbol':
            raise ValueError('Expected Symbol header')
        symbols = []
        for row in rows:
            if not row or row[0] is None:
                continue
            symbol = str(row[0]).strip().upper()
            if not symbol:
                continue
            if re.fullmatch(r'[A-Z0-9&_-]+', symbol):
                symbol = f'NSE:{symbol}-EQ'
            if not re.fullmatch(r'NSE:[A-Z0-9&_.-]+', symbol):
                raise ValueError(f'Invalid NSE symbol: {symbol}')
            if symbol not in symbols:
                symbols.append(symbol)
        if not symbols:
            raise ValueError('Empty watchlist')
        return symbols
    finally:
        book.close()
