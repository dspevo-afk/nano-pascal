#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export NC_PARK_PROMPT=1
export STRATA_NC_MOE_HGEMM_MIN=8
export STRATA_NC_TRUNK_Q8_PROTECT_EDGES=2
export STRATA_NC_CPU_Q8=0
export STRATA_NC_HGEMM_SM60=1
export STRATA_NC_PIN_HOST_ARENA=1
export STRATA_NC_OUTPUT_Q8=1
export NC_TILE=1280
export STRATA_NC_TRUNK_Q8=3
export STRATA_NC_TRUNK_Q4=2
export STRATA_NC_ROUTER_F16=1
export NC_DIRECT=1
export NC_SLICE=16384
export STRATA_NC_BF16_AS_F16=1
export NC_PIPE=1
export NC_SHORT_PIPE=1
export NC_SUB_CHUNK=640
export STRATA_NC_TRUNK_Q4_PROTECT_EDGES=2
export NC_LANES=4
export NC_FLOW=1
export NC_ORDERED=1
export NC_INDEX_MIRROR=1
export NC_BALANCE=1
export STRATA_NC_Q8_W8A16=1
export STRATA_NC_DRAFT_VOCAB="$PWD/draft-65536.bin"
if [[ ${1:-} == --unit ]]; then
    export STRATA_NC_MOE_HGEMM_MIN=1
    exec build/nc_unit_test
fi
dir=${MODEL_DIR:-"$PWD/models"}
model="$dir/NemoChonk-Nano-95B-A7B-Preview-UD-Q4_K_XL-00001-of-00002.gguf"
mtp="$dir/mtp-NemoChonk-Nano-95B-A7B-Preview-Q8_0.gguf"
for f in "$model" "${model/00001-of/00002-of}" "$mtp" "$STRATA_NC_DRAFT_VOCAB" build/strata-nemochonk; do
    [[ -s "$f" ]] || { echo "Missing $f" >&2; exit 1; }
done
depth=${DEPTH:-1}
[[ "$depth" == 1 || "$depth" == 2 ]] || exit 2
exec build/strata-nemochonk --model "$model" --mtp-dir "$mtp" --mtp 1 --mtp-depth "$depth" --gpus 4 --ctx 1048576 --elastic 0 --promote 0 --expert-profile off --chunk 1280 --conversation-cache-mib "${CACHE_MIB:-81920}" --conversation-cache-slots 256 --conversation-cache-min-tokens 256 --cpu-threads 2 --lookup 0 --port 8311 --host 127.0.0.1 --temp 1 --min-p 0.005 --top-p 1
