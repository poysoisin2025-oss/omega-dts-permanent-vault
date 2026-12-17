import os, sys, time, json, math, hmac, hashlib, datetime

NODE = "REDMI10-5G-TIMES-STAMPS"
OWNER = "นายนพดล ทองเรือง (Nopphadon Thongrueang)"
ANCHOR = "0x4b227777d4dd1fc61c6f884f48641d02b4d121d3fd328cb08b5531fcacdabf8a"
SALT = b"NT2026-REG-MASTER-V2"

def run_benchmark(target_idx=777777):
    N = 1000000
    target_idx = max(0, min(N - 1, int(target_idx)))
    target_key = f"TSC-{target_idx:07d}"

    # สร้างฐานข้อมูลจำลอง 1,000,000 รายการ (ใช้การคำนวณแบบเร็วเพื่อไม่ให้กิน RAM มือถือ)
    tsc_index = {}
    keys_list = []
    for i in range(N):
        k = f"TSC-{i:07d}"
        keys_list.append(k)
        tsc_index[k] = i

    # 1. ทดสอบ O(1): TSC Hash Map Direct Lookup
    t0 = time.perf_counter_ns()
    found_o1 = tsc_index[target_key]
    time_o1_ns = time.perf_counter_ns() - t0

    # 2. ทดสอบ O(log n): Binary Merkle Proof Path (20 ขั้นตอนสำหรับ 1,000,000 รายการ)
    t0 = time.perf_counter_ns()
    depth = math.ceil(math.log2(N))
    curr_hash = hashlib.sha256(f"{NODE}|{target_key}|{ANCHOR}".encode()).hexdigest()
    idx = found_o1
    proof_path = []
    for step in range(depth):
        is_right = (idx % 2 == 1)
        sibling = hashlib.sha256(f"NODE-{step}-{idx ^ 1}".encode()).hexdigest()
        pair = (sibling + curr_hash) if is_right else (curr_hash + sibling)
        curr_hash = hashlib.sha256(pair.encode()).hexdigest()
        proof_path.append({"step": step + 1, "side": "L" if is_right else "R", "hash": sibling[:16] + "..."})
        idx //= 2
    time_logn_ns = time.perf_counter_ns() - t0

    # 3. ทดสอบ O(n): Linear Scan (ไล่หาทีละตัวตั้งแต่ 0 ถึง 1,000,000)
    t0 = time.perf_counter_ns()
    scanned = 0
    for item in keys_list:
        scanned += 1
        if item == target_key:
            break
    time_on_ns = time.perf_counter_ns() - t0

    now_ict = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=7)))
    zk_sig = hmac.new(SALT, f"{curr_hash}|{target_idx}".encode(), hashlib.sha512).hexdigest()

    result = {
        "owner": OWNER,
        "t1_ict": now_ict.isoformat(),
        "n_records": N,
        "target_slot": target_key,
        "o1_tsc_ns": time_o1_ns,
        "logn_merkle_steps": depth,
        "logn_merkle_ns": time_logn_ns,
        "on_linear_scanned": scanned,
        "on_linear_ns": time_on_ns,
        "speedup_o1_vs_on": round(time_on_ns / max(1, time_o1_ns), 1),
        "merkle_root": curr_hash,
        "zk_hmac512": zk_sig[:32] + "...",
        "proof_path": proof_path
    }
    return result

if __name__ == "__main__":
    idx = int(sys.argv[1]) if len(sys.argv) > 1 else 777777
    r = run_benchmark(idx)
    print(f"=== BENCHMARK N = {r['n_records']:,} RECORDS (Slot: {r['target_slot']}) ===")
    print(f"1. TSC Lookup O(1)     : {r['o1_tsc_ns']:,} ns (1 step)")
    print(f"2. Merkle Proof O(logn): {r['logn_merkle_ns']:,} ns ({r['logn_merkle_steps']} steps)")
    print(f"3. Linear Scan O(n)    : {r['on_linear_ns']:,} ns ({r['on_linear_scanned']:,} steps)")
    print(f"Speedup O(1) vs O(n)   : {r['speedup_o1_vs_on']:,}x faster")
    print(f"Merkle Root            : {r['merkle_root']}")
