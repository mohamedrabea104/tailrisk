"""TailRisk web UI — stdlib only. Run: python3 -m tailrisk.web [--port 8765]
Sample mode works offline; live mode needs COINGECKO_API_KEY in env or .env
(loaded here, never printed). Paper/risk tool: never signs or swaps."""
import argparse, json, os, re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
from .cli import live_inputs
from .coingecko import CoinGecko, NoKey
from .risk import risk_report
from .sample import sample_token

MINT_RE = re.compile(r"^[1-9A-HJ-NP-Za-km-z]{32,44}$")

def load_dotenv(path=".env"):
    if os.path.exists(path):
        for line in open(path):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip("\"'"))

def report_for(q):
    size = float(q.get("size", ["500"])[0]); risk = float(q.get("risk", ["50"])[0])
    if not (0 < size <= 1_000_000 and 0 < risk <= 1_000_000):
        raise ValueError("size and risk budget must be positive")
    mint = (q.get("mint", [""])[0] or "").strip()
    if mint:
        if not MINT_RE.match(mint):
            raise ValueError("mint must be a Solana base58 address (32-44 chars)")
        load_dotenv()
        inputs = live_inputs(CoinGecko(), mint); mode = "live"
    else:
        inputs = sample_token(); mode = "sample"
    r = risk_report(intended_usd=size, risk_budget_usd=risk, **inputs)
    r["mode"] = mode
    return r

