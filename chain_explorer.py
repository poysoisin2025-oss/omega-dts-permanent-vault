import sys, json, urllib.request, datetime

DEFAULT_WALLET = "0x71C80812F9827B75775C59F7C43C65B8881A2D23"
BASE_USDC = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"
RPCS = {
    "base": ("Base Mainnet (Chain ID 8453)", "https://base.org"),
    "eth": ("Ethereum Mainnet (Chain ID 1)", "https://base.org")
}

def rpc_call(url, method, params):
    payload = json.dumps({"jsonrpc": "2.0", "method": method, "params": params, "id": 1}).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json", "User-Agent": "OmegaDTS-Explorer/2.0"})
    with urllib.request.urlopen(req, timeout=12) as resp:
        return json.loads(resp.read().decode("utf-8")).get("result")

def explore_chains(target_addr=DEFAULT_WALLET):
    now_ict = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=7))).isoformat()
    clean_addr = target_addr.lower().replace("0x", "").zfill(64)
    report = {
        "timestamp_ict": now_ict,
        "privacy": "READ-ONLY PUBLIC RPC (NO PRIVATE KEY)",
        "query_address": target_addr,
        "networks": {}
    }
    for key, (name, url) in RPCS.items():
        try:
            blk_hex = rpc_call(url, "eth_blockNumber", [])
            blk_num = int(blk_hex, 16) if blk_hex else 0
            bal_hex = rpc_call(url, "eth_getBalance", [target_addr, "latest"])
            bal_eth = round(int(bal_hex, 16) / 1e18, 6) if bal_hex else 0.0
            tx_hex = rpc_call(url, "eth_getTransactionCount", [target_addr, "latest"])
            tx_cnt = int(tx_hex, 16) if tx_hex else 0
            code_hex = rpc_call(url, "eth_getCode", [target_addr, "latest"])
            addr_type = "Smart Contract" if (code_hex and code_hex != "0x") else "EOA Wallet"

            net_info = {
                "name": name,
                "address_type": addr_type,
                "latest_block": blk_num,
                "balance_native_eth": bal_eth,
                "tx_count": tx_cnt,
                "status": "ONLINE"
            }

            if key == "base":
                usdc_data = "0x70a08231" + clean_addr
                usdc_hex = rpc_call(url, "eth_call", [{"to": BASE_USDC, "data": usdc_data}, "latest"])
                usdc_bal = round(int(usdc_hex, 16) / 1e6, 6) if (usdc_hex and usdc_hex != "0x") else 0.0
                net_info["usdc_balance"] = usdc_bal
                net_info["usdc_contract"] = BASE_USDC

            report["networks"][key] = net_info
        except Exception as e:
            report["networks"][key] = {"name": name, "status": f"ERROR: {e}"}
    return report

if __name__ == "__main__":
    addr = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_WALLET
    print(json.dumps(explore_chains(addr), ensure_ascii=False, indent=2))
