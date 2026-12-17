import os, subprocess
p = os.path.expandvars("$PREFIX/bin/omega-autopilot")
s = open(p, encoding="utf-8").read()
new_ui = """html = f'''<!DOCTYPE html><html lang="th"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>PYTHONUIM L2 | NT-2026 & Ω-DTS™</title><style>body{{background:#0b0f19;color:#e2e8f0;font-family:sans-serif;padding:16px;max-width:800px;margin:auto}}
.card{{background:#151c2c;border:1px solid #d4af37;border-radius:12px;padding:16px;margin-bottom:14px}}h1,h2{{color:#f5c542;margin:0 0 8px}}
.row{{display:flex;gap:8px;align-items:center}}code{{background:#090d16;padding:6px;border-radius:6px;color:#38bdf8;word-break:break-all;flex:1;font-size:12px}}
button{{background:#d4af37;color:#000;border:none;padding:8px 12px;border-radius:6px;font-weight:bold}}
input{{width:100%;box-sizing:border-box;background:#090d16;border:1px solid #334155;color:#fff;padding:8px;border-radius:6px;margin:4px 0}}</style></head><body>
<div class="card"><h1>PYTHONUIM L2 — NT-2026 & Ω-DTS™</h1><p><b>Owner:</b> นายนพดล ทองเรือง | <span style="color:#4ade80">{state['status']}</span></p>
<div class="row"><code id="w1">{state['owner_wallet']}</code><button onclick="cp('w1')">Copy</button></div></div>
<div class="card"><h2>🪙 {state['pnc_supply']} (PNC)</h2><div class="row"><code id="w2">{state['pnc_token_address']}</code><button onclick="cp('w2')">Copy</button></div></div>
<div class="card"><h2>🛡️ Ω-DTS™ Merkle Verifier</h2><div class="row"><code id="w3">{state['verifier_contract_address']}</code><button onclick="cp('w3')">Copy</button></div>
<p style="font-size:13px">Bitcoin L1 OTS: #976711, #977205, #977206</p><input id="hL" placeholder="Left Hash (64-hex)"><input id="hR" placeholder="Right Hash (64-hex)">
<button onclick="calc()" style="width:100%;margin-top:4px">Verify SHA-256 Pair</button><p id="res" style="color:#4ade80;word-break:break-all;font-size:12px"></p></div>
<script>function cp(i){{navigator.clipboard.writeText(document.getElementById(i).innerText);alert('Copied!');}}
async function calc(){{const l=document.getElementById('hL').value.trim().replace(/^0x/,''),r=document.getElementById('hR').value.trim().replace(/^0x/,'');
if(l.length!==64||r.length!==64){{document.getElementById('res').innerText='กรุณากรอกแฮช 64 หลักให้ครบ';return;}}
const b=new Uint8Array(64);for(let i=0;i<32;i++){{b[i]=parseInt(l.substr(i*2,2),16);b[i+32]=parseInt(r.substr(i*2,2),16);}}
const h=await crypto.subtle.digest('SHA-256',b);document.getElementById('res').innerText='0x'+Array.from(new Uint8Array(h)).map(x=>x.toString(16).padStart(2,'0')).join('');}}</script></body></html>'''"""
start, end = s.index('html = f"""'), s.index('open(f"{W}/index.html"')
open(p, "w", encoding="utf-8").write(s[:start] + new_ui + "\n" + s[end:])
subprocess.run(["omega-autopilot"])
