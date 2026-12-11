"""Labelled SAMPLE data so the demo runs before an API key arrives.
Never present these numbers as live market data."""
import math, random

def sample_token():
    rng = random.Random(42)
    price, closes = 0.012, []
    for _ in range(168):  # 7d hourly, high-vol long-tail path
        price *= math.exp(rng.gauss(-0.001, 0.045))
        closes.append(price)
    return dict(name="SAMPLE (not live data)", spot=closes[-1], closes_hourly=closes,
                pool_reserve_usd=85_000, volume_24h_usd=410_000, pool_age_days=5,
                top10_holder_frac=0.58)
