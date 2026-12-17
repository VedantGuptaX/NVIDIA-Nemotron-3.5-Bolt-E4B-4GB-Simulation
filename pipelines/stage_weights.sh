#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
EP=${S3_ENDPOINT:-http://localhost:18333}
P=nemotron-3.5-bolt-e4b-4gb/f42033d1f1cbbb6c01610ee05d33644e7a611f49
common='"bucket":"models","endpoint":"'$EP'","key":"labadmin","secret":"lab-secret-key-123"'
.venv/bin/python -I pipelines/hf_to_s3.py '{"repo":"nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-4GB","rev":"f42033d1f1cbbb6c01610ee05d33644e7a611f49","files":["Nemotron-3.5-Bolt-E4B-Q4_K_M.gguf"],"prefix":"'$P'",'"$common"'}'
BF=$(curl -fsSL https://huggingface.co/api/models/nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-BF16 | jq -r .sha); echo "bf16 rev $BF"
.venv/bin/python -I pipelines/hf_to_s3.py '{"repo":"nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-BF16","rev":"'$BF'","files":["config.json","generation_config.json","tokenizer.json","tokenizer_config.json","chat_template.jinja"],"prefix":"'$P'/hf",'"$common"'}'
