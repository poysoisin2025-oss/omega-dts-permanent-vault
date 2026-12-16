#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import time
import math
import hmac
import shutil
import hashlib
import subprocess
import json
from pathlib import Path
from datetime import datetime, timezone, timedelta


class OmegaDTSEngine:
    def __init__(self, author: str, target_dir: Path, secret_key: bytes = None):
        self.author = author
        self.target_dir = Path(target_dir).resolve()
        self.secret_key = secret_key or b"OMEGA_DTS_2026_PERMANENT_INTEGRITY_KEY"
        self.records = []
        self.merkle_layers = []

    def get_dual_timestamp(self) -> dict:
        utc_now = datetime.now(timezone.utc)
        ict_now = utc_now.astimezone(timezone(timedelta(hours=7)))
        return {
            "unix_epoch": int(utc_now.timestamp()),
            "utc_iso": utc_now.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "bangkok_iso": ict_now.isoformat(timespec="seconds"),
        }

    def hash_file_sha256(self, filepath: Path) -> str:
        sha256 = hashlib.sha256()
        with open(filepath, "rb") as f:
            while chunk := f.read(65536):
                sha256.update(chunk)
        return sha256.hexdigest()

    def scan_directory_recursive(self, ignore_files: set = None) -> list:
        if ignore_files is None:
            ignore_files = {
                "OMEGA_DTS_CERTIFICATE.json",
                "OMEGA_DTS_CERTIFICATE.json.ots",
                "cron_audit.log",
                ".DS_Store"
            }

        self.records = []
        collected_paths = []

        for root, dirs, files in os.walk(self.target_dir):
            dirs[:] = [d for d in dirs if not d.startswith(".")]
            for fname in files:
                if fname.startswith(".") or fname in ignore_files or fname.endswith(".ots"):
                    continue
                full_path = Path(root) / fname
                rel_path = full_path.relative_to(self.target_dir).as_posix()
                collected_paths.append((rel_path, full_path))

        collected_paths.sort(key=lambda x: x[0])

        for idx, (rel_path, full_path) in enumerate(collected_paths):
            file_hash = self.hash_file_sha256(full_path)
            stat = full_path.stat()
            self.records.append({
                "index": idx,
                "relative_path": rel_path,
                "filename": full_path.name,
                "size_bytes": stat.st_size,
                "sha256": file_hash
            })

        return self.records

    def generate_tsc_o1(self, merkle_root: str, timestamps: dict) -> dict:
        """
        TSC (Time-Stamp Certificate) ความซับซ้อนเชิงเวลาคงที่ O(1):
        ผนึกค่า Merkle Root เพียงค่าเดียวเข้ากับเวลาสากล (UTC) ด้วย HMAC-SHA512
        ใช้เวลาประมวลผลเท่าเดิมเสมอ ไม่ว่าจำนวนไฟล์ทั้งหมด (n) จะเพิ่มขึ้นกี่ล้านไฟล์
        """
        start_ns = time.perf_counter_ns()
        payload = f"{self.author}|{merkle_root}|{timestamps['unix_epoch']}|{timestamps['utc_iso']}".encode("utf-8")
        tsc_signature = hmac.new(self.secret_key, payload, hashlib.sha512).hexdigest()
        tsc_id = hashlib.sha256(tsc_signature.encode("utf-8")).hexdigest()[:24].upper()
        elapsed_ns = time.perf_counter_ns() - start_ns

        return {
            "tsc_id": f"TSC-{tsc_id}",
            "complexity": "O(1) Constant Time",
            "bound_merkle_root": merkle_root,
            "unix_epoch": timestamps["unix_epoch"],
            "utc_iso": timestamps["utc_iso"],
            "hmac_sha512_seal": tsc_signature,
            "execution_time_ns": elapsed_ns
        }

    def verify_tsc_o1(self, tsc_data: dict, author: str, merkle_root: str) -> bool:
        """ตรวจสอบความถูกต้องของ TSC ในเวลาคงที่ O(1)"""
        payload = f"{author}|{merkle_root}|{tsc_data['unix_epoch']}|{tsc_data['utc_iso']}".encode("utf-8")
        expected_sig = hmac.new(self.secret_key, payload, hashlib.sha512).hexdigest()
        return hmac.compare_digest(expected_sig, tsc_data["hmac_sha512_seal"])

    def build_merkle_tree(self) -> str:
        """สร้างโครงสร้างต้นไม้แฮช (Merkle Tree) และคืนค่า Merkle Root"""
        self.merkle_layers = []
        if not self.records:
            return ""

        current_layer = [item["sha256"] for item in self.records]
        self.merkle_layers.append(current_layer)

        while len(current_layer) > 1:
            if len(current_layer) % 2 == 1:
                current_layer = current_layer + [current_layer[-1]]

            next_layer = []
            for i in range(0, len(current_layer), 2):
                combined = (current_layer[i] + current_layer[i + 1]).encode("utf-8")
                next_layer.append(hashlib.sha256(combined).hexdigest())

            self.merkle_layers.append(next_layer)
            current_layer = next_layer

        return current_layer[0]

    def generate_merkle_proof(self, leaf_index: int) -> list:
        """สร้างเส้นทางคู่ขนานสำหรับพิสูจน์ไฟล์เดี่ยวในระดับ O(log n)"""
        if not self.merkle_layers or leaf_index < 0 or leaf_index >= len(self.records):
            return []

        proof = []
        idx = leaf_index

        for layer in self.merkle_layers[:-1]:
            working_layer = list(layer)
            if len(working_layer) % 2 == 1:
                working_layer.append(working_layer[-1])

            if idx % 2 == 0:
                sibling_idx, position = idx + 1, "right"
            else:
                sibling_idx, position = idx - 1, "left"

            proof.append({"position": position, "hash": working_layer[sibling_idx]})
            idx //= 2

        return proof

    @staticmethod
    def verify_merkle_proof(target_hash: str, proof: list, expected_root: str) -> tuple:
        """
        ประสิทธิภาพในการพิสูจน์ O(log n):
        คำนวณแฮชย้อนกลับเฉพาะกิ่งที่เกี่ยวข้องตามความสูงต้นไม้ log2(n) ขั้นตอน
        โดยไม่ต้องอ่านหรือคำนวณไฟล์อื่นอีก n - 1 ไฟล์
        """
        start_ns = time.perf_counter_ns()
        current_hash = target_hash
        steps_executed = 0

        for step in proof:
            sibling_hash = step["hash"]
            combined = (
                current_hash + sibling_hash if step["position"] == "right" else sibling_hash + current_hash
            ).encode("utf-8")
            current_hash = hashlib.sha256(combined).hexdigest()
            steps_executed += 1

        elapsed_ns = time.perf_counter_ns() - start_ns
        return (current_hash == expected_root, steps_executed, elapsed_ns)

    def trigger_opentimestamps(self, cert_path: Path):
        """ประทับเวลาและอัปเกรดหลักฐานบล็อก Bitcoin (.ots) อัตโนมัติ"""
        ots_bin = shutil.which("ots")
        if not ots_bin:
            return

        ots_file = Path(f"{cert_path}.ots")
        try:
            if ots_file.exists():
                subprocess.run([ots_bin, "upgrade", str(ots_file)], check=False)
            subprocess.run([ots_bin, "stamp", str(cert_path)], check=True)
            print(f"✅ ประทับเวลา Bitcoin OTS สำเร็จ: {ots_file.name}")
        except Exception as e:
            print(f"⚠️ แจ้งเตือน OpenTimestamps: {e}")

    def run_all_automated(self, output_filename: str = "OMEGA_DTS_CERTIFICATE.json", enable_ots: bool = True) -> dict:
        ignore_set = {output_filename, f"{output_filename}.ots", "cron_audit.log", ".DS_Store"}
        files_found = self.scan_directory_recursive(ignore_files=ignore_set)

        if not files_found:
            sample_file = self.target_dir / "00_master_baseline_2026.txt"
            sample_file.write_text(
                f"Omega-DTS 24/7 Cloud Permanent Baseline\nAuthor: {self.author}\n",
                encoding="utf-8"
            )
            files_found = self.scan_directory_recursive(ignore_files=ignore_set)

        merkle_root = self.build_merkle_tree()
        timestamps = self.get_dual_timestamp()
        tsc_seal = self.generate_tsc_o1(merkle_root, timestamps)
        tsc_valid = self.verify_tsc_o1(tsc_seal, self.author, merkle_root)

        n_files = len(files_found)
        theoretical_log2 = math.ceil(math.log2(n_files)) if n_files > 1 else 0
        verified_files = []
        total_proof_ns = 0

        for record in files_found:
            proof = self.generate_merkle_proof(record["index"])
            is_valid, steps, proof_ns = self.verify_merkle_proof(record["sha256"], proof, merkle_root)
            total_proof_ns += proof_ns
            verified_files.append({
                "index": record["index"],
                "relative_path": record["relative_path"],
                "size_bytes": record["size_bytes"],
                "sha256": record["sha256"],
                "proof_steps_log_n": steps,
                "proof_verify_ns": proof_ns,
                "merkle_proof": proof,
                "self_verified": is_valid
            })

        certificate = {
            "engine": "Omega-DTS 24/7 Cloud Permanent Engine (TSC O(1) + Merkle Proof O(log n))",
            "author": self.author,
            "environment": "GitHub Actions Cloud Server" if os.environ.get("GITHUB_ACTIONS") else "Local / Termux",
            "timestamps": timestamps,
            "architecture_efficiency": {
                "total_files_n": n_files,
                "tree_height_log2_n": theoretical_log2,
                "tsc_sealing_complexity": "O(1)",
                "tsc_generation_ns": tsc_seal["execution_time_ns"],
                "tsc_verified": tsc_valid,
                "merkle_proof_complexity": "O(log n)",
                "avg_proof_verify_ns": round(total_proof_ns / n_files, 2) if n_files else 0,
                "efficiency_gain_ratio": f"{n_files} : {max(theoretical_log2, 1)} (Linear vs Logarithmic)"
            },
            "tsc_certificate_o1": tsc_seal,
            "merkle_root": merkle_root,
            "files": verified_files
        }

        output_path = self.target_dir / output_filename
        with open(output_path, "w", encoding="utf-8") as out_file:
            json.dump(certificate, out_file, ensure_ascii=False, indent=4)

        print(f"✅ สำเร็จ: {n_files} ไฟล์ | TSC O(1) ID: {tsc_seal['tsc_id']} | Merkle Root: {merkle_root}")

        if enable_ots:
            self.trigger_opentimestamps(output_path)

        return certificate


if __name__ == "__main__":
    work_dir = Path(".").resolve()
    engine = OmegaDTSEngine(
        author="Nopphadon Thongrueang (นายนพดล ทองเรือง)",
        target_dir=work_dir
    )
    engine.run_all_automated(enable_ots=True)
