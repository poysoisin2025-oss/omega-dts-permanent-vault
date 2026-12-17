import os,sys,time,json,math,hmac,hashlib,datetime,urllib.request,subprocess,http.server,socketserver,threading
W=os.path.expanduser("~/nt2026_web")
D=os.path.expanduser("~/storage/downloads/NT2026_MASTER_SYNC")
E=os.path.join(W,".env")
S=os.path.join(W,"live_ms_pulse.json")
R=os.path.join(W,"NT2026_Clean_Chronological_Registry.json")
M=os.path.join(D,"NT2026_AI_Master_Context.md")
ROOT="0x4b227777d4dd1fc61c6f884f48641d02b4d121d3fd328cb08b5531fcacdabf8a"

def env():
 c={"GAS_WEBHOOK_URL":"","OWNER_EMAIL":"poysoisin2025@gmail.com","GH_USER":"poysoisin2025-oss","GH_REPO":"nt2026-portal","GH_TOKEN":"","SALT":"NT2026-REG-MASTER-V2"}
 if os.path.exists(E):
  for l in open(E,encoding="utf-8"):
   if "=" in l and not l.startswith("#"):
    k,v=l.strip().split("=",1);c[k]=v.strip('"').strip("'")
 open(E,"w",encoding="utf-8").write("\n".join(f'{k}="{v}"' for k,v in c.items())+"\n")
 return c

def proof(ms,idx,salt):
 slot=f"TSC-O1-{ms%1000000007:09d}"
 raw=f"REDMI10-5G|{slot}|{ms}|{idx}|{ROOT}".encode()
 d=max(1,math.ceil(math.log2(max(2,idx))))
 return {"tsc_o1":slot,"merkle_log_n":f"O(log2({max(2,idx)}))={d}","merkle_root":ROOT,"live_sha256":hashlib.sha256(raw).hexdigest(),"zk_hmac512":hmac.new(salt.encode(),raw,hashlib.sha512).hexdigest()}

def sync(note="AI & Cloud Master Sync"):
 c=env();u=datetime.datetime.now(datetime.timezone.utc);t=u.astimezone(datetime.timezone(datetime.timedelta(hours=7)));ms=int(u.timestamp()*1000);ts=int(u.timestamp())
 reg=json.load(open(R,encoding="utf-8")) if os.path.exists(R) else {"registry_id":"NT2026-REG-MASTER-V2","owner":"นายนพดล ทองเรือง (Nopphadon Thongrueang)","email":c["OWNER_EMAIL"],"history":[]}
 idx=len(reg.get("history",[]))+1;p=proof(ms,idx,c["SALT"])
 reg.setdefault("history",[]).append({"id":idx,"ict":t.isoformat(),"utc":u.isoformat(),"ms":ms,"note":note,"proof":p})
 reg["last_ict"]=t.isoformat()
 sha=hashlib.sha256(json.dumps(reg,ensure_ascii=False).encode()).hexdigest()
 reg["seal_sha256"]=sha;out=json.dumps(reg,ensure_ascii=False,indent=2)
 open(R,"w",encoding="utf-8").write(out);open(os.path.join(D,"NT2026_Master_Latest.json"),"w",encoding="utf-8").write(out)
 md=f"# NT-2026 & OMEGA-DTS AI MEMORY\n- Owner: นายนพดล ทองเรือง ({c['OWNER_EMAIL']})\n- Updated: {t.isoformat()} ({ms} ms)\n- TSC O(1): {p['tsc_o1']} | Merkle: {p['merkle_log_n']}\n- Note: {note}\n- SHA256: {sha}\n"
 open(os.path.join(W,"README.md"),"w",encoding="utf-8").write(md);open(M,"w",encoding="utf-8").write(md)
 gh="Pending Token"
 if c["GH_TOKEN"]:
  open(os.path.expanduser("~/.git-credentials"),"w").write(f"https://{c['GH_USER']}:{c['GH_TOKEN']}@github.com\n")
  os.chmod(os.path.expanduser("~/.git-credentials"),0o600)
  url=f"https://github.com/{c['GH_USER']}/{c['GH_REPO']}.git"
  subprocess.run(["git","-C",W,"remote","set-url","origin",url],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  open(os.path.join(W,".gitignore"),"w").write(".env\nlive_ms_pulse.json*\n*.log\n")
  subprocess.run(["git","-C",W,"add","index.html",".nojekyll","README.md", "NT2026_OmegaDTS_Complete_Architecture_Report.md", "OmegaDTSMerkleVerifier.sol","NT2026_Clean_Chronological_Registry.json",".gitignore"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  subprocess.run(["git","-C",W,"commit","-m",f"Sync {ts}"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  r=subprocess.run(["git","-C",W,"pull","--rebase","origin","main"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  subprocess.run(["git","-C",W,"push","-u","origin","main"],capture_output=True,text=True,timeout=25)
  gh="Pushed to GitHub & Pages" if r.returncode==0 else "Check Repo/Token"
 gg="Pending URL"
 if c["GAS_WEBHOOK_URL"].startswith("https://"):
  try: gg=urllib.request.urlopen(urllib.request.Request(c["GAS_WEBHOOK_URL"],data=out.encode(),headers={"Content-Type":"application/json"}),timeout=20).read().decode()
  except Exception as e: gg=str(e)
 res=f"SYNC OK | {t.strftime('%H:%M:%S')} ICT | {p['tsc_o1']} | SHA256:{sha[:12]} | GH:{gh} | Google:{gg}"
 print(res);return res

def daemon():
 c=env();hr=-1;cnt=0
 while True:
  u=datetime.datetime.now(datetime.timezone.utc);t=u.astimezone(datetime.timezone(datetime.timedelta(hours=7)));ms=int(u.timestamp()*1000);cnt+=1
  p=proof(ms,cnt,c["SALT"]);p.update({"t1_ict_ms":t.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3]+"+07:00","t2_utc_ms":u.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3]+"Z","epoch_ms":ms,"pulse":cnt})
  tmp=S+".tmp";open(tmp,"w").write(json.dumps(p));os.replace(tmp,S)
  if t.minute==0 and t.hour!=hr: hr=t.hour;threading.Thread(target=sync,args=(f"Hourly Auto Sync ({ms})",),daemon=True).start()
  time.sleep(0.05)

class H(http.server.SimpleHTTPRequestHandler):
 def __init__(self,*a,**k): super().__init__(*a,directory=W,**k)
 def log_message(self,f,*a): pass
 def do_GET(self):
  if self.path=="/api/ai_memory":
   self.send_response(200);self.send_header("Content-Type","text/plain; charset=utf-8");self.end_headers()
   self.wfile.write((open(M,encoding="utf-8").read() if os.path.exists(M) else "Ready").encode())
  else: super().do_GET()
 def do_POST(self):
  if self.path=="/api/sync":
   b=json.loads(self.rfile.read(int(self.headers.get("Content-Length",0))).decode() or "{}")
   out=sync(b.get("note","Web & AI Sync"))
   self.send_response(200);self.send_header("Content-Type","application/json; charset=utf-8");self.end_headers()
   self.wfile.write(json.dumps({"output":out},ensure_ascii=False).encode())

if __name__=="__main__":
 m=sys.argv[1] if len(sys.argv)>1 else "sync"
 if m=="all":
  threading.Thread(target=daemon,daemon=True).start()
  socketserver.TCPServer.allow_reuse_address=True
  with socketserver.TCPServer(("127.0.0.1",8090),H) as srv: srv.serve_forever()
 else: sync(" ".join(sys.argv[2:]) if len(sys.argv)>2 else "Manual Command Sync")
