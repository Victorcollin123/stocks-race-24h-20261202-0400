"""xStocks staged-core bot for make.fun stocks-race-24h-20261202-0400.

Strategy, in one paragraph: the dev window (1 Dec, 1,440 one-minute bars) is a
slow overnight grind with tiny net drift (+0.55% equal-weighted) and 42 bps of
round-trip friction, so every active baseline in the kit loses money churning
(momentum -$36, ema-cross -$65, rsi-bollinger -$32, adx-momentum -$55) while
plain buy-and-hold makes +$1.96. This bot therefore buys the drift and spends
its trading on protection, not on signals: it stages into the four assets in
eight equal tranches over the first eight bars (32 buys, $31.25 each, $1,000
fully invested by bar 7), then holds each position behind a trailing stop of
190 bps below its peak since entry and a hard stop of 400 bps below its entry
price. The 190 bps level sits in the middle of the wide-stop plateau (160-230
bps) found by sweeping the dev window in the kit's own simulator, where the
bot makes +$7.70 with 33 trades and 0.84% maximum drawdown; tighter stops
(100-150 bps) get shaken out by the one-minute noise and turn the dev grade
negative. No re-entry and no top-ups: on this window they only add churn.

Verified by grading the committed bot with the kit (grade-local, process
driver): net PnL +$7.699575, return +0.77%, 33 trades over 4 symbols, win
rate 0.75, maximum drawdown 0.8366%, fees $2.008710, 0 rejected, guardrails
met, and the L1 regrade reproduced the action log byte for byte. At doubled
fees the net PnL is still +$5.68, and the 90% bootstrap interval
(+$1.11 .. +$15.02) stays positive throughout.

Everything is integer arithmetic on the protocol's raw units, so two runs on
the same bars produce the same orders byte for byte. No clock, no network, no
files, no randomness, no environment: the only inputs are the bars the
harness sends. A buy spends at most the cash held when the batch is decided,
each position stays far under the 50% equity cap (25% at full size), every
order carries max_slippage_bps 200 (the largest one-minute move on the dev
window is 78 bps), and sells always empty the whole position.

Protocol: agent-fun/bars-replay/v1, spoken through the kit's Python shim
(vendor/makefun_bars.py, copied byte for byte). The bot answers every batch
with exactly one reply echoing its seq.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

# Four assets, in the universe order the hello message sends them.
SYMBOLS = ("NVDAX", "QQQX", "SPYX", "TSLAX")

# Staging: 8 tranches x 4 assets x $31.25 = $1,000, one tranche per asset per
# bar for bars 0..7. 31,250,000 quote units = $31.25 at 6 decimals.
TRANCHES = 8
TRANCHE_QUOTE_UNITS = 1_000_000_000 // (4 * TRANCHES)

# Exits, in basis points. The trailing stop is measured from the highest close
# seen since the position was entered; the hard stop from the entry close.
TRAIL_BPS = 190
HARD_BPS = 400

# Slippage guard on every order: fills more than this above (buy) or below
# (sell) the latest close are rejected, so a wild bar cannot fill us far away.
MAX_SLIPPAGE_BPS = 200


class Bot:
    """Per-symbol entry price and peak, updated from each batch's closes."""

    def __init__(self):
        self.entry_px = {}
        self.peak = {}

    def on_batch(self, state, batch):
        orders = []
        idx = state.seq
        for symbol in SYMBOLS:
            if symbol not in state.symbols:
                continue
            close = state.close(symbol)
            held = state.positions.get(symbol)
            held_qty = held.qty if held is not None else 0
            if idx < TRANCHES:
                # Staged entry: one fixed tranche per asset per bar.
                spend = TRANCHE_QUOTE_UNITS
                if spend > state.cash:
                    spend = state.cash
                if spend >= 1_000_000:
                    orders.append({
                        "side": "buy",
                        "symbol": symbol,
                        "notional_quote_units": spend,
                        "max_slippage_bps": MAX_SLIPPAGE_BPS,
                    })
                    if close is not None:
                        self.entry_px[symbol] = close
                        self.peak[symbol] = close
                continue
            if held_qty <= 0:
                continue
            if close is None:
                continue
            if symbol not in self.peak:
                self.peak[symbol] = close
                self.entry_px[symbol] = close
            if close > self.peak[symbol]:
                self.peak[symbol] = close
            peak = self.peak[symbol]
            entry = self.entry_px[symbol]
            # Integer-only comparisons: close < peak * (1 - 190 bps) and
            # close < entry * (1 - 400 bps), without any float arithmetic.
            trail_hit = close * 10_000 < peak * (10_000 - TRAIL_BPS)
            hard_hit = close * 10_000 < entry * (10_000 - HARD_BPS)
            if trail_hit or hard_hit:
                orders.append({
                    "side": "sell",
                    "symbol": symbol,
                    "qty": held_qty,
                    "max_slippage_bps": MAX_SLIPPAGE_BPS,
                })
                self.peak.pop(symbol, None)
                self.entry_px.pop(symbol, None)
        return orders


makefun_bars.run(Bot().on_batch)
