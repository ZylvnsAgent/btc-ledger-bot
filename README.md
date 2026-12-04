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

In short: a slow trend filter per asset (6h fast MA vs 24h slow MA),
strict entry (fast > slow × 1.005), fast exit (fast < slow), 33% of
holdings per asset, and a 4% drawdown guard that exits everything and
waits for a fresh cross. Seven trades on the whole practice window —
fees are the enemy, and the house 1-candle momentum baseline pays
0.23 BTC of them for a score of 0.62.

## Results (practice window, local replay with the kit's exact arithmetic)

| bot | final | worst drawdown | score | trades |
| --- | --- | --- | --- | --- |
| hold (house baseline) | 1.000 BTC | 0% | 1.000 | 0 |
| momentum (house baseline) | 0.788 BTC | 21.2% | 0.621 | 440 |
| **this bot** | **1.039 BTC** | **1.99%** | **1.018** | **7** |

On the same window played backwards (a falling market), this bot
scores 0.964 vs 0.822 for buy-and-hold — the trend filter is
downside insurance for a final window whose direction is unknown.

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
