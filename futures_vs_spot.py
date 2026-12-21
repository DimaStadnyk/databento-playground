"""Is bitcoin on CME more or less expensive than on Binance, and how does it change?"""
import os

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

from common import load, save_chart

START = pd.Timestamp("2026-11-02", tz="UTC")
END = pd.Timestamp("2026-11-30", tz="UTC")


def binance_close(symbol):
    """Minute close prices from the free monthly files on data.binance.vision."""
    month = f"{START:%Y-%m}"
    path = f"data/{symbol}-1m-{month}.csv"
    if not os.path.exists(path):
        os.makedirs("data", exist_ok=True)
        url = f"https://data.binance.vision/data/spot/monthly/klines/{symbol}/1m/{symbol}-1m-{month}.zip"
        pd.read_csv(url, header=None).to_csv(path, header=False, index=False)
    candles = pd.read_csv(path, header=None)
    time = pd.to_datetime(candles[0], unit="us", utc=True)  # open time, microseconds
    return pd.Series(candles[4].values, index=time)


futures = load(
    dataset="GLBX.MDP3",
    symbols="BTC.v.0",
    stype_in="continuous",
    schema="ohlcv-1m",
    start=START,
    end=END,
)

# Binance prices are in USDT, not dollars, and USDT is not exactly $1.
# USDC is very close to $1, so use it to turn USDT into dollars.
spot_usdt = binance_close("BTCUSDT")
spot_usd = spot_usdt / binance_close("USDCUSDT")

# only minutes when the future traded are compared, the rest become NaN
premium = pd.DataFrame({
    "usd": (futures["close"] / spot_usd - 1) * 100,
    "usdt": (futures["close"] / spot_usdt - 1) * 100,
}).dropna()
hourly = premium.resample("h").median()
hourly[premium["usd"].resample("h").count() < 10] = None  # too few trades to trust

# the continuous symbol jumps to the next contract when it gets more volume
contract = futures["instrument_id"]
rolls = contract.index[contract != contract.shift()][1:]

daily = premium.groupby(premium.index.date).median()
print(daily.round(3).to_string())
print(f"\nmonth, in dollars: {premium['usd'].median():+.3f}%, if USDT was $1: {premium['usdt'].median():+.3f}%")
print(f"above spot {(premium['usd'] > 0).mean():.0%} of the time")
print("contract changes:", *rolls)

INK, GRAY = "#191919", "#666666"
fig, ax = plt.subplots(figsize=(12, 5.5))
ax.plot(hourly["usdt"], color="#f47230", lw=1.2, label="Binance price as is, in USDT")
ax.plot(hourly["usd"], color="#257de0", lw=2, label="Binance price converted to dollars")
ax.axhline(0, color=INK, lw=1)
for roll in rolls:
    ax.axvline(roll, color=GRAY, ls="--", lw=1.2)
    ax.text(roll, 1.01, "next contract", ha="center", va="bottom", color=GRAY, transform=ax.get_xaxis_transform())
ax.set_ylabel("CME future above / below spot, %")
ax.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MO))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%a %d %b"))
ax.set_xlim(START, END)
ax.grid(axis="y", color="#e7e7e7")
ax.set_axisbelow(True)
ax.spines[["top", "right"]].set_visible(False)
ax.legend(frameon=False, loc="lower left")
ax.set_title("The CME bitcoin premium over Binance melts to zero, then jumps with the next contract", loc="left", fontweight="bold", fontsize=14, pad=22)
save_chart(fig, "futures_vs_spot")
