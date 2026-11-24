import unittest
from datetime import date, datetime
from pathlib import Path
from unittest.mock import Mock
from scanner.strategy import Range, Strategy
from scanner.providers import batches, Fyers, IST, Simulation
from scanner.watchlist import load_symbols

class Tests(unittest.TestCase):
    def setUp(self):
        self.s = Strategy()
        self.r = Range(105,95)
    def test_boundary(self):
        self.assertEqual(self.s.update('A',self.r,105.1),(None,None))
        self.assertEqual(self.s.update('A',self.r,94.9),(None,None))
    def test_long(self):
        event, signal = self.s.update('A',self.r,106)
        self.assertEqual((event,signal.side,signal.stop,signal.target),('BREAKOUT','LONG',95,128))
    def test_short(self):
        _, signal = self.s.update('A',self.r,94)
        self.assertEqual((signal.side,signal.stop,signal.target),('SHORT',105,72))
    def test_duplicate(self):
        self.s.update('A',self.r,106)
        self.assertEqual(self.s.update('A',self.r,107),(None,None))
    def test_reversal(self):
        self.s.update('A',self.r,106)
        event, signal = self.s.update('A', self.r, 94)
        self.assertEqual((event, signal.side, signal.stop, signal.target),
                         ('REVERSAL', 'SHORT', 105, 72))
    def test_reentry(self):
        self.s.update('A',self.r,106)
        self.assertEqual(self.s.update('A',self.r,100)[0],'RANGE REENTRY')
        self.assertNotIn('A',self.s.active)
    def test_invalid(self):
        with self.assertRaises(ValueError): Range(95,105)
        with self.assertRaises(ValueError): self.s.update('A',self.r,float('nan'))
    def test_batch(self):
        self.assertEqual([len(x) for x in batches(list(range(21)))],[10,10,1])
    def test_simulation(self):
        self.assertEqual(Simulation().quotes(['A'],2),{'A':106})
    def test_workbook(self):
        path = Path(__file__).resolve().parents[1] / 'data' / 'watchlist.sample.xlsx'
        self.assertEqual(load_symbols(path), ['NSE:DEMO-EQ', 'NSE:EXAMPLE-EQ'])

    def test_opening_candle_selection(self):
        day = date(2026, 11, 24)
        opening = datetime(2026, 11, 24, 9, 15, tzinfo=IST).timestamp()
        following = opening + 15 * 60
        client = Mock()
        client.history.return_value = {
            's': 'ok',
            'candles': [[following, 100, 110, 90, 100], [opening, 100, 105, 95, 100]],
        }
        provider = Fyers.__new__(Fyers)
        provider.client = client
        self.assertEqual(provider.opening('NSE:DEMO-EQ', day), self.r)
        self.assertEqual(client.history.call_args.kwargs['data']['resolution'], '15')
        with self.assertRaisesRegex(RuntimeError, 'Opening candle missing'):
            provider.opening('NSE:DEMO-EQ', date(2026, 11, 25))
