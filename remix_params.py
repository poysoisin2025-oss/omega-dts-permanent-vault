import os, sys, json

DL_DIR = os.path.expanduser("~/storage/downloads/NT2026_MASTER_SYNC")
default_file = os.path.join(DL_DIR, "Benchmark_1M_TSC-0777777.json")
target_file = sys.argv[1] if len(sys.argv) > 1 else default_file

if not os.path.exists(target_file):
    print("Error: File not found ->", target_file)
    sys.exit(1)

data = json.load(open(target_file, encoding="utf-8"))
leaf_0x = "0x" + data["leaf_hash"]
root_0x = "0x" + data["merkle_root"]
siblings_0x = ["0x" + step["sibling_hash"] for step in data["proof_path"]]
is_left_arr = [True if step["side"] == "L" else False for step in data["proof_path"]]

remix_export = {
    "contract": "OmegaDTSMerkleVerifier.sol",
    "network": "Base Mainnet (Chain ID 8453)",
    "tsc_slot": data["target_slot"],
    "1_leafHash": leaf_0x,
    "2_expectedRoot": root_0x,
    "3_siblings": json.dumps(siblings_0x),
    "4_isLeftSibling": json.dumps(is_left_arr).lower()
}

out_json = os.path.join(DL_DIR, f"Remix_Params_{data['target_slot']}.json")
open(out_json, "w", encoding="utf-8").write(json.dumps(remix_export, indent=2))

print("==========================================================")
print("🚀 REMIX IDE PARAMETERS READY (BASE MAINNET CHAIN ID 8453)")
print("==========================================================")
print("1. leafHash (bytes32):")
print(leaf_0x)
print("\n2. expectedRoot (bytes32):")
print(root_0x)
print("\n3. siblings (bytes32[]):")
print(json.dumps(siblings_0x))
print("\n4. isLeftSibling (bool[]):")
print(json.dumps(is_left_arr).lower())
print("\nSaved Remix JSON ->", out_json)
print("==========================================================")
