#!/usr/bin/env python3
"""
测试vLLM服务连接的脚本
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.api import APIClient
import logging

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_vllm_service():
    """测试vLLM服务是否正常工作"""
    print("=== 测试vLLM服务连接 ===")
    
    # 创建测试模型的API客户端
    try:
        client = APIClient(model_type="test")
        print(f"API客户端初始化成功")
        print(f"测试URL: {client.base_url}")
        print(f"API Key: {client.api_key}")
        
        # 测试简单的对话
        test_messages = [
            {"role": "user", "content": "你好，请简单介绍一下你自己。"}
        ]
        
        print("\n发送测试请求...")
        response = client.generate(
            model="default",  # vLLM服务中的模型名称
            prompt="你好，请简单介绍一下你自己。",
            temperature=0.7,
            max_tokens=200
        )
        
        if response:
            print("\n✅ vLLM服务测试成功!")
            print(f"模型响应: {response}")
            return True
        else:
            print("\n❌ vLLM服务测试失败 - 没有收到响应")
            return False
            
    except Exception as e:
        print(f"\n❌ vLLM服务测试失败 - 错误: {e}")
        logger.error(f"测试失败: {e}", exc_info=True)
        return False

def test_direct_api_call():
    """直接测试API调用"""
    print("\n=== 直接API调用测试 ===")
    
    import requests
    import json
    
    url = "http://10.80.12.57:8107/v1/chat/completions"
    headers = {"Content-Type": "application/json"}
    
    payload = {
        "model": "default",
        "messages": [
            {"role": "user", "content": "你好，请简单介绍一下你自己。"}
        ],
        "temperature": 0.7,
        "max_tokens": 200
    }
    
    try:
        print(f"请求URL: {url}")
        print(f"请求数据: {json.dumps(payload, indent=2, ensure_ascii=False)}")
        
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        
        print(f"\n响应状态码: {response.status_code}")
        print(f"响应头: {dict(response.headers)}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"\n✅ 直接API调用成功!")
            print(f"响应数据: {json.dumps(data, indent=2, ensure_ascii=False)}")
            return True
        else:
            print(f"\n❌ 直接API调用失败")
            print(f"响应内容: {response.text}")
            return False
            
    except Exception as e:
        print(f"\n❌ 直接API调用失败 - 错误: {e}")
        return False

if __name__ == "__main__":
    print("开始测试vLLM服务...")
    
    # 先测试直接API调用
    direct_success = test_direct_api_call()
    
    # 再测试通过APIClient
    client_success = test_vllm_service()
    
    print("\n=== 测试总结 ===")
    print(f"直接API调用: {'✅ 成功' if direct_success else '❌ 失败'}")
    print(f"APIClient调用: {'✅ 成功' if client_success else '❌ 失败'}")
    
    if direct_success and client_success:
        print("\n🎉 vLLM服务完全兼容creative-writing-bench项目!")
        print("你可以使用以下命令运行基准测试:")
        print("python creative_writing_bench.py --test-model default --judge-model claude-3.5-sonnet --runs-file creative_bench_runs.json --iterations 1")
    elif direct_success:
        print("\n⚠️  vLLM服务API可用，但APIClient可能需要调整")
    else:
        print("\n❌ vLLM服务不可用，请检查服务状态和网络连接")