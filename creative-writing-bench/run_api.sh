python creative_writing_bench.py \
    --test-model "default" \
    --judge-model "claude-sonnet-4" \
    --runs-file "creative_bench_runs.json" \
    --creative-prompts-file "data/creative_writing_prompts_v3.json" \
    --run-id "test_$(date +%Y%m%d_%H%M%S)" \
    --threads 96 \
    --verbosity "INFO" \
    --iterations 3 \
    --test-base-url "https://gpt41.fc.chj.cloud/gpt_5"
