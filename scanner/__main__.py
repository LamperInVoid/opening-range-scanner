import argparse
import os
import time
from datetime import datetime, time as clock
from pathlib import Path
from zipfile import BadZipFile
from openpyxl.utils.exceptions import InvalidFileException
from scanner.providers import Fyers, Simulation, IST, batches
from scanner.strategy import Strategy
from scanner.watchlist import load_symbols

def main():
    parser = argparse.ArgumentParser(description='Opening range scanner; no order placement')
    parser.add_argument('--live', action='store_true')
    parser.add_argument('--watchlist', default='watchlist.xlsx')
    parser.add_argument('--interval', type=float, default=10)
    parser.add_argument('--steps', type=int, default=8)
    parser.add_argument('--buffer', type=float, default=0.1)
    parser.add_argument('--reward', type=float, default=2)
    args = parser.parse_args()
    if not 1 <= args.interval <= 3600 or args.steps < 1:
        parser.error('Interval must be 1–3600 seconds; steps must be positive')
    try:
        symbols = load_symbols(Path(args.watchlist))
    except (OSError, KeyError, ValueError, BadZipFile, InvalidFileException):
        parser.error('Cannot read watchlist. Use an Excel workbook with a Watchlist sheet and Symbol header.')
    try:
        strategy = Strategy(args.buffer, args.reward)
    except ValueError as exc:
        parser.error(str(exc))
    now = datetime.now(IST)
    day = now.date()
    if args.live:
        if now.weekday() >= 5 or not clock(9,30) <= now.time() < clock(15,30):
            parser.error('Live mode requires weekday 09:30–15:30 IST (exchange holidays not checked)')
        if not os.getenv('FYERS_CLIENT_ID') or not os.getenv('FYERS_ACCESS_TOKEN'):
            parser.error('Set FYERS_CLIENT_ID and FYERS_ACCESS_TOKEN')
        provider = Fyers(os.environ['FYERS_CLIENT_ID'], os.environ['FYERS_ACCESS_TOKEN'])
    else:
        provider = Simulation()
    ranges = {}
    for symbol in symbols:
        try:
            ranges[symbol] = provider.opening(symbol, day)
        except Exception as exc:
            print(f'{symbol}: opening range unavailable ({type(exc).__name__})')
        if args.live:
            time.sleep(1)
    if not ranges:
        raise SystemExit('No valid opening ranges')
    step = 0
    while args.live or step < args.steps:
        if args.live and (datetime.now(IST).date() != day or datetime.now(IST).time() >= clock(15,30)):
            break
        for group in batches(list(ranges)):
            try:
                quotes = provider.quotes(group, step)
            except Exception as exc:
                print(f'Quotes unavailable ({type(exc).__name__}); retry next cycle')
                quotes = {}
            for symbol in group:
                r = ranges[symbol]
                if symbol not in quotes:
                    print(f'{symbol}: no quote')
                    continue
                price = quotes[symbol]
                try:
                    event, signal = strategy.update(symbol, r, price)
                except ValueError:
                    print(f'{symbol}: invalid quote')
                    continue
                active = strategy.active.get(symbol)
                detail = f' | {active.side} @ {active.entry:.2f} SL {active.stop:.2f} TGT {active.target:.2f}' if active else ''
                print(f'{symbol} H {r.high:.2f} L {r.low:.2f} LTP {price:.2f}{detail} {event or ""}')
            if args.live:
                time.sleep(1)
        step += 1
        if args.live or step < args.steps:
            time.sleep(args.interval if args.live else min(args.interval, 0.1))

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('\nStopped by user')
