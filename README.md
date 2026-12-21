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
