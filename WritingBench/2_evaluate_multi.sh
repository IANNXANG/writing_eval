#!/bin/bash

# Create evaluation results directory
mkdir -p ./evaluation_results

# Evaluate model 8101
echo "Evaluating model 8101..."
python evaluate_benchmark.py --evaluator claude --query_criteria_file ./benchmark_query/benchmark_all.jsonl --input_file ./responses_multi_models/response_model_8101.jsonl --output_file ./evaluation_results/evaluation_model_8101.jsonl
python calculate_scores.py --score_dir ./evaluation_results --benchmark_file ./benchmark_query/benchmark_all.jsonl --output_excel ./results_model.xlsx --requirement_dir ./benchmark_query/requirement
# Evaluate model 8102
echo "Evaluating model 8102..."
python evaluate_benchmark.py --evaluator claude --query_criteria_file ./benchmark_query/benchmark_all.jsonl --input_file ./responses_multi_models/response_model_8102.jsonl --output_file ./evaluation_results/evaluation_model_8102.jsonl
python calculate_scores.py --score_dir ./evaluation_results --benchmark_file ./benchmark_query/benchmark_all.jsonl --output_excel ./results_model.xlsx --requirement_dir ./benchmark_query/requirement
# Evaluate model 8103
echo "Evaluating model 8103..."
python evaluate_benchmark.py --evaluator claude --query_criteria_file ./benchmark_query/benchmark_all.jsonl --input_file ./responses_multi_models/response_model_8103.jsonl --output_file ./evaluation_results/evaluation_model_8103.jsonl
python calculate_scores.py --score_dir ./evaluation_results --benchmark_file ./benchmark_query/benchmark_all.jsonl --output_excel ./results_model.xlsx --requirement_dir ./benchmark_query/requirement
# Evaluate model 8104
echo "Evaluating model 8104..."
python evaluate_benchmark.py --evaluator claude --query_criteria_file ./benchmark_query/benchmark_all.jsonl --input_file ./responses_multi_models/response_model_8104.jsonl --output_file ./evaluation_results/evaluation_model_8104.jsonl
python calculate_scores.py --score_dir ./evaluation_results --benchmark_file ./benchmark_query/benchmark_all.jsonl --output_excel ./results_model.xlsx --requirement_dir ./benchmark_query/requirement
# Evaluate model 8105
echo "Evaluating model 8105..."
python evaluate_benchmark.py --evaluator claude --query_criteria_file ./benchmark_query/benchmark_all.jsonl --input_file ./responses_multi_models/response_model_8105.jsonl --output_file ./evaluation_results/evaluation_model_8105.jsonl
python calculate_scores.py --score_dir ./evaluation_results --benchmark_file ./benchmark_query/benchmark_all.jsonl --output_excel ./results_model.xlsx --requirement_dir ./benchmark_query/requirement
# Evaluate model 8106
echo "Evaluating model 8106..."
python evaluate_benchmark.py --evaluator claude --query_criteria_file ./benchmark_query/benchmark_all.jsonl --input_file ./responses_multi_models/response_model_8106.jsonl --output_file ./evaluation_results/evaluation_model_8106.jsonl
python calculate_scores.py --score_dir ./evaluation_results --benchmark_file ./benchmark_query/benchmark_all.jsonl --output_excel ./results_model.xlsx --requirement_dir ./benchmark_query/requirement
# Evaluate model 8107
echo "Evaluating model 8107..."
python evaluate_benchmark.py --evaluator claude --query_criteria_file ./benchmark_query/benchmark_all.jsonl --input_file ./responses_multi_models/response_model_8107.jsonl --output_file ./evaluation_results/evaluation_model_8107.jsonl
python calculate_scores.py --score_dir ./evaluation_results --benchmark_file ./benchmark_query/benchmark_all.jsonl --output_excel ./results_model.xlsx --requirement_dir ./benchmark_query/requirement
# Evaluate model 8108
echo "Evaluating model 8108..."
python evaluate_benchmark.py --evaluator claude --query_criteria_file ./benchmark_query/benchmark_all.jsonl --input_file ./responses_multi_models/response_model_8108.jsonl --output_file ./evaluation_results/evaluation_model_8108.jsonl
python calculate_scores.py --score_dir ./evaluation_results --benchmark_file ./benchmark_query/benchmark_all.jsonl --output_excel ./results_model.xlsx --requirement_dir ./benchmark_query/requirement
echo "All evaluations completed!"

