import os

import databento as db
from dotenv import load_dotenv

load_dotenv()


def load(name, **request):
    """Download once, then read from the data folder so we don't pay twice."""
    path = f"data/{name}.dbn.zst"
    if not os.path.exists(path):
        client = db.Historical()
        print(f"cost: ${client.metadata.get_cost(**request):.2f}")
        os.makedirs("data", exist_ok=True)
        client.timeseries.get_range(**request, path=path)
    return db.DBNStore.from_file(path).to_df()


def save_chart(fig, name):
    os.makedirs("charts", exist_ok=True)
    fig.tight_layout()
    fig.savefig(f"charts/{name}.png", dpi=150)
