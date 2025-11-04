import requests
def call_gpt_with_messages(messages):
    """
    调用GPT API发送消息
    Args:
        messages: 消息列表，纯文本格式
    Returns:
        str: GPT的回答内容
    """
    url = "https://gpt41.fc.chj.cloud/gpt_41"
    #url = "https://gpt41.fc.chj.cloud/gemini_25_pro"
    #url = "https://linzhiyu-gemini.fc.chj.cloud/claude-3_7-sonnet"
    #url = "https://yangshuling-deepseek.fc.chj.cloud/claude-37"
    #url = "https://yangjingwen.fc.chj.cloud/claude-3_7-sonnet"
    #url = "https://gpt41.fc.chj.cloud/claude_37_sonnet"
    #url = "https://gpt41.fc.chj.cloud/claude_4_sonnet"
    #url = "https://yangjingwen.fc.chj.cloud/claude_sonnet_4"
    #url = "https://jiale-de-deepseek.fc.chj.cloud/aws_claude_sonnet_4"
    #url = "https://luhengtong-reward-data-generate.fc.chj.cloud/gpt-41-infer"
    url = "https://gpt41.fc.chj.cloud/kimi_k2_Instruct"
    url = "https://gpt41.fc.chj.cloud/deepseek_r1_0528"
    url = "https://gpt41.fc.chj.cloud/o3"
    url = "https://gpt41.fc.chj.cloud/gpt_oss_120b"
    #url = "https://gpt41.fc.chj.cloud/gpt_oss_20b"
    data = {
        "messages": messages,
        "temperature": 0.7,
        "max_tokens": 2048
    }
    response = requests.post(url, json=data, headers={'Content-Type': 'application/json'})
    result = response.json()
    return result['choices'][0]['message']['content']
# 示例使用
if __name__ == "__main__":
    # 构建简单的文本消息
    messages = [
        {
            "role": "user",
            "content": "你好，你是谁"
        }
    ]
    print(messages)
    # 调用函数并打印结果
    answer = call_gpt_with_messages(messages)
    print(answer)