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
