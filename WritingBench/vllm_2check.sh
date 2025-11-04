#!/bin/bash

# 模型路径
MODEL_PATH="/lpai/volumes/base-ov-ali-sh-mix/zhouyang/model/Qwen2.5-7B-Instruct"
export CUDA_VISIBLE_DEVICES=0,1,2,3

# 启动vllm服务，监听8101端口
vllm serve "$MODEL_PATH" \
  --port 8101 \
  --host 0.0.0.0 \
  --tensor-parallel-size 4  \
  --served-model-name default &
  #--disable-log-requests 

MODEL_PATH="/lpai/volumes/base-ov-ali-sh-mix/zhouyang/verl_run/model/verl_grpo_general/writing_15/global_step_40"
export CUDA_VISIBLE_DEVICES=4,5,6,7

vllm serve "$MODEL_PATH" \
  --port 8102 \
  --host 0.0.0.0 \
  --tensor-parallel-size 4  \
  --served-model-name default &
  #--disable-log-requests 
