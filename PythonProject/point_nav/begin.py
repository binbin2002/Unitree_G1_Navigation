"""@brief
    功能：播放音频文件的简单脚本
"""

import os
import threading
from playsound import playsound


def play_audio(audio_file):
        def _play():
            abs_path = os.path.abspath(audio_file)
            try:
                playsound(abs_path)  # 阻塞直到播放完成
                print("[播放完成]")
            except Exception as e:
                print(f"[错误] 音频播放失败: {e}")

        t = threading.Thread(target=_play)
        t.start()

if __name__ == "__main__":
    audio_path = "/home/fk/Desktop/HongTu/PythonProject/point_nav/audio/begin.mp3"  # 替换为你的音频文件路径
    play_audio(audio_path)