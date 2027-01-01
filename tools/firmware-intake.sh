#!/usr/bin/env bash
set -Eeuo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
if [[ $# -ne 3 ]]; then
  echo "Usage: $0 <iOS-9.3.6-n94ap-base.ipsw> <iOS-10-donor.ipsw> <output-directory>" >&2
  exit 64
fi

BASE_IPSW="$1"
DONOR_IPSW="$2"
OUTPUT_DIR="$3"

for input in "$BASE_IPSW" "$DONOR_IPSW"; do
  if [[ ! -f "$input" ]]; then
    echo "Input not found: $input" >&2
    exit 66
  fi
done

if ! command -v ipsw >/dev/null 2>&1; then
  echo "Missing required tool: ipsw (blacktop/ipsw)." >&2
  echo "Install the current release using the upstream instructions: https://github.com/blacktop/ipsw" >&2
  exit 69
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "Missing required tool: python3" >&2
  exit 69
fi

mkdir -p "$OUTPUT_DIR/base" "$OUTPUT_DIR/donor"
OUTPUT_DIR="$(cd "$OUTPUT_DIR" && pwd)"

echo "[1/3] Auditing IPSW manifests (read-only)..."
python3 "$ROOT/tools/ipsw_audit.py" \
  --base "$BASE_IPSW" \
  --donor "$DONOR_IPSW" \
  --json > "$OUTPUT_DIR/ipsw-audit.json"

echo "[2/3] Recording tool and firmware information..."
ipsw version > "$OUTPUT_DIR/ipsw-version.txt" 2>&1 || true
ipsw info "$BASE_IPSW" > "$OUTPUT_DIR/base-info.txt" 2>&1
ipsw info "$DONOR_IPSW" > "$OUTPUT_DIR/donor-info.txt" 2>&1

echo "[3/3] Extracting research artifacts (original IPSWs remain unchanged)..."
ipsw extract --kernel --dtree --iboot --dyld --sys-ver --lookup \
  --output "$OUTPUT_DIR/base" "$BASE_IPSW" \
  2>&1 | tee "$OUTPUT_DIR/base-extract.log"

ipsw extract --kernel --dtree --iboot --dyld --sys-ver --lookup \
  --output "$OUTPUT_DIR/donor" "$DONOR_IPSW" \
  2>&1 | tee "$OUTPUT_DIR/donor-extract.log"

cat <<EOF
Research extraction completed.

Audit:       $OUTPUT_DIR/ipsw-audit.json
Base info:   $OUTPUT_DIR/base-info.txt
Donor info:  $OUTPUT_DIR/donor-info.txt
Base output: $OUTPUT_DIR/base
Donor output:$OUTPUT_DIR/donor

This is not a patched IPSW. No restore image was assembled and nothing was flashed.
Review the extracted artifact names and hashes before the next compatibility stage.
EOF