PAGE = """<!doctype html><html lang="en" dir="ltr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>TailRisk — Solana long-tail position sizer</title>
<style>
:root{color-scheme:dark}body{font-family:system-ui,sans-serif;background:#0b1020;color:#e8ecf8;margin:0;padding:24px}
main{max-width:860px;margin:auto}h1{margin:.2em 0}.sub{color:#9fb0d8}
form{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px;background:#141b33;padding:16px;border-radius:14px}
label{display:grid;gap:6px;font-size:.9em}input,button{padding:10px;border-radius:9px;border:1px solid #33406b;background:#0b1020;color:inherit}
button{background:#3b6fe0;border:0;cursor:pointer;font-weight:700}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px;margin-top:16px}
.card{background:#141b33;border-radius:14px;padding:16px}.big{font-size:1.7em;font-weight:800}.warn{color:#ffb454}.bad{color:#ff7a7a}.ok{color:#7ae2a8}
footer{color:#9fb0d8;margin-top:20px;font-size:.9em}ul{margin:.4em 0}
</style></head><body><main>
<button id="lang" type="button">العربية</button>
<h1>TailRisk</h1><p class="sub" data-en="Size a long-tail Solana trade by tail probability, slippage and your risk budget — not by vibes. Paper tool: it never signs, swaps or connects a wallet."
data-ar="احسب حجم صفقة سولانا حسب احتمال الهبوط والانزلاق وميزانية المخاطرة — مش بالإحساس. أداة ورقية: لا توقّع ولا تبدّل ولا تصل محفظة."></p>
<form id="f">
<label><span data-en="Solana mint (blank = labelled sample)" data-ar="عنوان العملة (فارغ = بيانات تجريبية)"></span>
<input name="mint" autocomplete="off" spellcheck="false" placeholder="e.g. So11111111111111111111111111111111111111112"></label>
<label><span data-en="Intended size (USD)" data-ar="الحجم المطلوب (دولار)"></span>
<input name="size" type="number" min="1" step="any" value="500" required></label>
<label><span data-en="Risk budget (USD)" data-ar="ميزانية المخاطرة (دولار)"></span>
<input name="risk" type="number" min="1" step="any" value="50" required></label>
<button type="submit" data-en="Run risk report" data-ar="احسب المخاطرة"></button>
</form>
<section id="out" aria-live="polite"></section>
<footer>Data by CoinGecko · GBM model, mu=0, assumptions shown with every result · No profit claims.</footer>
</main><script>
let ar=false;const $=s=>document.querySelector(s);
function applyLang(){document.documentElement.lang=ar?'ar':'en';document.documentElement.dir=ar?'rtl':'ltr';
document.querySelectorAll('[data-en]').forEach(e=>e.textContent=ar?e.dataset.ar:e.dataset.en);$('#lang').textContent=ar?'English':'العربية';}
$('#lang').onclick=()=>{ar=!ar;applyLang();};
const pct=x=>(100*x).toFixed(1)+'%';
$('#f').onsubmit=async e=>{e.preventDefault();$('#out').textContent=ar?'جارٍ الحساب…':'Calculating…';
try{const r=await fetch('/api/report?'+new URLSearchParams(new FormData(e.target)));
const d=await r.json();if(!r.ok)throw new Error(d.error||r.status);
const cls=d.risk_score_0_100>=70?'bad':d.risk_score_0_100>=40?'warn':'ok';
$('#out').innerHTML=`<div class="grid">
<div class="card"><div>${d.token} (${d.mode})</div><div class="big ${cls}">${d.risk_score_0_100}/100</div><div>${ar?'درجة المخاطرة':'Risk score'}</div></div>
<div class="card"><div class="big">${pct(d.prob_minus20pct_24h)}</div><div>${ar?'احتمال ‎-20%‎ خلال 24 ساعة':'P(-20% in 24h)'}</div></div>
<div class="card"><div class="big">${pct(d.prob_minus50pct_7d)}</div><div>${ar?'احتمال ‎-50%‎ خلال 7 أيام':'P(-50% in 7d)'}</div></div>
<div class="card"><div class="big">${pct(d.entry_slippage_frac)}</div><div>${ar?'انزلاق الدخول':'Entry slippage'}</div></div>
<div class="card"><div class="big">$${d.max_position_usd.toLocaleString()}</div><div>${ar?'أقصى حجم':'Max position'} (${d.binding_constraint})</div></div>
<div class="card"><div class="big">${d.sigma_annual}</div><div>${ar?'التقلب السنوي':'Annualised volatility'}</div></div></div>
${d.flags.length?`<div class="card warn"><strong>${ar?'تحذيرات':'Red flags'}</strong><ul>${d.flags.map(f=>`<li>${f}</li>`).join('')}</ul></div>`:''}
<p class="sub">${JSON.stringify(d.assumptions)} · ${d.data_source}</p>`;
const log=JSON.parse(localStorage.getItem('tailrisk-log')||'[]');
log.push({at:new Date().toISOString(),token:d.token,score:d.risk_score_0_100,max:d.max_position_usd});
localStorage.setItem('tailrisk-log',JSON.stringify(log.slice(-50)));
}catch(err){$('#out').innerHTML=`<p class="bad">${err.message}</p>`;}};
applyLang();
</script></body></html>"""

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        u = urlparse(self.path)
        if u.path == "/api/report":
            try:
                body, code = json.dumps(report_for(parse_qs(u.query))).encode(), 200
            except (ValueError, NoKey) as e:
                body, code = json.dumps({"error": str(e)}).encode(), 400
            except Exception as e:  # upstream API failure: say so, don't fake data
                body, code = json.dumps({"error": f"live data failed: {type(e).__name__}"}).encode(), 502
            self.send_response(code); self.send_header("Content-Type", "application/json")
        elif u.path == "/":
            body = PAGE.encode(); self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
        else:
            body = b"not found"; self.send_response(404)
        self.send_header("Content-Length", str(len(body))); self.end_headers()
        self.wfile.write(body)
    def log_message(self, *a): pass

def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("--port", type=int, default=8765)
    a = ap.parse_args(argv)
    print(f"TailRisk UI: http://127.0.0.1:{a.port}/  (sample offline; live needs COINGECKO_API_KEY)")
    ThreadingHTTPServer(("127.0.0.1", a.port), H).serve_forever()

if __name__ == "__main__":
    main()
