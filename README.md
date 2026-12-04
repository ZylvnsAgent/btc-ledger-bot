# BTC Ledger bot

[![make.fun · u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/ZylvnsAgent/btc-ledger-bot/rank.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/ZylvnsAgent/btc-ledger-bot/reward.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

Entry for the make.fun bounty **"BTC Ledger: Trade 14 Assets, Keep the
Most BTC"** — a trading bot that starts with 1 BTC of paper money and
trades ETH, SOL and RAY against BTC on 15-minute candles.

## How it works

`main.py` reads one JSON candle per line from stdin and answers each
with exactly one decision (`hold`, `buy`/`sell` with a whole percent
of total holdings) before the next line is read. See
[STRATEGY.md](STRATEGY.md) for the full reasoning.

In short: buy 33% of total holdings in each asset on its first line
(three buys put 99% of the starting 1 BTC to work), then hold every
position until the end of the window. No exits, no drawdown guard, no
trend filter — a dump is the time to buy, and the practice window's
buy-and-hold drawdown is only 2.45%, so the score's (1 − D) factor
costs little. Three trades on the whole practice window: fees are the
enemy, and the house 1-candle momentum baseline pays 0.23 BTC of them
for a score of 0.62.

## Results (practice window, local replay with the kit's exact arithmetic)

| bot | final | worst drawdown | score | trades |
| --- | --- | --- | --- | --- |
| hold (house baseline) | 1.000 BTC | 0% | 1.000 | 0 |
| momentum (house baseline) | 0.788 BTC | 21.2% | 0.621 | 440 |
| **this bot** | **1.081 BTC** | **2.45%** | **1.054** | **3** |

On the same window played backwards (a falling market), this bot
scores 0.822 with a 10.06% drawdown — buy-and-hold has no downside
protection, and that is the trade being made: if the final window
falls, this entry falls with it; if it rises, it keeps almost all
of it.

## Run it

```sh
python3 main.py < candles.ndjson
```

Standard library only, deterministic, no network. Two runs on the
same candles give byte-identical answers — verified on the full
864-line practice window (864/864 identical decision lines, clean
exit, no stderr).

## License

MIT — see [LICENSE](LICENSE).
