#!/usr/bin/env python3
"""BTC Ledger bot (agent-fun/btc-ledger/v1): buy and hold.

Strategy (see STRATEGY.md for the full reasoning):
  - On the first line seen for each asset (ETH, SOL, RAY), buy 33% of
    total holdings. Three buys of 33% put 99% of the starting 1 BTC
    to work and leave 1% cash.
  - After that, hold every position until the end of the window. No
    exits, no drawdown guard, no trend filter: the bet is that the
    assets rise against BTC, and the practice window's buy-and-hold
    drawdown is only 2.45%, so the score's (1 - D) factor costs
    little. Every extra trade would pay 0.3% and risk whipsaw; the
    house 1-candle momentum baseline pays 0.23 BTC in fees alone
    and scores 0.62 on the practice window.
  - The three first lines arrive in the same step (ETH, SOL, RAY in
    order), before any buy has filled, so each buy is sized off the
    same ~1 BTC of total holdings; the buys are capped to the BTC
    actually available (the engine rejects a buy above balance minus
    waiting buys), which 33% + 33% + 33% respects. Verified on the
    practice window: all three buys fill (3 trades, 0 rejected),
    final 1.080864 BTC, worst drawdown 2.45%, score 1.054376 BTC.

Books mirror the replay engine exactly (integer arithmetic only):
  - BTC balance, quantity per asset, pending orders, latest closes.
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
SIZE = 33          # buy pct of total holdings (33% x 3 assets = 99%)
HOLD = {"action": "hold"}
UNIVERSE = ["ETH", "SOL", "RAY"]

# Per-asset state.
qty = {a: 0 for a in UNIVERSE}
pending = {a: None for a in UNIVERSE}  # (amount, decided_t) or None
latest = {a: 0 for a in UNIVERSE}
bought = {a: False for a in UNIVERSE}  # a buy was already decided
btc = 10 ** 12  # starting balance, pBTC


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
    global btc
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
    if asset not in qty:
        return HOLD
    o, k = int(open_), int(close)
    # Settle this asset's pending buy: it filled at this candle's open
    # only when this is the very next step after the decision; a later
    # line means the order was rejected (no candle at the next step).
    p = pending[asset]
    if p is not None:
        amount, pt = p
        if t == pt + STEP_MS:
            q = (after_fee(amount) * (10 ** 12)) // o
            if q > 0:
                btc -= amount
                qty[asset] += q
        pending[asset] = None
    latest[asset] = k
    if bought[asset]:
        return HOLD
    # First line for this asset: buy SIZE% of total holdings, capped to
    # the BTC actually available (the engine rejects a buy above balance
    # minus waiting buys). The three first lines arrive in one step,
    # before any buy fills, so each is sized off the same ~1 BTC.
    e = equity()
    waiting = sum(p[0] for p in pending.values() if p is not None)
    avail = btc - waiting
    safe = (avail * 100) // e if e > 0 else 0
    pct = min(SIZE, safe)
    if pct >= 20:
        spend = (e * pct) // 100
        pending[asset] = (spend, t)
        bought[asset] = True
        return {"action": "buy", "pct": pct}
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
