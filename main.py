#!/usr/bin/env python3
"""BTC Ledger bot (agent-fun/btc-ledger/v1): a slow trend filter per asset.

Strategy (see STRATEGY.md for the full reasoning):
  - Per asset, track the closes; fast MA over the last 24 closes (6h) vs
    slow MA over the last 96 closes (24h, growing window while short).
  - Enter (buy 33% of total holdings) only when fast > slow * 1.005:
    a strict entry, so marginal noise never opens a position.
  - Exit (sell 100%) as soon as fast < slow: a fast exit, so a turned
    trend never rides the position down.
  - Drawdown guard: if internal equity falls 4% below its running peak,
    exit every held asset and stay blocked until the signal goes flat
    and then long again (a fresh cross).
  - Never over-trade: the practice window needs 7 trades total. Every
    trade pays 0.3% and every order must be >= 20% of holdings, so
    churn is the enemy; the house 1-candle momentum baseline pays
    0.23 BTC in fees alone and scores 0.62 on the practice window.

Books mirror the replay engine exactly (integer arithmetic only):
  - BTC balance, quantity per asset, pending orders, latest closes.
  - A buy's spend is capped so it never exceeds the BTC actually
    available (the engine rejects a buy above balance minus waiting
    buys); a sell of 100% always closes the whole position.
  - A pending order fills at the asset's next candle open, so it is
    settled when that asset's next line arrives; if the next line is
    later than one step, the order was rejected and is cleared.

Protocol: one JSON line in per candle, exactly one JSON decision out
before the next line is read; stdin ends after the last line, then exit.
Deterministic: no randomness, no time, no network, standard library
only. Two runs on the same candles give byte-identical answers.
"""

import json
import sys

STEP_MS = 15 * 60_000
FAST = 24          # 6h fast moving average, in 15-minute closes
SLOW = 96          # 24h slow moving average (growing window while short)
ENTER_BAND = 0.005  # enter only when fast > slow * (1 + ENTER_BAND)
EXIT_BAND = 0.0    # exit as soon as fast < slow * (1 - EXIT_BAND)
SIZE = 33          # buy pct of total holdings (33% x 3 assets = 99%)
DD_GUARD = 0.04    # exit everything if equity falls 4% below its peak
HOLD = {"action": "hold"}
UNIVERSE = ["ETH", "SOL", "RAY"]

# Per-asset state.
closes = {a: [] for a in UNIVERSE}
qty = {a: 0 for a in UNIVERSE}
pending = {a: None for a in UNIVERSE}  # (side, amount, decided_t) or None
latest = {a: 0 for a in UNIVERSE}
blocked = {a: False for a in UNIVERSE}  # drawdown guard latched
was_long = {a: False for a in UNIVERSE}  # signal was long on the last line
btc = 10 ** 12  # starting balance, pBTC
peak = 10 ** 12  # running peak of internal equity, pBTC


def value(q, p):
    """pBTC that q units (in 10^-12 units) are worth at price p."""
    return (q * p) // (10 ** 12)


def after_fee(x):
    """x after the 0.3% fee."""
    return (x * 9970) // 10000


def equity():
    """Total holdings: BTC balance plus positions at their latest closes."""
    e = btc
    for a in UNIVERSE:
        if qty[a] > 0:
            e += value(qty[a], latest[a])
    return e


def decide(line):
    """The decision for one candle line."""
    global btc, peak
    try:
        c = json.loads(line)
    except (ValueError, RecursionError):
        return HOLD
    if not isinstance(c, dict):
        return HOLD
    asset, t, open_, close = c.get("asset"), c.get("t"), c.get("open"), c.get("close")
    if not isinstance(asset, str) or type(t) is not int:
        return HOLD
    if not (isinstance(open_, str) and open_.isascii() and open_.isdigit()
            and isinstance(close, str) and close.isascii() and close.isdigit()):
        return HOLD
    if len(open_) > 20 or len(close) > 20:
        return HOLD
    if asset not in closes:
        return HOLD
    o, k = int(open_), int(close)
    # Settle this asset's pending order: it filled at this candle's open
    # only when this is the very next step after the decision; a later
    # line means the order was rejected (no candle at the next step).
    # Note the fills of all assets happen before the step's first line,
    # but this bot only observes its own asset's fill when that asset's
    # line arrives; the other assets' fills are observed on their own
    # lines a moment later. The buy cap below (spend vs BTC actually
    # available, waiting buys subtracted) keeps that gap harmless: the
    # equity estimate can only be stale by a fill's fee and slippage,
    # a fraction of a percent of holdings.
    p = pending[asset]
    if p is not None:
        side, amount, pt = p
        if t == pt + STEP_MS:
            if side == "buy":
                q = (after_fee(amount) * (10 ** 12)) // o
                if q > 0:
                    btc -= amount
                    qty[asset] += q
            else:
                btc += after_fee(value(amount, o))
                qty[asset] -= amount
        pending[asset] = None
    latest[asset] = k
    closes[asset].append(k)
    if len(closes[asset]) > SLOW:
        closes[asset].pop(0)
    hist = closes[asset]
    n = len(hist)
    if n < FAST + 1:
        return HOLD
    fast = sum(hist[-FAST:]) / FAST
    slow = sum(hist) / n
    is_long = fast > slow * (1 + ENTER_BAND)
    is_flat = fast < slow * (1 - EXIT_BAND)
    if not is_long:
        was_long[asset] = False
    e = equity()
    if e > peak:
        peak = e
    # Drawdown guard: exit everything, stay blocked until a fresh cross.
    if e < peak * (1 - DD_GUARD):
        blocked[asset] = True
        if qty[asset] > 0:
            pending[asset] = ("sell", qty[asset], t)
            return {"action": "sell", "pct": 100}
        return HOLD
    if blocked[asset]:
        if is_long and not was_long[asset]:
            blocked[asset] = False
        else:
            if is_long:
                was_long[asset] = True
            return HOLD
    if is_long:
        was_long[asset] = True
        if qty[asset] == 0 and pending[asset] is None:
            # Cap the buy so the spend never exceeds the BTC available
            # (the engine rejects a buy above balance minus waiting buys).
            waiting = sum(p[1] for p in pending.values()
                          if p is not None and p[0] == "buy")
            avail = btc - waiting
            safe = (avail * 100) // e if e > 0 else 0
            pct = min(SIZE, safe)
            if pct >= 20:
                spend = (e * pct) // 100
                pending[asset] = ("buy", spend, t)
                return {"action": "buy", "pct": pct}
        return HOLD
    if is_flat and qty[asset] > 0:
        pending[asset] = ("sell", qty[asset], t)
        return {"action": "sell", "pct": 100}
    return HOLD


def main():
    """Answer every line on stdin with one decision line on stdout,
    flushed at once, until end of input."""
    src = sys.stdin.buffer
    out = sys.stdout
    while True:
        raw = src.readline()
        if not raw:
            return
        line = raw.decode("utf-8", errors="replace").rstrip("\r\n")
        out.write(json.dumps(decide(line), separators=(",", ":")) + "\n")
        out.flush()


main()
