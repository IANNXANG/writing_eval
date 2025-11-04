from .llm import ClaudeAgent

try:
    from .critic import CriticAgent
except ImportError:
    CriticAgent = None
    print("Warning: CriticAgent not available due to missing vllm dependency")