import time
import os
import re
import sounddevice as sd
from RealtimeTTS import TextToAudioStream, CoquiEngine
from constants import *


class TTS:
    def __init__(self, signals):
        self.stream = None
        self.signals = signals
        self.API = self.API(self)
        self.enabled = True
        self.current_message = ""
        self.current_expression = None

        voice_path = os.path.join("./voices/", VOICE_REFERENCE)
        if not os.path.exists(voice_path):
            print(f"[TTS WARNING] Voice file does not exist: {voice_path}")
        else:
            print(f"[TTS] Using voice file: {voice_path}")

        output_index = OUTPUT_DEVICE_INDEX
        if output_index is None or output_index >= len(sd.query_devices()):
            print("[TTS] OUTPUT_DEVICE_INDEX invalid or None, using default output device")
            output_index = None
        else:
            print(f"[TTS] Using output device index: {output_index}")

        engine = CoquiEngine(
            use_deepspeed=False,
            language="zh-cn",
            voice=voice_path,
            speed=0.86,
            temperature=0.72,
            repetition_penalty=5.2,
            length_penalty=1.0,
            enable_text_splitting=True,
            full_sentences=False,
        )

        tts_config = {
            "on_audio_stream_start": self.audio_started,
            "on_audio_stream_stop": self.audio_ended,
            "output_device_index": None,
        }

        self.stream = TextToAudioStream(engine, **tts_config)
        self.signals.tts_ready = True
        print("[TTS] Engine initialized and ready")

    def choose_expression(self, text):
        import random

        text = (text or "").strip()

        angry_keywords = [
            "生氣", "生气", "哼", "討厭", "讨厌", "壞蛋", "坏蛋",
            "欺負", "欺负", "笨", "才不", "閉嘴", "闭嘴", "可惡", "可恶",
            "別鬧", "别闹", "氣死", "气死", "煩", "烦"
        ]

        sad_keywords = [
            "難過", "难过", "哭", "委屈", "嗚嗚", "呜呜",
            "傷心", "伤心", "眼淚", "眼泪", "好可憐", "好可怜"
        ]

        love_keywords = [
            "愛", "爱", "喜歡", "喜欢", "想你", "抱抱",
            "親", "亲", "心動", "心动", "可愛", "可爱", "乖",
            "甜", "寶", "宝"
        ]

        smug_keywords = [
            "哎呀", "嘿嘿", "哼哼", "有趣", "好玩", "聽見啦", "听见啦",
            "當然", "当然", "是不是呀", "對吧", "对吧", "欸", "诶"
        ]

        if any(x in text for x in angry_keywords):
            return "生气"

        if any(x in text for x in sad_keywords):
            return "眼泪"

        if any(x in text for x in love_keywords):
            return "爱心"

        if any(x in text for x in smug_keywords):
            # 这种更像小得意/逗你，不一定是星星眼
            return random.choices(
                ["手柄", "星星眼", "爱心"],
                weights=[5, 3, 2],
                k=1
            )[0]

        # 默认分支不要永远星星眼
        import random
        return random.choices(
            ["手柄", "星星眼"],
            weights=[7, 3],
            k=1
        )[0]

    def clean_tts_text(self, text):
        text = (text or "").strip()

        # 压空白和换行
        text = re.sub(r"\s+", " ", text)

        # 常见中文朗读归一
        text = text.replace("……", "。")
        text = text.replace("...", "。")
        text = text.replace("——", "，")
        text = text.replace("~", "")
        text = text.replace("～", "")

        # 连续标点压平
        text = re.sub(r"[!！?？]{2,}", "。", text)
        text = re.sub(r"[。]{2,}", "。", text)
        text = re.sub(r"[,，]{2,}", "，", text)

        # 句末补句号，避免悬空收尾
        if text and text[-1] not in "。！？!?.":
            text += "。"

        return text

    def play(self, message):
        if not self.enabled:
            return

        message = self.clean_tts_text(message)
        if not message:
            return

        self.current_message = message

        print(f"[TTS] Playing message: {message[:50]}...")
        self.signals.sio_queue.put(("current_message", message))
        self.stream.feed(message)
        self.stream.play_async()

    def stop(self):
        self.stream.stop()
        self.signals.AI_speaking = False

    def audio_started(self):
        print("[TTS] audio_started() called")
        self.signals.AI_speaking = True

        try:
            if hasattr(self.signals, "vts") and self.signals.vts is not None:
                chosen = self.choose_expression(self.current_message)
                self.current_expression = chosen

                print(f"[VTS] send_hotkey: {chosen}")
                self.signals.vts.API.send_hotkey(chosen)
                print("[VTS] hotkey queued")
            else:
                print("[VTS] signals.vts not found")
        except Exception as e:
            print(f"[VTS] send_hotkey failed: {e}")

    def audio_ended(self):
        print("[TTS] audio_ended() called")
        self.signals.last_message_time = time.time()
        self.signals.AI_speaking = False

        try:
            if hasattr(self.signals, "vts") and self.signals.vts is not None:
                # 延迟一点再清，不要立刻打回去
                time.sleep(0.8)

                print("[VTS] clear expressions")
                self.signals.vts.API.send_hotkey_by_id("b7875c4ae2e34691abc88d9499122672")
                print("[VTS] clear queued")
        except Exception as e:
            print(f"[VTS] clear failed: {e}")

        self.current_expression = None

    class API:
        def __init__(self, outer):
            self.outer = outer

        def set_TTS_status(self, status):
            self.outer.enabled = status
            if not status:
                self.outer.stop()
            self.outer.signals.sio_queue.put(("TTS_status", status))

        def get_TTS_status(self):
            return self.outer.enabled

        def abort_current(self):
            self.outer.stop()