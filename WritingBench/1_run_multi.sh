mkdir -p ./responses_multi_models

python generate_response.py \
  --query_file benchmark_query/benchmark_all.jsonl \
  --output_file responses_multi_models/response_model_8101.jsonl \
  --base_url http://10.80.12.57:8101/v1 &

python generate_response.py \
  --query_file benchmark_query/benchmark_all.jsonl \
  --output_file responses_multi_models/response_model_8102.jsonl \
  --base_url http://10.80.12.57:8102/v1 &

python generate_response.py \
  --query_file benchmark_query/benchmark_all.jsonl \
  --output_file responses_multi_models/response_model_8103.jsonl \
  --base_url http://10.80.12.57:8103/v1 &

python generate_response.py \
  --query_file benchmark_query/benchmark_all.jsonl \
  --output_file responses_multi_models/response_model_8104.jsonl \
  --base_url http://10.80.12.57:8104/v1 &

python generate_response.py \
  --query_file benchmark_query/benchmark_all.jsonl \
  --output_file responses_multi_models/response_model_8105.jsonl \
  --base_url http://10.80.12.57:8105/v1 &

python generate_response.py \
  --query_file benchmark_query/benchmark_all.jsonl \
  --output_file responses_multi_models/response_model_8106.jsonl \
  --base_url http://10.80.12.57:8106/v1 &

python generate_response.py \
  --query_file benchmark_query/benchmark_all.jsonl \
  --output_file responses_multi_models/response_model_8107.jsonl \
  --base_url http://10.80.12.57:8107/v1 &

python generate_response.py \
  --query_file benchmark_query/benchmark_all.jsonl \
  --output_file responses_multi_models/response_model_8108.jsonl \
  --base_url http://10.80.12.57:8108/v1 &

wait