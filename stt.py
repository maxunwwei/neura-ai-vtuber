import logging
import time
from RealtimeSTT import AudioToTextRecorder
from constants import *


class STT:
    def __init__(self, signals):
        self.recorder = None
        self.signals = signals
        self.API = self.API(self)
        self.enabled = True
        self.last_text = ""
        self.last_text_time = 0

    def process_text(self, text):
        if not self.enabled:
            print("[stt] ignored because disabled")
            return

        print(f"[stt] raw text: {repr(text)}")

        text = text.strip()
        if not text:
            print("[stt] empty text ignored")
            return

        now = time.time()

        # 过滤重复单字/单音噪声，比如“不不不不不”“啊啊啊啊”
        normalized = text.replace(" ", "").replace(",", "").replace(",", "").replace(".", "").replace("。", "")
        if normalized and len(set(normalized)) == 1 and len(normalized) >= 4:
            print(f"[stt] repetitive noise ignored: {repr(text)}")
            return

        # 短时间内重复识别，忽略
        if text == getattr(self, "last_text", "") and (now - getattr(self, "last_text_time", 0)) < 1.2:
            print(f"[stt] duplicate text ignored: {repr(text)}")
            return

        self.last_text = text
        self.last_text_time = now

        print("STT OUTPUT: " + text)
        self.signals.history.append({"role": "user", "content": text})
        self.signals.last_message_time = now

        # AI 忙的时候不要插队
        if not self.signals.AI_speaking and not self.signals.AI_thinking:
            self.signals.new_message = True
            print("[stt] new_message set to True")
        else:
            print("[stt] ignored because AI is busy")

    def recording_start(self):
        self.signals.human_speaking = True
        print("[stt] recording start")

    def recording_stop(self):
        self.signals.human_speaking = False
        print("[stt] recording stop")

    def feed_audio(self, data):
        self.recorder.feed_audio(data)

    def listen_loop(self):
        print("STT Starting")
        recorder_config = {
            'spinner': False,
            'language': 'zh',
            'use_microphone': True,
            'input_device_index': None,
            'silero_sensitivity': 0.6,
            'silero_use_onnx': True,
            'post_speech_silence_duration': 0.4,
            'min_length_of_recording': 0,
            'min_gap_between_recordings': 0.2,
            'enable_realtime_transcription': True,
            'realtime_processing_pause': 0.2,
            'realtime_model_type': 'tiny',
            'compute_type': 'auto',
            'on_recording_start': self.recording_start,
            'on_recording_stop': self.recording_stop,
            'level': logging.ERROR
        }

        with AudioToTextRecorder(**recorder_config) as recorder:
            self.recorder = recorder
            print("STT Ready")
            self.signals.stt_ready = True
            while not self.signals.terminate:
                if not self.enabled:
                    time.sleep(0.2)
                    continue
                recorder.text(self.process_text)

    class API:
        def __init__(self, outer):
            self.outer = outer

        def set_STT_status(self, status):
            self.outer.enabled = status
            self.outer.signals.sio_queue.put(('STT_status', status))

        def get_STT_status(self):
            return self.outer.enabled

        def shutdown(self):
            self.outer.recorder.stop()
            self.outer.recorder.interrupt_stop_event.set()