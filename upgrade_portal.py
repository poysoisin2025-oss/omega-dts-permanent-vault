import os, json, subprocess, urllib.request

W = os.path.expanduser("~/nt2026_web")
state = json.load(open(f"{W}/PYTHONUIM_L2_Live_State.json"))

html = f"""<!DOCTYPE html><html lang="th"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>PYTHONUIM L2 | NT-2026 & Ω-DTS™ Official Portal</title>
<style>
body{{background:#0b0f19;color:#e2e8f0;font-family:sans-serif;padding:16px;max-width:820px;margin:auto;line-height:1.5}}
.card{{background:#151c2c;border:1px solid #d4af37;border-radius:12px;padding:18px;margin-bottom:16px}}
h1,h2{{color:#f5c542;margin-top:0;font-size:1.25rem}}
.row{{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:6px 0}}
code{{background:#090d16;padding:6px 10px;border-radius:6px;color:#38bdf8;word-break:break-all;font-size:0.85rem;flex:1}}
button{{background:#d4af37;color:#0b0f19;border:none;padding:8px 14px;border-radius:6px;font-weight:bold;cursor:pointer}}
button:active{{opacity:0.8}}
input{{width:100%;box-sizing:border-box;background:#090d16;border:1px solid #334155;color:#fff;padding:10px;border-radius:6px;margin:6px 0;font-family:monospace}}
.badge{{background:#16a34a;color:#fff;padding:4px 10px;border-radius:20px;font-size:12px;font-weight:bold}}
</style></head><body>

<div class="card">
  <h1>PYTHONUIM L2 — NT-2026 & Ω-DTS™</h1>
  <span class="badge">{state['status']}</span>
  <p><b>เจ้าของลิขสิทธิ์:</b> นายนพดล ทองเรือง (Nopphadon Thongrueang)</p>
  <p><b>Owner Wallet (Base / EVM):</b></p>
  <div class="row"><code id="w1">{state['owner_wallet']}</code><button onclick="cp('w1')">คัดลอก</button></div>
</div>

<div class="card">
  <h2>🪙 เหรียญประจำระบบ: PYTHONUIM COIN (PNC)</h2>
  <p><b>จำนวนเหรียญทั้งหมด (Total Supply):</b> {state['pnc_supply']}</p>
  <p><b>PNC Contract Address:</b></p>
  <div class="row"><code id="w2">{state['pnc_token_address']}</code><button onclick="cp('w2')">คัดลอก</button></div>
</div>

<div class="card">
  <h2>🛡️ ระบบตรวจสอบหลักฐาน: Ω-DTS™ Merkle Verifier</h2>
  <p><b>Verifier Contract Address:</b></p>
  <div class="row"><code id="w3">{state['verifier_contract_address']}</code><button onclick="cp('w3')">คัดลอก</button></div>
  <p><b>Bitcoin L1 OTS Anchors:</b> Blocks #976711, #977205, #977206</p>
  <hr style="border-color:#263147;margin:14px 0">
  <b>ตรวจสอบความถูกต้องคู่แฮช 64 หลัก (Live SHA-256 Pair Verifier):</b>
  <input id="hL" placeholder="วางค่า Left Hash (64 ตัวอักษร)">
  <input id="hR" placeholder="วางค่า Right Hash (64 ตัวอักษร)">
  <button onclick="calcHash()" style="width:100%;margin-top:6px">คำนวณ Parent Hash (SHA-256)</button>
  <p id="res" style="color:#4ade80;word-break:break-all;font-family:monospace;font-size:0.85rem"></p>
</div>

<script>
function cp(id){{navigator.clipboard.writeText(document.getElementById(id).innerText);alert('คัดลอกแอดเดรสเรียบร้อยแล้ว!');}}
async function calcHash(){{
  const l=document.getElementById('hL').value.trim().replace(/^0x/,'');
  const r=document.getElementById('hR').value.trim().replace(/^0x/,'');
  if(l.length!==64||r.length!==64){{document.getElementById('res').innerText='กรุณากรอกแฮช 64 หลักให้ครบทั้ง 2 ช่อง';return;}}
  const buf=new Uint8Array(64);
  for(let i=0;i<32;i++){{buf[i]=parseInt(l.substr(i*2,2),16);buf[i+32]=parseInt(r.substr(i*2,2),16);}}
  const hash=await crypto.subtle.digest('SHA-256',buf);
  const hex=Array.from(new Uint8Array(hash)).map(b=>b.toString(16).padStart(2,'0')).join('');
  document.getElementById('res').innerText='Parent SHA-256: 0x'+hex;
}}
</script></body></html>"""

open(f"{W}/index.html", "w", encoding="utf-8").write(html)
subprocess.run(["omega-autopilot"])
u = "https:" + chr(47)*2 + "poysoisin2025-oss.github\x2eio" + chr(47) + "omega-dts-permanent-vault" + chr(47)
print("เปิดดูหน้าเว็บจริงได้ที่:", u)
