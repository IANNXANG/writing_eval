import json
import os
import argparse
from tqdm import tqdm
from openai import OpenAI
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading


def save_output(output, file_name):
    """
    Saves output data to a specified file in JSONL format.
    """
    with open(file_name, 'a', encoding='utf-8') as f:
        for record in output:
            f.write(json.dumps(record, ensure_ascii=False) + '\n')

def load_file(file_name):
    """
    Loads JSONL lines from a file into a list of dictionaries.
    """
    if os.path.isfile(file_name):
        with open(file_name, 'r', encoding='utf-8') as f:
            records = [json.loads(line) for line in f]
            return records, len(records)
    return [], 0

# === Your code here ===

def writer(query, base_url, max_retries=10):
    import re
    import time
    
    client = OpenAI(
        api_key="EMPTY",  # vllm doesn't require API key
        base_url=base_url,
        timeout=1200.0,  # 设置5分钟超时
    )
    
    max_tokens = 16000  # 初始max_tokens值
    
    for attempt in range(max_retries):
        try:
            completion = client.chat.completions.create(
                model="default",
                messages=[
                    {"role": "user", "content": query},
                ],
                top_p=0.8,
                temperature=0.7,
                max_tokens=max_tokens
            )
            
            # 获取响应内容
            content = completion.choices[0].message.content
            
            # 移除思考标签内容
            if "<think>" in content:
                content = content.split("</think>")[-1].strip()
            if "<reasoning>" in content:
                content = content.split("</reasoning>")[-1].strip()
            
            return content
        except Exception as e:
            error_str = str(e)
            print(f"Attempt {attempt + 1}/{max_retries} failed: {e}")
            
            # 检查是否是上下文长度超限错误
            if "maximum context length" in error_str and "tokens" in error_str:
                # 尝试匹配两种错误格式
                # 格式1: "(数字 in the messages, 数字 in the completion)"
                match1 = re.search(r'(\d+) in the messages, (\d+) in the completion', error_str)
                # 格式2: "your request has 数字 input tokens (数字 > 数字 - 数字)"
                match2 = re.search(r'your request has (\d+) input tokens \((\d+) > \d+ - \d+\)', error_str)
                
                message_tokens = None
                if match1:
                    message_tokens = int(match1.group(1))
                elif match2:
                    message_tokens = int(match2.group(1))
                
                if message_tokens:
                    # 计算新的max_tokens，确保总长度不超过32768
                    # 留一些余量，使用32700作为上限
                    new_max_tokens = 32700 - message_tokens
                    
                    # 设置最小值，避免过小的max_tokens
                    min_tokens = 512
                    if new_max_tokens < min_tokens:
                        print(f"Input tokens ({message_tokens}) too large, skipping this query")
                        raise Exception(f"Query too long: {message_tokens} input tokens exceed model capacity")
                    
                    if new_max_tokens != max_tokens:
                        max_tokens = new_max_tokens
                        print(f"Adjusting max_tokens to {max_tokens} based on context length error")
                        continue  # 立即重试，不等待
            
            if attempt == max_retries - 1:
                print(f"All {max_retries} attempts failed for query")
                raise
            
            # 如果是超时错误，等待更长时间
            if "timed out" in error_str.lower() or "timeout" in error_str.lower():
                wait_time = min(5 * (attempt + 1), 30)  # 递增等待时间，最多30秒
                print(f"Request timeout, waiting {wait_time} seconds before retry...")
                time.sleep(wait_time)
            else:
                time.sleep(1)  # 其他错误等待1秒后重试
    
# 线程安全的文件写入锁
file_lock = threading.Lock()

def process_single_query(content, out_file, base_url):
    """处理单个查询的函数"""
    try:
        data = {"index": content["index"]}
        query = content["query"]
        data["response"] = writer(query, base_url)
        
        # 线程安全地写入文件
        with file_lock:
            save_output([data], out_file)
        
        return True
    except Exception as e:
        print(f"Error processing query {content['index']}: {e}")
        return False

def process(id_query_map, out_file, base_url, max_workers=64):
    records, existing_count = load_file(out_file)
    cnt = existing_count
    contents, input_cnt = load_file(id_query_map)
    
    # 获取已处理的index集合
    processed_indices = set()
    if records:
        processed_indices = {record['index'] for record in records}
    
    # 过滤掉已经处理过的内容（基于index而非行数）
    remaining_contents = [content for content in contents if content['index'] not in processed_indices]
    
    if not remaining_contents:
        print(f"All {input_cnt} queries already processed.")
        return
    
    print(f"Processing {len(remaining_contents)} remaining queries with {max_workers} threads...")
    
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # 提交所有任务
        future_to_content = {executor.submit(process_single_query, content, out_file, base_url): content 
                           for content in remaining_contents}
        
        # 使用tqdm显示进度
        with tqdm(total=len(remaining_contents), initial=0, 
                 desc=f"Processing {id_query_map.split('/')[-1]}") as pbar:
            for future in as_completed(future_to_content):
                content = future_to_content[future]
                try:
                    success = future.result()
                    if success:
                        cnt += 1
                except Exception as e:
                    print(f"Error in future for query {content['index']}: {e}")
                finally:
                    pbar.update(1)

    print(f"CNT: {cnt}")
    return

if __name__ == "__main__":

    parser = argparse.ArgumentParser(description="Process lines from an input file.")
    parser.add_argument("--query_file", type=str, help="Path to the query file.")
    parser.add_argument("--output_file", type=str, help="Path to the output file.")
    parser.add_argument("--base_url", type=str, required=True, help="Base URL for the OpenAI API endpoint.")

    args = parser.parse_args()

    process(args.query_file, args.output_file, args.base_url)

