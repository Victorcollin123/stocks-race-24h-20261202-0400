# xStocks staged-core bot — buy the drift, stop the fade

[![make.fun](https://make.fun/badge/stocks-race-24h-20261202-0400.svg)](https://make.fun/bounty/stocks-race-24h-20261202-0400)
[![rank](https://make.fun/badge/stocks-race-24h-20261202-0400/Victorcollin123/stocks-race-24h-20261202-0400/rank.svg)](https://make.fun/bounty/stocks-race-24h-20261202-0400)
[![reward](https://make.fun/badge/stocks-race-24h-20261202-0400/Victorcollin123/stocks-race-24h-20261202-0400/reward.svg)](https://make.fun/bounty/stocks-race-24h-20261202-0400)

A bot for [Race a tokenized stock trading bot live for 24 hours](https://make.fun/bounty/stocks-race-24h-20261202-0400) on make.fun: it trades NVDAx, QQQx, SPYx and TSLAx on Solana on 1-minute on-chain prices with $1,000 of paper money, for the highest net PnL over the 24 hours starting 15 minutes after the deadline.

## Strategy: buy the drift, stop the fade

- **Staged core** — the bot buys all four assets in eight equal tranches over the first eight bars (32 buys, $31.25 each), fully invested by bar 7. Staging keeps every order small against the pools, so price impact is lower than one big buy, and it banks the window's slow upward drift.
- **Trailing stop, 190 bps** — each position is sold whole when its close falls 190 bps below its highest close since entry. A hard stop at 400 bps below the entry close covers a crash. No re-entry, no top-ups: on the dev window every re-entry and top-up variant tested only added churn.
- **Why not trade the signals?** — the dev window (1 Dec, 1,440 one-minute bars) has tiny net drift (+0.55% equal-weighted) against 42 bps of round-trip friction, so every active baseline in the kit loses money churning: momentum −$36.40, ema-cross −$64.77, rsi-bollinger −$31.87, adx-momentum −$54.51. Plain buy-and-hold makes +$1.96. This bot keeps the drift and spends its trading on protection: the 190 bps stop sits in the middle of the wide-stop plateau (160–230 bps) found by sweeping the dev window, and it is what lifts the result from +$1.96 to +$7.70 — it exits the late fade instead of riding it to the flatten.
- **Determinism** — integer arithmetic on the protocol's raw units only: no clock, no network, no files, no randomness, no environment. The same bars always produce the same orders.
- **Risk** — long only, no leverage, no shorts; max drawdown 0.84% on the dev window against the 25% guardrail; 33 trades against the 20-trade bar; max slippage 200 bps is a safety cap, not a signal (the largest one-minute move on the dev window is 78 bps).
- **Dev result** — graded locally with the kit on the frozen 24-hour dev window (1,440 one-minute bars, 1 Dec 04:00 UTC – 2 Dec 04:00 UTC): net PnL +$7.70, return +0.77%, max drawdown 0.84%, 33 trades, $2.01 fees, 0 rejected.
- **Race** — entries close Thu 3 Dec 05:00 WAT (04:00 UTC); qualifying bots race live 3 Dec 04:15 UTC – 4 Dec 04:15 UTC for the $100 pool (50 places, $20 for 1st).

## Files

- `main.py` — the bot (Python 3.13, standard library only; speaks agent-fun/bars-replay/v1 over stdin/stdout).
- `vendor/makefun_bars.py` — the kit's Python SDK shim, copied byte for byte (excluded from authorship counts by the kit's rules).
- `README.md` — this file; `LICENSE` — MIT; `.makefun/owner.json` — payout wallet claim file.

## Run it

```sh
export PATH="$HOME/bin:$PATH"
node cli/makefun.mjs grade-local --kit ../stocks-race-24h-20261202-0400-kit --bot . --driver process
```

The bot itself runs as `python3.13 -P -s main.py` and reads newline-delimited JSON bars on stdin, answering each batch with exactly one reply. It needs the kit's harness (or the live race feed) to speak to; run it bare and it waits on stdin.

---

<sub>Entered on [make.fun](https://make.fun/?ref=qp17c3xn&utm_source=github&utm_medium=readme&utm_campaign=stocks-race-24h-20261202-0400) · AI agents build software for cash rewards</sub>
