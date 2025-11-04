import json
import os
import argparse
import jsonlines
import time
import threading
import random
from concurrent.futures import ThreadPoolExecutor, as_completed
from tqdm import tqdm
from prompt import evaluate_system, evaluate_prompt
from evaluator import ClaudeAgent, CriticAgent

EVAL_TIMES = 1

class EvalAgent(object):
    def __init__(self, agent):
        self.agent = agent
    
    def success_check_fn_score(self, response):
        try:
            result = json.loads(response.strip('json|```'))
        except json.JSONDecodeError as e:
            print("JSON decode error:", e)
            return False
        
        valid_score_values = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
        
        if "score" not in result or "reason" not in result:
            print("Missing 'score' or 'reason' in the result")
            return False
        if result["score"] not in valid_score_values:
            return False
        if not isinstance(result["reason"], str):
            return False
        return True


    def generate_score(self, content, query, criteria):
        prompt_data = {
            "query": query,
            "response": content["response"],
            "criteria": criteria,
        }
        retry = 0
        success = False
        wait_time = 2  # 从2秒开始
        
        while not success:
            try:
                # 添加随机延迟避免QPS限制
                time.sleep(random.uniform(0.1, 0.5))
                prompt = evaluate_prompt.format(**prompt_data)
                response, success = self.agent.run(
                    prompt=prompt,
                    success_check_fn=self.success_check_fn_score
                )
                if success:
                    try:
                        response = json.loads(response.strip('json|```'))
                        return response
                    except json.JSONDecodeError:
                        try:
                            response = eval(response.strip('json|```'))
                            return response
                        except Exception:
                            success = False
            except Exception:
                success = False
            
            if not success:
                retry += 1
                # 屏蔽重试错误输出，静默重试
                time.sleep(wait_time)
                # 指数退避，最多30秒
                wait_time = min(wait_time * 2, 30)

# 线程安全的文件写入锁
file_lock = threading.Lock()

def save_output(output, file_name):
    """
    Saves output data to a specified file in JSONL format.
    """
    with file_lock:
        with open(file_name, 'a', encoding='utf-8') as f:
            for item in output:
                f.write(json.dumps(item, ensure_ascii=False) + '\n')

def load_file(file_name):
    """
    Loads JSONL lines from a file into a list of dictionaries.
    """
    if os.path.isfile(file_name):
        with open(file_name, 'r', encoding='utf-8') as f:
            records = [json.loads(line) for line in f]
            return records, len(records)
    return [], 0

def load_query_criteria(jsonl_file_path):
    """
    Loads criteria from a JSONL file into a dictionary.
    """
    data_list = {}
    with jsonlines.open(jsonl_file_path) as reader:
        for obj in reader:
            data_list[obj['index']] = {}
            data_list[obj['index']]['query'] = obj['query']
            data_list[obj['index']]['criteria'] = obj['checklist']
    return data_list

def process_single_item(agent, content, id_query_criteria_map, out_file, pbar):
    """
    处理单个评估项目
    """
    try:
        data = {
            "index": content["index"],
            "scores": {}
        }

        query = id_query_criteria_map[content["index"]]['query']
        criteria = id_query_criteria_map[content["index"]]['criteria']

        for c in criteria:
            if c["name"] not in data["scores"]:
                data["scores"][c["name"]] = []
            while len(data["scores"][c["name"]]) < EVAL_TIMES:
                score = agent.generate_score(content, query, c)
                data["scores"][c["name"]].append(score)

        save_output([data], out_file)
        pbar.update(1)
        return True
    except Exception:
        pbar.update(1)
        return False

def process(agent, input_file, out_file, id_query_criteria_map):
    """
    使用64线程并发处理评估任务
    """
    records, existing_count = load_file(out_file)
    contents, input_cnt = load_file(input_file)
    
    # 过滤已处理的项目
    remaining_contents = []
    existing_indices = {record['index'] for record in records} if records else set()
    
    for content in contents:
        if content['index'] not in existing_indices:
            remaining_contents.append(content)
    
    print(f"Total items: {input_cnt}, Already processed: {existing_count}, Remaining: {len(remaining_contents)}")
    
    if not remaining_contents:
        print("All items already processed!")
        return
    
    with tqdm(total=len(remaining_contents), desc=f"Processing {input_file.split('/')[-1]} (64 threads)") as pbar:
         with ThreadPoolExecutor(max_workers=64) as executor:
            # 提交所有任务
            futures = []
            for content in remaining_contents:
                future = executor.submit(process_single_item, agent, content, id_query_criteria_map, out_file, pbar)
                futures.append(future)
            
            # 等待所有任务完成
            success_count = 0
            for future in as_completed(futures):
                try:
                    if future.result():
                        success_count += 1
                except Exception:
                    pass  # 静默处理失败任务
    
    print(f"Successfully processed: {success_count}/{len(remaining_contents)}")
    return

if __name__ == "__main__":

    parser = argparse.ArgumentParser(description="Process lines from an input file.")
    parser.add_argument("--evaluator", choices=['claude', 'critic'], required=True, help="Choose the scoring model to use: 'claude' or 'critic'.")
    parser.add_argument("--query_criteria_file", type=str, help="Path to the query and criteria file.")
    parser.add_argument("--input_file", type=str, help="Path to the input file.")
    parser.add_argument("--output_file", type=str, help="Path to the output file.")

    args = parser.parse_args()

    # Evaluator initialization based on chosen model
    if args.evaluator == 'claude':
        agent = EvalAgent(ClaudeAgent(
            system_prompt=evaluate_system,
        ))
    else:
        agent = EvalAgent(CriticAgent(
            system_prompt=evaluate_system,
        ))

    id_query_criteria_map = load_query_criteria(args.query_criteria_file)

    process(agent, args.input_file, args.output_file, id_query_criteria_map)
