#!/usr/bin/env python3
"""GhostCheck: is this bug bounty program fileable+payable, or a ghost?
Passive read-only checks on the program's own public pages + DNS MX.
Stdlib only. Run: python3 src/ghostcheck.py [port]  -> http://localhost:8787
CLI:  python3 src/ghostcheck.py --check https://example.com/bounty
"""
import json, re, sys, urllib.request, urllib.parse, datetime, html
from http.server import BaseHTTPRequestHandler, HTTPServer

UA = {"User-Agent": "GhostCheck/1.0 (passive program-page check)"}

def fetch(url, timeout=10):
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read(400_000).decode("utf-8", "ignore"), r.geturl()
    except Exception as e:
        return None, f"{type(e).__name__}: {e}", url

def mx_records(domain):
    url = "https://dns.google/resolve?" + urllib.parse.urlencode({"name": domain, "type": "MX"})
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=10) as r:
            data = json.load(r)
        return [a["data"] for a in data.get("Answer", []) if a.get("type") == 15]
    except Exception:
        return []

SAFE = [r"safe harbor", r"safe harbour", r"will not pursue legal", r"authorized testing", r"authorised testing"]
SCOPE = [r"in[- ]scope", r"scope", r"eligible assets"]
REWARD = [r"\$\s?[\d,]+", r"reward", r"bounty", r"payout"]
PAYGATE = [r"pay[- ]to[- ]submit", r"submission fee", r"stake required", r"deposit required", r"antispam fee"]
CONTACT = [r"security@", r"disclosure@", r"report a vulnerability", r"submit a report", r"intake"]

def find(pats, text):
    low = text.lower()
    hits = []
    for p in pats:
        m = re.search(p, low)
        if m:
            s = max(0, m.start()-80); hits.append(re.sub(r"\s+", " ", text[s:m.end()+80]).strip())
    return hits

def check(url):
    if not url.startswith("http"): url = "https://" + url
    host = urllib.parse.urlparse(url).hostname or ""
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    status, body, final = fetch(url)
    text = re.sub(r"<[^>]+>", " ", body) if status else ""
    mx = mx_records(host)
    sec_status, sec_body, _ = fetch(f"https://{host}/.well-known/security.txt")
    checks = []
    def add(name, ok, evidence, source):
        checks.append({"check": name, "ok": bool(ok), "evidence": evidence, "source": source, "at": now})
    add("Program page reachable", status and status < 400, f"HTTP {status}", final)
    add("Live mail channel (MX)", mx, "; ".join(mx) if mx else "no MX records", f"dns.google MX {host}")
    add("security.txt", sec_status == 200 and "contact" in sec_body.lower(),
        (sec_body.strip().splitlines() or [""])[0][:160] if sec_status == 200 else f"HTTP {sec_status}",
        f"https://{host}/.well-known/security.txt")
    contact = find(CONTACT, text)
    add("Reporting contact/intake", contact, contact[0] if contact else "none found on page", final)
    safe = find(SAFE, text)
    add("Written safe harbor", safe, safe[0] if safe else "none found on page", final)
    scope = find(SCOPE, text)
    add("Written scope", scope, scope[0] if scope else "none found on page", final)
    reward = find(REWARD, text)
    add("Reward economics", reward, reward[0] if reward else "none found on page", final)
    paygate = find(PAYGATE, text)
    add("No pay-to-submit gate", not paygate, paygate[0] if paygate else "no pay-gate markers", final)
    dead_channel = not mx and not contact and sec_status != 200
    if dead_channel or paygate:
        verdict = "GHOST"
    elif safe and scope and (mx or contact):
        verdict = "ELIGIBLE"
    else:
        verdict = "CONDITIONALLY ELIGIBLE"
    return {"url": url, "host": host, "checked_at": now, "verdict": verdict, "checks": checks}

PAGE = """<!doctype html><meta charset=utf-8><title>GhostCheck</title>
<style>body{font-family:system-ui;max-width:760px;margin:40px auto;padding:0 16px}
input{width:75%;padding:10px}button{padding:10px 18px}.v{font-size:28px;font-weight:700}
td,th{border:1px solid #ccc;padding:6px;text-align:left}table{border-collapse:collapse;width:100%}</style>
<h1>GhostCheck</h1><p>Is this bug bounty program actually fileable and payable — or a ghost?</p>
<input id=u placeholder="https://example.com/bounty"><button onclick=go()>Check</button>
<div id=o></div><script>
async function go(){o.innerHTML='Checking…';
let r=await fetch('/api/check?url='+encodeURIComponent(u.value));let d=await r.json();
o.innerHTML='<p class=v>'+d.verdict+'</p><p>'+d.url+' · '+d.checked_at+'</p><table>'+
d.checks.map(c=>'<tr><td>'+(c.ok?'✅':'❌')+'</td><td>'+c.check+'</td><td>'+c.evidence+'</td><td>'+c.source+'</td></tr>').join('')+'</table>'}
</script>"""

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        p = urllib.parse.urlparse(self.path)
        if p.path == "/api/check":
            q = urllib.parse.parse_qs(p.query).get("url", [""])[0]
            body = json.dumps(check(q)).encode(); ct = "application/json"
        else:
            body = PAGE.encode(); ct = "text/html"
        self.send_response(200); self.send_header("Content-Type", ct); self.end_headers()
        self.wfile.write(body)
    def log_message(self, *a): pass

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--check":
        print(json.dumps(check(sys.argv[2]), indent=2))
    else:
        port = int(sys.argv[1]) if len(sys.argv) > 1 else 8787
        print(f"GhostCheck on http://localhost:{port}")
        HTTPServer(("0.0.0.0", port), H).serve_forever()
