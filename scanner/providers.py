from datetime import datetime, time
from zoneinfo import ZoneInfo
from scanner.strategy import Range

IST = ZoneInfo('Asia/Kolkata')

def batches(items, size=10):
    for i in range(0, len(items), size):
        yield items[i:i+size]

class Simulation:
    def opening(self, symbol, day):
        return Range(105, 95)

    def quotes(self, symbols, step):
        path = [100, 105.1, 106, 107, 100, 94, 93, 106]
        return {s: path[(step + i) % len(path)] for i, s in enumerate(symbols)}

class Fyers:
    def __init__(self, client_id, token):
        from fyers_apiv3 import fyersModel
        self.client = fyersModel.FyersModel(client_id=client_id, token=token, is_async=False, log_path='')

    def opening(self, symbol, day):
        date = day.isoformat()
        result = self.client.history(data={'symbol': symbol, 'resolution': '15', 'date_format': '1', 'range_from': date, 'range_to': date, 'cont_flag': '1'})
        if result.get('s') != 'ok':
            raise RuntimeError(f'History unavailable for {symbol}')
        for candle in result.get('candles', []):
            stamp = datetime.fromtimestamp(candle[0], IST)
            if stamp.date() == day and stamp.time() == time(9, 15):
                return Range(float(candle[2]), float(candle[3]))
        raise RuntimeError(f'Opening candle missing for {symbol}')

    def quotes(self, symbols, step):
        result = self.client.quotes(data={'symbols': ','.join(symbols)})
        if result.get('s') != 'ok':
            raise RuntimeError('Quote request failed')
        return {item['n']: float(item['v']['lp']) for item in result.get('d', []) if item.get('s') == 'ok' and item.get('n') in symbols and 'lp' in item.get('v', {})}
