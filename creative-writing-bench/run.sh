#!/bin/bash

for port in {8101..8108}; do
  python creative_writing_bench.py \
    --test-model "default" \
    --judge-model "claude-sonnet-4" \
    --runs-file "creative_bench_runs.json" \
    --creative-prompts-file "data/creative_writing_prompts_v3.json" \
    --run-id "test_$(date +%Y%m%d_%H%M%S)" \
    --threads 96 \
    --verbosity "INFO" \
    --iterations 3 \
    --test-base-url "http://10.80.12.109:${port}/v1/chat/completions"
done



