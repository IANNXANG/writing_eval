import requests
import time
import random
import threading
from typing import Callable
from concurrent.futures import ThreadPoolExecutor, as_completed


class ClaudeAgent(object):
    def __init__(self,
                 system_prompt: str = None):
        self.system_prompt = system_prompt
        self.api_key = '' # Not needed for internal API
        
        # 多个API端点
        self.urls = [
            'https://gpt41.fc.chj.cloud/claude_4_sonnet_AWS',
            'https://yangjingwen-ai.fc.chj.cloud/claude_4_sonnet_AWS',
            'https://jiale-de-deepseek.fc.chj.cloud/aws_claude_sonnet_4',
            'https://linzhiyu-gemini.fc.chj.cloud/claude-sonnet-4'
        ]
        
        self.model = 'claude-3.7-sonnet' # Model name
        
        # 为每个URL创建独立的64线程池
        self.executors = {}
        self.url_locks = {}
        for url in self.urls:
            self.executors[url] = ThreadPoolExecutor(max_workers=64)
            self.url_locks[url] = threading.Lock()
        
        # 用于负载均衡的URL索引
        self.url_index = 0
        self.url_index_lock = threading.Lock()
        
        # 统计每个URL的成功处理数量
        self.url_success_counts = {url: 0 for url in self.urls}
        self.stats_lock = threading.Lock()
    
    def get_next_url(self):
        """轮询获取下一个URL"""
        with self.url_index_lock:
            url = self.urls[self.url_index]
            self.url_index = (self.url_index + 1) % len(self.urls)
            return url
    
    def call_single_url(self, url, messages, temperature, max_length):
        """对单个URL进行API调用"""
        data = {
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_length
        }
        
        try:
            response = requests.post(url, json=data, headers={'Content-Type': 'application/json'}, timeout=30)
            if response.status_code == 200:
                # 记录成功调用
                with self.stats_lock:
                    self.url_success_counts[url] += 1
                return response.json()["choices"][0]["message"]["content"]
        except:
            pass  # 静默处理所有错误
        return None
    
    def call_claude(self,
             messages: str,
             top_p: float = 0.95,
             temperature: float = 1.0,
             max_length: int = 2048):
        
        # 尝试所有URL，直到成功或全部失败
        for attempt in range(len(self.urls) * 2):  # 每个URL尝试2次
            url = self.get_next_url()
            
            # 提交到对应URL的线程池
            executor = self.executors[url]
            future = executor.submit(self.call_single_url, url, messages, temperature, max_length)
            
            try:
                result = future.result(timeout=60)  # 60秒超时
                if result is not None:
                    return result
            except:
                pass  # 静默处理超时和其他错误
            
            # 随机延迟避免同时重试
            time.sleep(random.uniform(0.1, 0.5))
        
        raise Exception("All URLs failed after multiple attempts.")
    
    def shutdown(self):
        """关闭所有线程池"""
        for executor in self.executors.values():
            executor.shutdown(wait=True)
    
    def __del__(self):
        """析构函数，确保资源清理"""
        try:
            self.shutdown()
        except:
            pass
    
    def print_stats(self):
        """打印每个URL的成功处理统计"""
        print("\n=== Claude API URL 成功处理统计 ===")
        total_success = 0
        for url, count in self.url_success_counts.items():
            print(f"{url}: {count} 次成功")
            total_success += count
        print(f"总计成功处理: {total_success} 次")
        print("=" * 40)
    
    def basic_success_check(self, response):
        if not response:
            print(response)
            return False
        else:
            return True
    
    def run(self,
            prompt: str,
            top_p: float = 0.95,
            temperature: float = 1.0,
            max_length: int = 2048,
            max_try: int = 5,
            success_check_fn: Callable = None):
        
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user","content": prompt}
        ]
        success = False
        try_times = 0

        while try_times < max_try:
            response = self.call_claude(
                messages=messages,
                top_p=top_p,
                temperature=temperature,
                max_length=max_length,
            )

            if success_check_fn is None:
                success_check_fn = lambda x: True
            
            if success_check_fn(response):
                success = True
                break
            else:
                try_times += 1
        
        return response, success
