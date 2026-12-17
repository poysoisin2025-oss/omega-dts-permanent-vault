import os, json, hashlib
from datetime import datetime, timezone

sync_dir = os.path.expanduser("~/storage/downloads/NT2026_MASTER_SYNC")
files = ["PythonuimCoin.sol", "PythonuimTokenFactory.sol", "OmegaDTSMerkleVerifier.sol", "Akw13PartnerDistributor.sol", "PYTHONUIM_L2_Live_State.json", "NT2026_AI_Master_Context.md"]

checksums = {}
for fn in files:
    fp = os.path.join(sync_dir, fn)
    if os.path.exists(fp):
        data = open(fp, "rb").read()
        checksums[fn] = {"sha256": hashlib.sha256(data).hexdigest(), "sha512": hashlib.sha512(data).hexdigest(), "bytes": len(data)}

now_utc = datetime.now(timezone.utc)
owner_name = "นายนพดล ทองเรือง (Nopphadon Thongrueang)"
wallet = "0x71C80812F9827B75775C59F7C43C65B8881A2D23"
portal = "https://github.io"
iso_t = now_utc.isoformat()
ms_t = int(now_utc.timestamp() * 1000)

cert = {
    "certificate_title": "NT-2026 & PYTHONUIM L2 OFFICIAL ARCHITECTURE & IP SEAL",
    "copyright_notice": "Copyright © 2026 Nopphadon Thongrueang (นายนพดล ทองเรือง). All Rights Reserved.",
    "legal_protection": "Berne Convention International Copyright | DIP Ref: NPD-913-SHA256-20261016",
    "owner_anchor": {"name": owner_name, "email": "poysoisin2025@gmail.com", "evm_wallet": wallet, "portal_url": portal},
    "timestamps": {"issued_utc": iso_t, "unix_epoch_ms": ms_t},
    "architecture_summary": {
        "l1_anchor": "Bitcoin Mainnet OTS (Blocks #976711, #977205, #977206 + Weekly Auto-Anchor)",
        "l2_network": "PYTHONUIM L2 (Zero-Holding State | TSC O(1) + Merkle Proof O(log n))",
        "native_coin": "PYTHONUIM COIN (PNC) — 1,000,000,000 PNC",
        "sub_tokens": ["TS10-ODTS (100,000,000)", "AKW13-NT26 (500,000,000)"]
    },
    "verified_file_checksums": checksums
}

raw_json = json.dumps(cert, indent=2, ensure_ascii=False)
m_sha256 = hashlib.sha256(raw_json.encode()).hexdigest()
cert["certificate_master_sha256"] = m_sha256

json.dump(cert, open(os.path.join(sync_dir, "NT2026_Official_Architecture_Seal.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)

md_lines = [
    "# ใบรับรองสถาปัตยกรรมและลิขสิทธิ์ซอฟต์แวร์ (NT-2026 & PYTHONUIM L2)",
    f"- **ผู้สร้างและเจ้าของลิขสิทธิ์:** {owner_name}",
    "- **ประกาศลิขสิทธิ์:** Copyright © 2026 Nopphadon Thongrueang. All Rights Reserved.",
    f"- **เวลาออกใบรับรอง (UTC):** `{iso_t}` (`{ms_t}` ms)",
    f"- **กระเป๋าหลักเจ้าของสิทธิ์:** `{wallet}`",
    f"- **Master Certificate SHA-256:** `0x{m_sha256}`",
    "\n## รายการลายนิ้วมือดิจิทัลของซอร์สโค้ด (Verified Checksums)"
]
for k, v in checksums.items():
    b_sz, h256 = v["bytes"], v["sha256"]
    md_lines.append(f"- **{k}** ({b_sz} bytes)\n  - SHA-256: `{h256}`")

open(os.path.join(sync_dir, "NT2026_Official_Architecture_Seal.md"), "w", encoding="utf-8").write("\n".join(md_lines) + "\n")
