import os, sys, time, json, math, hmac, hashlib, datetime, urllib.request, urllib.parse, subprocess

WEB_DIR = os.path.expanduser("~/nt2026_web")
SYNC_DIR = os.path.expanduser("~/storage/downloads/NT2026_MASTER_SYNC")
ENV_FILE = os.path.join(WEB_DIR, ".env")
STATE_FILE = os.path.join(WEB_DIR, "live_ms_pulse.json")
REG_FILE = os.path.join(WEB_DIR, "NT2026_Clean_Chronological_Registry.json")
MERKLE_ROOT = "0x4b227777d4dd1fc61c6f884f48641d02b4d121d3fd328cb08b5531fcacdabf8a"

def load_env():
    env = {"GAS_WEBHOOK_URL": "", "OWNER_EMAIL": "poysoisin2025@gmail.com", "TG_BOT_TOKEN": "", "TG_CHAT_ID": "", "GITHUB_REPO_DIR": WEB_DIR, "GITHUB_BRANCH": "main", "ZK_SECRET_SALT": "NT2026-REG-MASTER-V2"}
    if os.path.exists(ENV_FILE):
        with open(ENV_FILE, "r", encoding="utf-8") as f:
            for line in f:
                if "=" in line and not line.startswith("#"):
                    k, v = line.strip().split("=", 1)
                    env[k] = v.strip('"').strip("'")
    with open(ENV_FILE, "w", encoding="utf-8") as f:
        for k, v in env.items():
            f.write(f'{k}="{v}"\n')
    return env

def compute_proof(epoch_ms, pulse_id, salt):
    tsc_slot = f"TSC-O1-{epoch_ms % 1000000007:09d}"
    raw = f"REDMI10-5G|{tsc_slot}|{epoch_ms}|{pulse_id}|{MERKLE_ROOT}".encode("utf-8")
    leaf = hashlib.sha256(raw).hexdigest()
    zk = hmac.new(salt.encode("utf-8"), raw, hashlib.sha512).hexdigest()
    depth = max(1, math.ceil(math.log2(max(2, pulse_id))))
    return {"tsc_o1": tsc_slot, "merkle_log_n": f"O(log2({max(2, pulse_id)})) = {depth} steps", "merkle_root": MERKLE_ROOT, "live_sha256": leaf, "zk_hmac_sha512": zk}

def run_sync(note="Master Sync"):
    env = load_env()
    now_utc = datetime.datetime.now(datetime.timezone.utc)
    now_ict = now_utc.astimezone(datetime.timezone(datetime.timedelta(hours=7)))
    epoch_ms = int(now_utc.timestamp() * 1000)
    unix_ts = int(now_utc.timestamp())

    reg = json.load(open(REG_FILE, "r", encoding="utf-8")) if os.path.exists(REG_FILE) else {"registry_id": "NT2026-REG-MASTER-V2", "owner": "นายนพดล ทองเรือง (Nopphadon Thongrueang)", "email": env["OWNER_EMAIL"], "sync_history": []}
    idx = len(reg.get("sync_history", [])) + 1
    proof = compute_proof(epoch_ms, idx, env["ZK_SECRET_SALT"])
    reg.setdefault("sync_history", []).append({"index": idx, "ict": now_ict.isoformat(), "utc": now_utc.isoformat(), "epoch_ms": epoch_ms, "note": note, "proof": proof})
    reg["last_synced_ict"] = now_ict.isoformat()

    raw_bytes = json.dumps({k: v for k, v in reg.items() if k != "integrity_seals"}, ensure_ascii=False, indent=2).encode("utf-8")
    sha256_seal = hashlib.sha256(raw_bytes).hexdigest()
    reg["integrity_seals"] = {"sha256": sha256_seal, "epoch_ms": epoch_ms}

    final_str = json.dumps(reg, ensure_ascii=False, indent=2)
    open(REG_FILE, "w", encoding="utf-8").write(final_str)
    open(os.path.join(SYNC_DIR, "NT2026_Master_Sync_Latest.json"), "w", encoding="utf-8").write(final_str)

    gh_status = "Skipped"
    if os.path.isdir(os.path.join(WEB_DIR, ".git")):
        subprocess.run(["git", "-C", WEB_DIR, "add", "index.html", ".nojekyll", "NT2026_Clean_Chronological_Registry.json"], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["git", "-C", WEB_DIR, "commit", "-m", f"Sync {unix_ts}"], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        p = subprocess.run(["git", "-C", WEB_DIR, "push", "origin", env["GITHUB_BRANCH"]], capture_output=True, text=True, timeout=20)
        gh_status = "Pushed" if p.returncode == 0 else "Check Remote"

    google_status = "Skipped"
    if env["GAS_WEBHOOK_URL"].startswith("https://"):
        try:
            req = urllib.request.Request(env["GAS_WEBHOOK_URL"], data=final_str.encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
            google_status = urllib.request.urlopen(req, timeout=20).read().decode("utf-8")
        except Exception as e:
            google_status = str(e)

    print(f"SYNC OK | {now_ict.strftime('%H:%M:%S')} ICT | TSC: {proof['tsc_o1']} | SHA256: {sha256_seal[:16]}... | GH: {gh_status} | Google: {google_status}")

def run_daemon():
    env = load_env()
    last_hr, count = -1, 0
    while True:
        now_utc = datetime.datetime.now(datetime.timezone.utc)
        now_ict = now_utc.astimezone(datetime.timezone(datetime.timedelta(hours=7)))
        epoch_ms = int(now_utc.timestamp() * 1000)
        count += 1
        p = compute_proof(epoch_ms, count, env["ZK_SECRET_SALT"])
        p.update({"t1_ict_ms": now_ict.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "+07:00", "t2_utc_ms": now_utc.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z", "epoch_ms": epoch_ms, "pulse_counter": count})
        tmp = STATE_FILE + ".tmp"
        open(tmp, "w", encoding="utf-8").write(json.dumps(p))
        os.replace(tmp, STATE_FILE)
        if now_ict.minute == 0 and now_ict.hour != last_hr:
            last_hr = now_ict.hour
            subprocess.Popen(["python3", os.path.abspath(__file__), "sync", f"Hourly ({epoch_ms})"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(0.05)

if __name__ == "__main__":
    run_daemon() if (len(sys.argv) > 1 and sys.argv[1] == "daemon") else run_sync(" ".join(sys.argv[2:]) if len(sys.argv) > 2 else "Manual Sync")
