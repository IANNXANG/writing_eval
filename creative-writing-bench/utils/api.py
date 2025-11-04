import os
import time
import logging
import json
import requests
import random
import string
import threading
from typing import Optional, Dict, Any
from concurrent.futures import ThreadPoolExecutor, as_completed
from dotenv import load_dotenv

load_dotenv()

class APIClient:
    """
    Client for interacting with LLM API endpoints (OpenAI or other).
    Mimics eqbench usage: we have 'test' vs 'judge' model_type references.
    Now supports multiple URLs for load balancing and acceleration.
    """

    def __init__(self, model_type=None, request_timeout=240, max_retries=3, retry_delay=5, max_retry_delay=300, custom_base_url=None):
        self.model_type = model_type or "test"

        if self.model_type == "test":
            # 对于test模型，保持单URL模式
            if custom_base_url:
                self.base_url = custom_base_url
            else:
                self.base_url = os.getenv("TEST_API_URL", "https://gpt41.fc.chj.cloud/claude_4_sonnet")
            self.api_key = os.getenv("TEST_API_KEY", "")
            self.urls = [self.base_url]  # 单URL列表
        elif self.model_type == "judge":
            # 对于judge模型，支持多URL
            self.api_key = os.getenv("JUDGE_API_KEY", "")
            
            if custom_base_url:
                # 如果指定了自定义URL，使用单URL模式
                self.urls = [custom_base_url]
            else:
                # 从环境变量读取多个Judge URL，用逗号分隔
                judge_urls_str = os.getenv("JUDGE_API_URLS", "")
                if judge_urls_str:
                    self.urls = [url.strip() for url in judge_urls_str.split(',') if url.strip()]
                else:
                    # 如果没有设置多URL，使用默认的单URL
                    default_url = os.getenv("JUDGE_API_URL", "https://yangjingwen.fc.chj.cloud/claude_sonnet_4")
                    self.urls = [default_url]
            
            self.base_url = self.urls[0]  # 保持兼容性
        else:
            raise ValueError(f"Unknown model type: {self.model_type}")

        self.request_timeout = request_timeout
        # 从环境变量读取重试配置，支持无限重试
        self.max_retries = int(os.getenv("MAX_RETRIES", max_retries))
        self.retry_delay = float(os.getenv("RETRY_DELAY", retry_delay))
        self.max_retry_delay = float(os.getenv("MAX_RETRY_DELAY", max_retry_delay))

        # 公司API不需要Authorization头，只需要Content-Type
        self.headers = {
            "Content-Type": "application/json"
        }

        # 多URL支持的线程池和负载均衡
        if len(self.urls) > 1:
            # 为每个URL创建独立的线程池
            self.executors = {}
            self.url_locks = {}
            for url in self.urls:
                self.executors[url] = ThreadPoolExecutor(max_workers=64)
                self.url_locks[url] = threading.Lock()
            
            # 用于负载均衡的URL索引
            self.url_index = 0
            self.url_index_lock = threading.Lock()
        else:
            self.executors = None
            self.url_locks = None
            self.url_index = 0
            self.url_index_lock = None

        # 初始化统计计数器
        self.url_success_counts = {url: 0 for url in self.urls}
        self.stats_lock = threading.Lock()

        logging.debug(f"Initialized {self.model_type} API client with {len(self.urls)} URL(s): {self.urls}")

    def get_next_url(self):
        """轮询获取下一个URL"""
        if len(self.urls) == 1:
            return self.urls[0]
        
        with self.url_index_lock:
            url = self.urls[self.url_index]
            self.url_index = (self.url_index + 1) % len(self.urls)
            return url
    
    def call_single_url(self, url, messages, temperature, max_tokens):
        """对单个URL进行API调用"""
        payload = {
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        try:
            response = requests.post(
                url,
                headers=self.headers,
                json=payload,
                timeout=self.request_timeout
            )
            if response.status_code == 200:
                data = response.json()
                content = data["choices"][0]["message"]["content"]
                # strip out any <think> blocks if the model yields that
                if '<think>' in content and "</think>" in content:
                    post_think = content.find('</think>') + len("</think>")
                    content = content[post_think:]
                if '<reasoning>' in content and "</reasoning>" in content:
                    post_think = content.find('</reasoning>') + len("</reasoning>")
                    content = content[post_think:]
                
                # 记录成功调用
                with self.stats_lock:
                    self.url_success_counts[url] += 1
                
                return content
        except Exception:
            pass  # 静默处理所有错误
        return None
    
    def call_multiple_urls(self, messages, temperature, max_tokens):
        """使用多URL并行调用，返回第一个成功的结果，支持无限重试"""
        attempt = 0
        current_delay = self.retry_delay
        
        while True:
            # 如果设置了最大重试次数且已达到，则退出
            if self.max_retries > 0 and attempt >= self.max_retries:
                break
                
            url = self.get_next_url()
            
            # 提交到对应URL的线程池
            executor = self.executors[url]
            future = executor.submit(self.call_single_url, url, messages, temperature, max_tokens)
            
            try:
                result = future.result(timeout=60)  # 60秒超时
                if result is not None:
                    return result
            except Exception as e:
                retry_info = f"无限重试" if self.max_retries == -1 else f"{attempt+1}/{self.max_retries}"
                logging.debug(f"Multi-URL attempt {retry_info} failed on {url}: {e}")
            
            # 指数退避延迟
            logging.debug(f"Multi-URL retrying in {current_delay} seconds...")
            time.sleep(current_delay)
            current_delay = min(current_delay * 2, self.max_retry_delay)
            attempt += 1
        
        # 只有在设置了最大重试次数时才会到达这里
        raise RuntimeError(f"All URLs failed after {self.max_retries} attempts")
    
    def shutdown(self):
        """关闭所有线程池"""
        if self.executors:
            for executor in self.executors.values():
                executor.shutdown(wait=True)
    
    def __del__(self):
        """析构函数，确保资源清理"""
        try:
            self.shutdown()
        except Exception:
            pass
    
    def print_stats(self):
        """打印每个URL的成功调用统计"""
        if self.model_type == "judge" and len(self.urls) > 1:
            print("\n=== Judge API URL Statistics ===")
            with self.stats_lock:
                total_calls = sum(self.url_success_counts.values())
                for url, count in self.url_success_counts.items():
                    percentage = (count / total_calls * 100) if total_calls > 0 else 0
                    print(f"{url}: {count} calls ({percentage:.1f}%)")
                print(f"Total successful calls: {total_calls}")
            print("================================\n")
        else:
            print("Statistics only available for judge model with multiple URLs.")

    def generate(self, model: str, prompt: str, temperature: float = 0.0, max_tokens: int = 16000, include_seed=True, min_p = 0.1, system=None) -> str:
        """
        Generic chat-completion style call. Now supports multiple URLs for load balancing.
        """
        messages = [{"role": "user", "content": prompt}]
        if system:
            messages = [{"role": "system", "content": system}] + messages

        # Optionally add random seed block as a system message for judging tasks.
        # This allows us to get variation between iterations without using temp > 0 which compromises judging performance.
        # The reason for doing this is to understand *judging* variance from the same inputs, i.e. when
        # using --redo-judging. In most use cases you won't need to worry about this and can leave it disabled.
        if False:
            if include_seed:
                seed_lines = [
                    ''.join(random.choices(string.ascii_letters + string.digits, k=80)) for _ in range(5)
                ]
                random_seed_block = (
                    "<RANDOM SEED PLEASE IGNORE>\n" +
                    "\n".join(seed_lines) +
                    "\n</RANDOM SEED>"
                )
                messages = [{"role": "system", "content": random_seed_block}] + messages

        # 如果有多个URL且是judge模型，使用多URL并行调用（无回退）
        if len(self.urls) > 1 and self.model_type == "judge":
            return self.call_multiple_urls(messages, temperature, max_tokens)
        
        # 单URL模式（原有逻辑）
        attempt = 0
        current_delay = self.retry_delay
        
        while True:
            # 如果设置了最大重试次数且已达到，则退出
            if self.max_retries > 0 and attempt >= self.max_retries:
                break
                
            response = {}
            try:
                # 使用第一个URL或单个URL
                url = self.urls[0]
                result = self.call_single_url(url, messages, temperature, max_tokens)
                if result is not None:
                    return result
                else:
                    raise Exception("API call returned None")
            except requests.exceptions.Timeout:
                retry_info = f"无限重试" if self.max_retries == -1 else f"{attempt+1}/{self.max_retries}"
                logging.debug(f"Request timed out on attempt {retry_info}")
            except requests.exceptions.HTTPError as e:
                logging.debug(f"HTTP error: {e}")
                if e.response.status_code == 429:
                    logging.debug("Rate limit. Backing off with exponential backoff.")
                    time.sleep(current_delay)
                    # 指数退避：每次重试延迟时间翻倍，但不超过最大延迟
                    current_delay = min(current_delay * 2, self.max_retry_delay)
                    attempt += 1
                    continue
            except Exception as e:
                logging.debug(f"API call error: {e}")
                retry_info = f"无限重试" if self.max_retries == -1 else f"{attempt+1}/{self.max_retries}"
                logging.debug(f"Error on attempt {retry_info}: {str(e)}")

            # 指数退避延迟
            logging.debug(f"Retrying in {current_delay} seconds...")
            time.sleep(current_delay)
            current_delay = min(current_delay * 2, self.max_retry_delay)
            attempt += 1

        # 只有在设置了最大重试次数时才会到达这里
        raise RuntimeError(f"Failed to generate text after {self.max_retries} attempts")




