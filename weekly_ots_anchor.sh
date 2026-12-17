#!/data/data/com.termux/files/usr/bin/bash
TARGET_DIR=~/storage/downloads/NT2026_MASTER_SYNC
OTS_DIR="$TARGET_DIR/OTS_Weekly_Proofs"
mkdir -p "$OTS_DIR"

STAMP_FILE="$OTS_DIR/NT2026_L1_Anchor_$(date +%Y%m%d).json"
cp "$TARGET_DIR/NT2026_Master_Latest.json" "$STAMP_FILE" 2>/dev/null || date -u > "$STAMP_FILE"

ots stamp "$STAMP_FILE"
sleep 300
ots upgrade "$STAMP_FILE.ots" 2>/dev/null
