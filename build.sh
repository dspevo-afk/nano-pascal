#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export PATH="${CUDA_HOME:-/usr/local/cuda}/bin:$PATH"
cmake -S engine/src/nemochonk -B build -DNEMOCHONK_VERSION=0.1.84 -DCMAKE_BUILD_TYPE=Release -DCMAKE_CUDA_ARCHITECTURES=60
cmake --build build --parallel "${JOBS:-6}"
