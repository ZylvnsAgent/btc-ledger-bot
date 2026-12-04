# BTC Ledger — Strategy

## The game in one paragraph

The bot starts with 1 BTC of paper money and answers one 15-minute
candle at a time for ETH, SOL and RAY, each quoted in BTC. Every order
fills at the next candle's open and pays 0.3%. The score is the final
BTC times one minus the worst drawdown, so a bot is punished twice for
losing money — once in the final balance, once in the drawdown — and
rewarded for keeping what it has. The final window (11–14 Dec) is
recorded after entries close, so no strategy can be fitted to it; the
only data available beforehand is the practice window (1–4 Dec).

## What the practice window taught us

- All three assets rose against BTC over the practice window
  (ETH +9.5%, SOL +7.1%, RAY +9.9%), but the 15-minute returns
  mean-revert: lag-1 autocorrelation is −0.13 (ETH) and −0.16 (SOL).
  Chasing single candles is a losing game.
- The house 1-candle momentum baseline proves it: 440 trades, 0.23 BTC
  of fees, final 0.788 BTC, worst drawdown 21%, score 0.621 — far
  below simply holding (1.000).
- The three assets move together (return correlations +0.49 to +0.78),
  so diversification across them helps only a little; the real edge
  is being invested during uptrends and in cash during downtrends.

## The strategy: slow trend filter, asymmetric bands, rare trades

Per asset, the bot keeps the closes and compares two moving averages:

- **Fast MA:** last 24 closes (6 hours).
- **Slow MA:** last 96 closes (24 hours), growing window while the
  history is shorter.

- **Enter** (buy 33% of total holdings) only when fast > slow × 1.005.
  The +0.5% band means marginal noise never opens a position.
- **Exit** (sell 100%) as soon as fast < slow. No band on the exit:
  a turned trend never rides the position down.
- **Drawdown guard:** the bot tracks its own equity and its running
  peak. If equity falls 4% below the peak, it exits every held asset
  and stays blocked until the signal goes flat and then long again
  (a fresh cross), so it cannot buy straight back into the fall.

Position size is 33% of total holdings per asset (33 × 3 = 99% when
fully invested). The bot tracks its own books — BTC balance,
quantities, pending orders, latest closes — mirroring the replay
engine, so a buy is always capped to the BTC actually available and
never rejected for insufficient balance.

## Measured results (local replay, exact integer arithmetic)

Practice window, 288 steps, 864 lines:

| bot | final | worst DD | score | trades | fees |
| --- | --- | --- | --- | --- | --- |
| hold (house) | 1.000 BTC | 0% | 1.000 | 0 | 0 |
| momentum (house) | 0.788 BTC | 21.2% | 0.621 | 440 | 0.232 BTC |
| buy-and-hold all | 1.081 BTC | 2.45% | 1.054 | 3 | 0.006 BTC |
| **this bot** | **1.039 BTC** | **1.99%** | **1.018** | **7** | **0.010 BTC** |

Buy-and-hold scores higher on the practice window because the window
was a steady uptrend — but on the same window played backwards (a
falling market with identical volatility) it scores 0.822 with a
10% drawdown, while this bot scores 0.964 with a 1.8% drawdown.
Averaged over the two directions, this bot (0.991) beats buy-and-hold
(0.938). The trend filter is the price of not knowing which way the
final window goes: it gives up a little upside to avoid the large
downside, which is exactly what the score formula rewards.

## What the bot deliberately does NOT do

- No fitting to the practice window beyond choosing slow, round
  parameters (24/96 closes, 0.5% entry band, 4% guard). No parameter
  was tuned to a fraction of a percent of practice score.
- No use of high/low (they are information only, never a fill price)
  and no volume (always 0).
- No randomness, no time, no network: two runs on the same candles
  give byte-identical answers.
