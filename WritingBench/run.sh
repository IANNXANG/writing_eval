#!/bin/bash

# 设置默认URL，可以通过命令行参数覆盖
TEST_URL="${1:-https://gpt41.fc.chj.cloud/gpt_oss_20b}"

echo "Using test URL: $TEST_URL"

mkdir -p ./responses

# 生成响应
echo "Generating responses..."
python generate_response.py --query_file benchmark_query/benchmark_all.jsonl --output_file ./responses/response_model1.jsonl --base_url "$TEST_URL"

mkdir -p ./evaluation_results

# 评估响应
echo "Evaluating responses..."
python evaluate_benchmark.py --evaluator claude --query_criteria_file ./benchmark_query/benchmark_all.jsonl --input_file ./responses/response_model1.jsonl --output_file ./evaluation_results/evaluation_model1.jsonl

# 计算分数
echo "Calculating scores..."
python calculate_scores.py --score_dir ./evaluation_results --benchmark_file ./benchmark_query/benchmark_all.jsonl --output_excel ./results_model.xlsx --requirement_dir ./benchmark_query/requirement

echo "Testing completed!"