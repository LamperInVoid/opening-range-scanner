from dataclasses import dataclass
from decimal import Decimal
from math import isfinite

@dataclass(frozen=True)
class Range:
    high: float
    low: float

    def __post_init__(self):
        if not all(isfinite(x) for x in (self.high, self.low)) or not self.high > self.low > 0:
            raise ValueError('Invalid opening range')

@dataclass(frozen=True)
class Signal:
    side: str
    entry: float
    stop: float
    target: float

class Strategy:
    def __init__(self, buffer=0.1, reward=2.0):
        if not isfinite(buffer) or not isfinite(reward) or buffer < 0 or reward <= 0:
            raise ValueError('Invalid strategy settings')
        self.buffer, self.reward = Decimal(str(buffer)), Decimal(str(reward))
        self.active = {}

    def update(self, symbol, opening, price):
        if not isfinite(price) or price <= 0:
            raise ValueError('Invalid price')
        p, h, l = map(lambda x: Decimal(str(x)), (price, opening.high, opening.low))
        old = self.active.get(symbol)
        side = 'LONG' if p > h + self.buffer else 'SHORT' if p < l - self.buffer else None
        if old and side != old.side:
            self.active.pop(symbol)
            if side is None:
                return 'RANGE REENTRY', None
        if side is None or (old and old.side == side):
            return None, None
        stop = l if side == 'LONG' else h
        target = p + self.reward * (p - stop)
        signal = Signal(side, float(p), float(stop), float(target))
        self.active[symbol] = signal
        return ('REVERSAL' if old else 'BREAKOUT'), signal
