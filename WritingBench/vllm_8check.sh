#!/bin/bash
pkill -f "vllm serve"
# 模型路径
MODEL_PATH="/lpai/volumes/base-ov-ali-sh-mix/zhouyang/verl_run/model/verl_grpo_general/Qwen2.5-7B-Instruct-writing_20/global_step_240"
export CUDA_VISIBLE_DEVICES=0

# 启动vllm服务，监听8101端口
vllm serve "$MODEL_PATH" \
  --port 8101 \
  --host 0.0.0.0 \
  --tensor-parallel-size 1  \
  --served-model-name default &
  #--disable-log-requests 

MODEL_PATH="/lpai/volumes/base-ov-ali-sh-mix/zhouyang/verl_run/model/verl_grpo_general/Qwen2.5-7B-Instruct-writing_20/global_step_200"
export CUDA_VISIBLE_DEVICES=1

vllm serve "$MODEL_PATH" \
  --port 8102 \
  --host 0.0.0.0 \
  --tensor-parallel-size 1  \
  --served-model-name default &
  #--disable-log-requests 

MODEL_PATH="/lpai/volumes/base-ov-ali-sh-mix/zhouyang/verl_run/model/verl_grpo_general/Qwen2.5-7B-Instruct-writing_20/global_step_160"
export CUDA_VISIBLE_DEVICES=2

vllm serve "$MODEL_PATH" \
  --port 8103 \
  --host 0.0.0.0 \
  --tensor-parallel-size 1  \
  --served-model-name default &
  #--disable-log-requests 

MODEL_PATH="/lpai/volumes/base-ov-ali-sh-mix/zhouyang/verl_run/model/verl_grpo_general/Qwen2.5-7B-Instruct-writing_20/global_step_120"
export CUDA_VISIBLE_DEVICES=3

vllm serve "$MODEL_PATH" \
  --port 8104 \
  --host 0.0.0.0 \
  --tensor-parallel-size 1  \
  --served-model-name default &
  #--disable-log-requests 

# 模型路径
MODEL_PATH="/lpai/volumes/base-ov-ali-sh-mix/zhouyang/verl_run/model/verl_grpo_general/Qwen2.5-7B-Instruct-writing_20/global_step_280"
export CUDA_VISIBLE_DEVICES=4

# 启动vllm服务，监听8105端口
vllm serve "$MODEL_PATH" \
  --port 8105 \
  --host 0.0.0.0 \
  --tensor-parallel-size 1  \
  --served-model-name default &
  #--disable-log-requests 

MODEL_PATH="/lpai/volumes/base-ov-ali-sh-mix/zhouyang/verl_run/model/verl_grpo_general/Qwen2.5-7B-Instruct-writing_20/global_step_320"
export CUDA_VISIBLE_DEVICES=5

vllm serve "$MODEL_PATH" \
  --port 8106 \
  --host 0.0.0.0 \
  --tensor-parallel-size 1  \
  --served-model-name default &
  #--disable-log-requests 

MODEL_PATH="/lpai/volumes/base-ov-ali-sh-mix/zhouyang/verl_run/model/verl_grpo_general/Qwen2.5-7B-Instruct-writing_20/global_step_350"
export CUDA_VISIBLE_DEVICES=6

vllm serve "$MODEL_PATH" \
  --port 8107 \
  --host 0.0.0.0 \
  --tensor-parallel-size 1  \
  --served-model-name default &
  #--disable-log-requests 

MODEL_PATH="/lpai/volumes/base-ov-ali-sh-mix/zhouyang/model/Qwen2.5-7B"
export CUDA_VISIBLE_DEVICES=7

vllm serve "$MODEL_PATH" \
  --port 8108 \
  --host 0.0.0.0 \
  --tensor-parallel-size 1  \
  --served-model-name default &
  #--disable-log-requests 
