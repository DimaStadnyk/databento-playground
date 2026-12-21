# databento-playground

Trying out the [Databento](https://databento.com/docs) API on a few CME bitcoin questions.

## Setup

Needs Python 3.11+.

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then put your API key in it
```

## 1. When does CME bitcoin wake up?

`python volume_heatmap.py`

"I trade from London, is there liquidity in the morning or should I wait for New York?"

![volume heatmap](charts/volume_heatmap.png)

There is some volume in the morning, about 200 contracts (1,000 BTC) an hour.
From 14:00 London time it is about 4x more. Small orders are fine in the morning,
for big ones it is better to wait.

Data: `ohlcv-1m`, 2-29 November 2026, about $0.08. This is volume, not order book depth.
It only counts the most traded contract (`BTC.v.0`), not micro futures (MBT).

## 2. The minute the Fed announces the rate

`python fed_minute.py`

Best bid and ask for 5 minutes before and after the decision of 9 December 2026 (+0.25%).

![fed minute](charts/fed_minute.png)

- The spread starts to widen about 2 minutes **before** the news: $55 in the last minute, usually $30.
- In the last 10 seconds the quotes almost stop.
- 1.5 seconds after 14:00 the spread is $540. One contract is 5 BTC, so buying and
  selling right back would cost $2,700 instead of $150.
- The spread is back to normal after about 3 minutes, but the price keeps falling: -1.3% in 5 minutes.

Data: `mbp-1`, about $0.01. It is only one event, so not a rule for every Fed meeting.
It also shows only the best price, not how much is waiting behind it (that would be `mbp-10`).

## 3. How much will it cost me?

`python cost.py BTC.v.0 2026-11-01 2026-12-01 --task spread`

Shows the price of every data type for a contract and a period, and which one is enough
for the task. It only asks for prices, which is
[free](https://databento.com/docs/api-historical/basics/metered-pricing), nothing is downloaded.

```
BTC.v.0, 2026-11-01 to 2026-12-01

ohlcv-1d  $     0.00   daily candles
ohlcv-1h  $     0.01   hourly candles
ohlcv-1m  $     0.09   minute candles
ohlcv-1s  $     0.36   second candles
bbo-1m    $     0.06   best bid/ask every minute  <--
bbo-1s    $     2.30   best bid/ask every second
trades    $     0.21   every trade
tbbo      $     0.34   every trade + bid/ask just before it
mbp-1     $     2.81   every change of the best bid/ask
mbp-10    $    19.20   every change of the top 10 price levels
mbo       $    12.04   every single order

For 'spread' (how wide the spread is during the day) take bbo-1m: $0.06
The most detailed data (mbo) would be $12.04
```

Tasks: `trend`, `backtest`, `spread`, `flow`, `slippage`, `news`, `depth`, `queue`
(`python cost.py --help` explains them). Which data fits which task is my own pick, not Databento's.

## 4. CME future vs Binance spot

`python futures_vs_spot.py`

How much more or less does bitcoin cost on CME than on Binance, and how does it change over a month?

![futures vs spot](charts/futures_vs_spot.png)

- In November 2026 the future was about 0.1% above spot (median), and above it 81% of the time.
- The gap was 0.3-0.4% in the first week and almost zero before the November contract expired (27 November).
- With the December contract it jumps back to about 0.2%. That is a different contract, not a market move.
- Binance prices are in USDT, which was about 0.1% below $1. Without converting it,
  the future looks 0.1% **cheaper** than spot in late November, when they really were almost equal.

Data: the same `ohlcv-1m` as in the first chart, and the free monthly files from
[data.binance.vision](https://data.binance.vision). I count 1 USDC as $1, which is close but not exact.
Fees are not included. Hours with less than 10 minutes of trading are not drawn (mostly weekends).

## Notes

Downloaded data is kept in `data/`, so running a script again is free.
