"""CLI: python3 -m tailrisk.cli --sample --size 500 --risk-budget 50
       python3 -m tailrisk.cli --mint <SOLANA_MINT> --size 500 --risk-budget 50
Live mode needs COINGECKO_API_KEY (see .env.example). Paper/risk tool only:
it never signs, swaps, or touches a wallet."""
import argparse, json, sys
from .coingecko import CoinGecko, NoKey
from .risk import risk_report
from .sample import sample_token


def _f(x, default=None):
    try:
        return float(x)
    except (TypeError, ValueError):
        return default


def live_inputs(cg, mint):
    tok = cg.token(mint).get("data", {}).get("attributes", {})
    pools = cg.token_pools(mint).get("data", [])
    if not pools:
        raise SystemExit("No Solana pools found for that mint on CoinGecko onchain.")
    pool = max(pools, key=lambda p: _f(p["attributes"].get("reserve_in_usd"), 0))
    a = pool["attributes"]
    ohlcv = cg.pool_ohlcv(pool["id"].split("_", 1)[-1]).get("data", {}).get("attributes", {}).get("ohlcv_list", [])
    closes = [row[4] for row in sorted(ohlcv)]  # [ts,o,h,l,c,v]
    return dict(name=tok.get("name") or tok.get("symbol") or mint,
                spot=_f(tok.get("price_usd")) or (closes[-1] if closes else None),
                closes_hourly=closes,
                pool_reserve_usd=_f(a.get("reserve_in_usd"), 0) / 2,  # quote side approx
                volume_24h_usd=_f((a.get("volume_usd") or {}).get("h24"), 0),
                pool_age_days=None, top10_holder_frac=None)  # TODO: security/holders endpoints (Analyst)


def main(argv=None):
    ap = argparse.ArgumentParser(description="TailRisk — Solana long-tail position sizer")
    ap.add_argument("--sample", action="store_true", help="run on labelled sample data")
    ap.add_argument("--mint", help="Solana token mint address (live CoinGecko data)")
    ap.add_argument("--size", type=float, default=500, help="intended position USD")
    ap.add_argument("--risk-budget", type=float, default=50, help="max expected tail loss USD")
    args = ap.parse_args(argv)
    if args.sample:
        inputs = sample_token()
    elif args.mint:
        try:
            inputs = live_inputs(CoinGecko(), args.mint)
        except NoKey as e:
            print(f"{e}\nTip: --sample runs the full pipeline offline.", file=sys.stderr)
            return 2
    else:
        ap.error("pass --sample or --mint")
    report = risk_report(intended_usd=args.size, risk_budget_usd=args.risk_budget, **inputs)
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
