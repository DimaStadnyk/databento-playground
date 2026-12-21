"""What happens to CME bitcoin price and spread when the Fed announces the rate?"""
import os

import databento as db
import matplotlib.pyplot as plt
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

# rate decision of 9 December 2026: +0.25%, to 4.00-4.25%
# https://www.federalreserve.gov/newsevents/pressreleases/monetary20261209a.htm
DECISION = pd.Timestamp("2026-12-09 14:00", tz="America/New_York")
WINDOW = pd.Timedelta(minutes=5)
CACHE = "data/btc_fed_mbp1.dbn.zst"

request = dict(
    dataset="GLBX.MDP3",
    symbols="BTC.v.0",
    stype_in="continuous",
    schema="mbp-1",  # every change of the best bid and ask
    start=DECISION - WINDOW,
    end=DECISION + WINDOW,
)

if os.path.exists(CACHE):
    data = db.DBNStore.from_file(CACHE)
else:
    client = db.Historical()
    print(f"cost: ${client.metadata.get_cost(**request):.2f}")
    os.makedirs("data", exist_ok=True)
    data = client.timeseries.get_range(**request, path=CACHE)

quotes = data.to_df()
quotes["mid"] = (quotes["bid_px_00"] + quotes["ask_px_00"]) / 2
quotes["spread"] = quotes["ask_px_00"] - quotes["bid_px_00"]
minutes = (quotes.index - DECISION).total_seconds() / 60

# quotes don't come at a steady pace, so take the last one of every 0.1 second
# and carry it forward. A plain median would count the busy seconds many times.
steady = quotes[["mid", "spread"]].resample("100ms").last().ffill()
before = steady[: DECISION - pd.Timedelta("1ms")]
usual = before["spread"].median()
worst = quotes["spread"].max()
worst_time = quotes["spread"].idxmax()
price_before = before["mid"].iloc[-1]
price_after = steady["mid"].iloc[-1]

print(f"usual spread before: ${usual:.0f}")
print(f"widest spread: ${worst:.0f}, {(worst_time - DECISION).total_seconds():.1f}s after 14:00:00")
print(f"price: {price_before:,.0f} -> {price_after:,.0f} ({price_after / price_before - 1:+.2%})")
print("median spread by minute:")
by_minute = steady["spread"].groupby((steady.index - DECISION) // pd.Timedelta("1min")).median()
print(by_minute.to_string())

INK, GRAY = "#191919", "#666666"
fig, (top, bottom) = plt.subplots(2, 1, figsize=(11, 7), sharex=True)
top.step(minutes, quotes["mid"], where="post", color="#257de0", lw=1.5)
top.set_ylabel("Mid price, $")
top.yaxis.set_major_formatter("{x:,.0f}")
bottom.step(minutes, quotes["spread"], where="post", color="#f47230", lw=1.2)
bottom.set_ylabel("Bid-ask spread, $")
bottom.set_ylim(0)
bottom.set_xlabel("Minutes from the decision (14:00 New York)")
bottom.set_xticks(range(-5, 6))
bottom.annotate(
    rf"\${worst:.0f}, normally \${usual:.0f}",
    ((worst_time - DECISION).total_seconds() / 60, worst),
    xytext=(10, -4), textcoords="offset points", color=INK,
)
for ax in (top, bottom):
    ax.axvline(0, color=GRAY, ls="--", lw=1.2)
    ax.grid(axis="y", color="#e7e7e7")
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_xlim(-5, 5)
top.set_title(
    f"Fed raises the rate: the bitcoin spread gets {worst / usual:.0f}x wider in 2 seconds",
    loc="left", fontweight="bold", fontsize=14,
)
fig.tight_layout()
os.makedirs("charts", exist_ok=True)
fig.savefig("charts/fed_minute.png", dpi=150)
