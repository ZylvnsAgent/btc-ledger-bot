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
  is being invested while they rise, and not paying fees to churn.

## The strategy: buy and hold

- **Buy** 33% of total holdings in each asset on the first line seen
  for that asset. Three buys of 33% put 99% of the starting 1 BTC to
  work and leave 1% cash. The three first lines arrive in the same
  step (ETH, SOL, RAY in order), before any buy has filled, so each
  buy is sized off the same ~1 BTC.
- **Hold** every position until the end of the window. No exits, no
  drawdown guard, no trend filter. The bet is that the assets rise
  against BTC — and a dump is the time to buy, not the time to wait
  for a trend filter to confirm what the price already said.
- The score's drawdown factor is cheap here: buy-and-hold's worst
  drawdown on the practice window is only 2.45%, so the (1 − D)
  factor costs ~2.5% while the rise pays ~8%. Every extra trade
  would pay 0.3% and risk whipsaw for no clear gain.

Position size is 33% of total holdings per asset. The bot tracks its
own books — BTC balance, quantities, pending orders, latest closes —
mirroring the replay engine, so a buy is always capped to the BTC
actually available and never rejected for insufficient balance.

## Measured results (local replay, exact integer arithmetic)

Practice window, 288 steps, 864 lines:

| bot | final | worst DD | score | trades | fees |
| --- | --- | --- | --- | --- | --- |
| hold (house) | 1.000 BTC | 0% | 1.000 | 0 | 0 |
| momentum (house) | 0.788 BTC | 21.2% | 0.621 | 440 | 0.232 BTC |
| **this bot (buy-and-hold)** | **1.081 BTC** | **2.45%** | **1.054** | **3** | **0.006 BTC** |

This is the highest practice score of anything tested: the trend-filter
bot (V6) scored 1.018 with a 1.99% drawdown and 7 trades, giving up
upside to insure a falling market. Buy-and-hold gives that insurance
up: on the same window played backwards (a falling market with
identical volatility) it scores 0.822 with a 10% drawdown, while the
trend filter scored 0.964. That is the trade being made, openly:
if the final window falls, this entry falls with it; if it rises,
this entry keeps almost all of it.

## What the bot deliberately does NOT do

- No moving averages, no entry bands, no exits, no drawdown guard.
  The decision is made once per asset, on its first line.
- No fitting to the practice window: the only parameters are the
  round 33% size and the 20% minimum the rules impose.
- No use of high/low (they are information only, never a fill price)
  and no volume (always 0).
- No randomness, no time, no network: two runs on the same candles
  give byte-identical answers.
