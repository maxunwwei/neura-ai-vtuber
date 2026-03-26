import os

from transformers import AutoTokenizer
from constants import *
from llmWrappers.abstractLLMWrapper import AbstractLLMWrapper


class TextLLMWrapper(AbstractLLMWrapper):

    def __init__(self, signals, tts, llmState, modules=None):
        super().__init__(signals, tts, llmState, modules)
        self.SYSTEM_PROMPT = SYSTEM_PROMPT
        self.LLM_ENDPOINT = LLM_ENDPOINT
        self.CONTEXT_SIZE = CONTEXT_SIZE

        try:
            self.tokenizer = AutoTokenizer.from_pretrained(
                "Qwen/Qwen2.5-14B-Instruct",
                token=os.getenv("HF_TOKEN")
            )
        except Exception as e:
            print(f"Failed to load tokenizer: {e}")
            self.tokenizer = None

    def prepare_payload(self):
        return {
            "model": "qwen2.5:14b",
            "stream": True,
            "max_tokens": 120,
            "temperature": 0.9,
            "top_p": 0.9,
            "messages": [
                {
                    "role": "system",
                    "content": self.SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": self.generate_prompt()
                }
            ]
        }