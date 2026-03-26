import copy
import requests
import sseclient
import json
import time
from dotenv import load_dotenv
from constants import *
from modules.injection import Injection


class AbstractLLMWrapper:

    def __init__(self, signals, tts, llmState, modules=None):
        self.signals = signals
        self.llmState = llmState
        self.tts = tts
        self.API = self.API(self)
        if modules is None:
            self.modules = {}
        else:
            self.modules = modules

        self.headers = {"Content-Type": "application/json"}

        load_dotenv()

        #Below constants must be set by child classes
        self.SYSTEM_PROMPT = None
        self.LLM_ENDPOINT = None
        self.CONTEXT_SIZE = None
        self.tokenizer = None

    # Basic filter to check if a message contains a word in the blacklist
    def is_filtered(self, text):
        # Filter messages with words in blacklist
        if any(bad_word.lower() in text.lower().split() for bad_word in self.llmState.blacklist):
            return True
        else:
            return False

    # Assembles all the injections from all modules into a single prompt by increasing priority
    def assemble_injections(self, injections=None):
        if injections is None:
            injections = []

        # Gather all injections from all modules
        for module in self.modules.values():
            injections.append(module.get_prompt_injection())

        # Let all modules clean up once the prompt injection has been fetched from all modules
        for module in self.modules.values():
            module.cleanup()

        # Sort injections by priority
        injections = sorted(injections, key=lambda x: x.priority)

        # Assemble injections
        prompt = ""
        for injection in injections:
            prompt += injection.text
        return prompt

    def generate_prompt(self):
        messages = copy.deepcopy(self.signals.history)

        # For every message prefix with speaker name unless it is blank
        for message in messages:
            if message["role"] == "user" and message["content"] != "":
                message["content"] = HOST_NAME + ": " + message["content"] + "\n"
            elif message["role"] == "assistant" and message["content"] != "":
                message["content"] = AI_NAME + ": " + message["content"] + "\n"

        while True:
            chat_section = ""
            for message in messages:
                chat_section += message["content"]

            generation_prompt = AI_NAME + ": "

            base_injections = [Injection(self.SYSTEM_PROMPT, 10), Injection(chat_section, 100)]
            full_prompt = self.assemble_injections(base_injections) + generation_prompt
            wrapper = [{"role": "user", "content": full_prompt}]

            # Find out roughly how many tokens the prompt is
            # Not 100% accurate, but it should be a good enough estimate
            if self.tokenizer is not None:
                prompt_tokens = len(self.tokenizer.apply_chat_template(wrapper, tokenize=True, return_tensors="pt")[0])
            else:
                prompt_tokens = len(full_prompt) // 3 
            # print(prompt_tokens)

            # Maximum 90% context size usage before prompting LLM
            if prompt_tokens < 0.9 * self.CONTEXT_SIZE:
                self.signals.sio_queue.put(("full_prompt", full_prompt))
                # print(full_prompt)
                return full_prompt
            else:
                # If the prompt is too long even with no messages, there's nothing we can do, crash
                if len(messages) < 1:
                    raise RuntimeError("Prompt too long even with no messages")

                # Remove the oldest message from the prompt and try again
                messages.pop(0)
                print("Prompt too long, removing earliest message")

    def prepare_payload(self):
        raise NotImplementedError("Must implement prepare_payload in child classes")

    def prompt(self, callback=None):
        """
        异步/回调版 prompt
        callback: 可选函数，接收最终 AI 文本，signature: callback(text:str)
        """
        if not self.llmState.enabled:
            return

        self.signals.AI_thinking = True
        self.signals.new_message = False
        self.signals.sio_queue.put(("reset_next_message", None))

        AI_message = ""

        def run_llm():
            nonlocal AI_message
            try:
                data = self.prepare_payload()
                stream_response = requests.post(
                    self.LLM_ENDPOINT + "/v1/chat/completions",
                    headers=self.headers,
                    json=data,
                    verify=False,
                    stream=True,
                    timeout=60
                )
                response_stream = sseclient.SSEClient(stream_response)

                for event in response_stream.events():
                    if self.llmState.next_cancelled:
                        continue

                    if not event.data or not event.data.strip():
                        continue

                    if event.data.strip() == "[DONE]":
                        break

                    try:
                        payload = json.loads(event.data)
                    except json.JSONDecodeError:
                        print("[LLM] RAW NON-JSON CHUNK:", event.data)
                        continue

                    choices = payload.get("choices", [])
                    if not choices:
                        continue
                    choice = choices[0]

                    # OpenAI-style delta streaming
                    delta = choice.get("delta", {})
                    chunk = delta.get("content", "") or delta.get("text", "")
                    if not chunk:
                        # fallback: message.content
                        message = choice.get("message", {})
                        content = message.get("content", "")
                        if isinstance(content, str):
                            chunk = content
                        elif isinstance(content, list):
                            text_parts = []
                            for item in content:
                                if isinstance(item, dict) and item.get("type") in ("text","output_text"):
                                    text_parts.append(item.get("text",""))
                            chunk = "".join(text_parts)

                    if not chunk:
                        continue

                    AI_message += chunk
                    self.signals.sio_queue.put(("next_chunk", chunk))

            except Exception as e:
                print(f"[LLM] prompt error: {e!r}")

            finally:
                # 确保 AI_thinking 释放
                self.signals.AI_thinking = False
                AI_message_clean = AI_message.strip()
                if not AI_message_clean:
                    self.signals.AI_speaking = False
                    return

                if self.is_filtered(AI_message_clean):
                    AI_message_clean = "Filtered."
                    self.signals.sio_queue.put(("reset_next_message", None))
                    self.signals.sio_queue.put(("next_chunk", "Filtered."))

                self.signals.history.append({"role": "assistant", "content": AI_message_clean})
                self.signals.last_message_time = time.time()
                self.signals.AI_speaking = True
                self.tts.play(AI_message_clean)

                # 回调给 Prompter 或其他模块
                if callback:
                    callback(AI_message_clean)

        # 用独立线程跑 LLM，不阻塞 Prompter loop
        import threading
        threading.Thread(target=run_llm, daemon=True).start()

    class API:
        def __init__(self, outer):
            self.outer = outer

        def get_blacklist(self):
            return self.outer.llmState.blacklist

        def set_blacklist(self, new_blacklist):
            self.outer.llmState.blacklist = new_blacklist
            with open('blacklist.txt', 'w') as file:
                for word in new_blacklist:
                    file.write(word + "\n")

            # Notify clients
            self.outer.signals.sio_queue.put(('get_blacklist', new_blacklist))

        def set_LLM_status(self, status):
            self.outer.llmState.enabled = status
            if status:
                self.outer.signals.AI_thinking = False
            self.outer.signals.sio_queue.put(('LLM_status', status))

        def get_LLM_status(self):
            return self.outer.llmState.enabled

        def cancel_next(self):
            self.outer.llmState.next_cancelled = True
            # For text-generation-webui: Immediately stop generation
            requests.post(self.outer.LLM_ENDPOINT + "/v1/internal/stop-generation", headers={"Content-Type": "application/json"})
