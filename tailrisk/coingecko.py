"""CoinGecko API client (stdlib only).

Plans:
  demo  -> https://api.coingecko.com/api/v3     header x-cg-demo-api-key
  pro   -> https://pro-api.coingecko.com/api/v3 header x-cg-pro-api-key
           (hackathon complimentary Analyst key is a Pro-root key)

Key comes from COINGECKO_API_KEY env only. Never commit a real key.
Without a key the client raises NoKey; callers fall back to labelled sample data.
"""
import json, os, urllib.parse, urllib.request

ROOTS = {"demo": "https://api.coingecko.com/api/v3",
         "pro": "https://pro-api.coingecko.com/api/v3"}
HEADERS = {"demo": "x-cg-demo-api-key", "pro": "x-cg-pro-api-key"}


class NoKey(Exception):
    pass


class CoinGecko:
    def __init__(self, key=None, plan=None, timeout=20):
        self.key = key or os.environ.get("COINGECKO_API_KEY", "").strip()
        self.plan = (plan or os.environ.get("COINGECKO_PLAN", "pro")).lower()
        if self.plan not in ROOTS:
            raise ValueError("COINGECKO_PLAN must be 'demo' or 'pro'")
        self.timeout = timeout

    def get(self, path, params=None):
        if not self.key:
            raise NoKey("Set COINGECKO_API_KEY (free Demo key, or hackathon Analyst key)")
        url = ROOTS[self.plan] + path
        if params:
            url += "?" + urllib.parse.urlencode(params)
        req = urllib.request.Request(url, headers={
            HEADERS[self.plan]: self.key, "accept": "application/json",
            "User-Agent": "tailrisk-longtail/0.1"})
        with urllib.request.urlopen(req, timeout=self.timeout) as r:
            return json.loads(r.read().decode())

    # --- Solana onchain (network id: solana) ---
    def trending_pools_solana(self, page=1):
        return self.get("/onchain/networks/solana/trending_pools", {"page": page})

    def token(self, mint):
        return self.get(f"/onchain/networks/solana/tokens/{mint}")

    def token_pools(self, mint, page=1):
        return self.get(f"/onchain/networks/solana/tokens/{mint}/pools", {"page": page})

    def pool_ohlcv(self, pool, timeframe="hour", aggregate=1, limit=168):
        return self.get(f"/onchain/networks/solana/pools/{pool}/ohlcv/{timeframe}",
                        {"aggregate": aggregate, "limit": limit, "currency": "usd"})

    def markets(self, per_page=50, page=1):
        return self.get("/coins/markets", {"vs_currency": "usd", "order": "volume_desc",
                                           "per_page": per_page, "page": page})
