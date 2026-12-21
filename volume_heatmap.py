"""When is CME bitcoin liquid? Volume by weekday and hour, London time."""
import os

import databento as db
import matplotlib.pyplot as plt
import pandas as pd
from dotenv import load_dotenv
from matplotlib.colors import LinearSegmentedColormap

load_dotenv()

# 4 full weeks, after both the UK and the US changed their clocks
START = "2026-11-02"
END = "2026-11-30"
TZ = "Europe/London"
CACHE = "data/btc_ohlcv_1m.dbn.zst"

request = dict(
    dataset="GLBX.MDP3",
    symbols="BTC.v.0",  # contract with the most volume the day before
    stype_in="continuous",
    schema="ohlcv-1m",
    start=pd.Timestamp(START, tz=TZ),
    end=pd.Timestamp(END, tz=TZ),
)

if os.path.exists(CACHE):
    data = db.DBNStore.from_file(CACHE)
else:
    client = db.Historical()
    print(f"cost: ${client.metadata.get_cost(**request):.2f}")
    os.makedirs("data", exist_ok=True)
    data = client.timeseries.get_range(**request, path=CACHE)

volume = data.to_df()["volume"].tz_convert(TZ)

# minutes without trades are not in the data, so fill the empty hours with 0
hours = pd.date_range(START, END, freq="h", tz=TZ, inclusive="left")
hourly = volume.resample("h").sum().reindex(hours, fill_value=0)

# median over the weeks, so one holiday or one crazy day doesn't change the picture
table = hourly.groupby([hourly.index.day_of_week, hourly.index.hour]).median().unstack()

weekdays = table.loc[0:4]
morning = weekdays.loc[:, 8:11].mean().mean()
afternoon = weekdays.loc[:, 14:17].mean().mean()
# one BTC contract is 5 bitcoin
print(f"London morning (08-12): {morning:.0f} contracts/hour = {morning * 5:.0f} BTC")
print(f"New York open  (14-18): {afternoon:.0f} contracts/hour = {afternoon * 5:.0f} BTC")

blues = LinearSegmentedColormap.from_list("blues", ["#cce3fd", "#338ced", "#0e3d7e"])
fig, ax = plt.subplots(figsize=(13, 5))
mesh = ax.pcolormesh(range(25), range(8), table, cmap=blues, edgecolors="white", linewidth=2)
ax.invert_yaxis()
ax.set_xticks([h + 0.5 for h in range(24)], [f"{h:02d}" for h in range(24)])
ax.set_yticks([d + 0.5 for d in range(7)], ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
ax.set_xlabel("Hour, London time")
ax.tick_params(length=0)
ax.spines[:].set_visible(False)
fig.colorbar(mesh, label="Contracts per hour (median)", pad=0.02).outline.set_visible(False)
for start, end, label in [(8, 12, "London morning"), (14, 18, "New York open")]:
    ax.plot([start + 0.1, end - 0.1], [-0.12, -0.12], color="#191919", lw=2, clip_on=False)
    ax.text((start + end) / 2, -0.22, label, ha="center", va="bottom")
ax.set_title(
    f"CME bitcoin trades {afternoon / morning:.0f}x more after New York opens than in the London morning",
    loc="left", fontweight="bold", fontsize=14, pad=28,
)
fig.tight_layout()
os.makedirs("charts", exist_ok=True)
fig.savefig("charts/volume_heatmap.png", dpi=150)
