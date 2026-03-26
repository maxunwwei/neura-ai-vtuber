from RealtimeTTS import CoquiEngine, TextToAudioStream
import time
import multiprocessing

def main():
    print("[TEST] creating engine")
    engine = CoquiEngine(
        use_deepspeed=False,
        language="zh",
        speed=1.0,
    )

    print("[TEST] creating stream")
    stream = TextToAudioStream(
        engine,
        output_device_index=None,
        on_audio_stream_start=lambda: print("[TEST] Audio started"),
        on_audio_stream_stop=lambda: print("[TEST] Audio ended"),
    )

    text = "你好，这是本地中文语音测试。"
    print("[TEST] feeding text")
    stream.feed(text)

    print("[TEST] play_async")
    stream.play_async()

    # 给异步播放留时间
    for i in range(100):
        time.sleep(0.1)

    print("[TEST] finished waiting")

if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()