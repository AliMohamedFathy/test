import requests
import pandas as pd

BASE_URL = "https://YOUR-APP.onrender.com"   # غيّره
API_KEY = "YOUR_SECRET_KEY"                   # نفس قيمة API_KEY في Render
HEADERS = {"x-api-key": API_KEY}


def fetch_all(**filters):
    rows, skip, limit = [], 0, 1000
    while True:
        r = requests.get(f"{BASE_URL}/customers", headers=HEADERS, timeout=90,
                         params={"skip": skip, "limit": limit, **filters})
        r.raise_for_status()
        batch = r.json()["data"]
        if not batch:
            break
        rows.extend(batch)
        skip += limit
    return pd.DataFrame(rows)


if __name__ == "__main__":
    df = fetch_all()
    print(df.shape)
    print(df.head())
