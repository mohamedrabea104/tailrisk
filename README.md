# TailRisk — Solana long-tail position sizer (CoinGecko × Superteam "Long Tail", Trading track)

**Problem:** traders size long-tail Solana tokens by vibes. A $500 buy into an
$85k pool with 58% top-10 concentration is a different trade than $500 into a
deep pool — but no tool shows the tail probability, entry slippage, and the
maximum size your risk budget actually allows, in one auditable number set.

**What it does:** paste a Solana mint → TailRisk pulls CoinGecko onchain pool,
OHLCV and token data, then reports:
- GBM probability of −20% in 24h and −50% in 7d (realised vol from pool OHLCV)
- Entry slippage for your intended size (constant-product approximation)
- **Maximum position** given your risk budget, and which constraint binds
  (risk budget vs pool liquidity)
- Red flags: young pool, holder concentration, volume/reserve churn
- Every assumption printed next to the result. Paper/risk tool — it never
  signs, swaps, or connects a wallet. No profit claims.

Arabic + English UI included (MENA retail is the underserved user).

## Run it
```bash
python3 -m tailrisk.cli --sample --size 500 --risk-budget 50   # offline, labelled sample
cp .env.example .env   # add COINGECKO_API_KEY, then:
python3 -m tailrisk.cli --mint <SOLANA_MINT> --size 500 --risk-budget 50
python3 -m unittest discover -s tests
python3 -m tailrisk.web            # EN/AR web UI at http://127.0.0.1:8765/ (sample offline; live mint needs key in env/.env)
```
Python 3.10+, stdlib only.

## How CoinGecko API is used
Core data source: onchain Solana endpoints — token data, token pools
(reserve/volume), pool OHLCV (volatility), trending pools (discovery).
Demo plan (free) or hackathon Analyst plan; key via env only.
Data attribution: "Data by CoinGecko" wherever shown, per attribution guide.

## How Solana is used
All market data is Solana onchain data (network `solana`: DEX pools, trades,
OHLCV). Optional stretch: anchor a hash of each paper decision to Solana
devnet via memo — no mainnet funds, no wallet connection required to use it.

## Built during the hackathon
New project started 8 Dec 2026 for Long Tail (build window 1–15 Dec).
GBM approach informed by the author's prior prediction-market modelling;
all code in this repo is new.

## Roadmap to 15 Dec
- [x] Live key wired + holder/security endpoints (Analyst)
- [x] Web UI (EN/AR toggle + RTL, sample/live, local decision log) — `tailrisk/web.py`, stdlib only
- [ ] Trending-pool watchlist
- [ ] Backtest: did flagged tokens actually draw down? (survivorship-aware)
- [x] Screenshots + demo video (91s, TTS narration)
