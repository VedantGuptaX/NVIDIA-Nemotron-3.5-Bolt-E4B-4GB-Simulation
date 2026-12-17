#!/usr/bin/env bash
# Build localhost:5001/bolt-triton without unpacking the 28 GB NVIDIA base on the host.
set -euo pipefail
export PATH=$HOME/.local/bin:$PATH
cd "$(dirname "$0")/triton"
BASE=${BASE:-nvcr.io/nvidia/tritonserver:26.11-vllm-python-py3}
TAG=${TAG:-localhost:5001/bolt-triton:26.11-b11459}
OUT=$(mktemp -d)
echo "[1/3] compiling llama.cpp + packaging layer"
docker build --target layer --output type=tar,dest="$OUT/layer.tar" .
echo "[2/3] appending layer onto $BASE (registry-side)"
crane append --insecure -b "$BASE" -f "$OUT/layer.tar" -t "$TAG"
rm -rf "$OUT"
echo "[3/3] digest:"
crane digest --insecure "$TAG" | tee ../../signing/last-digest.txt
