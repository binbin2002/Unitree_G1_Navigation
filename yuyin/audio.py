"""@brief
TTSClient: 用于与文本转语音服务交互的客户端
    功能:给定文本，合成语音并保存为音频文件
    支持功能:
        1. 健康检查 (无需认证)
        2. 语音合成
        3. 查询音色
        4. 密钥管理

"""


import requests

class TTSClient:
    def __init__(self, base_url, api_key=None):
        self.base_url = base_url.rstrip("/") # 去除末尾斜杠，避免双斜杠问题
        self.api_key = api_key

    def _headers(self):
        if self.api_key:
            return {"Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"}
        return {"Content-Type": "application/json"}

    # 1. 健康检查 (无需认证)
    def health(self):
        url = f"{self.base_url}/health"
        resp = requests.get(url)
        return resp.json() if resp.headers.get("Content-Type") == "application/json" else resp.text

    # 2. 语音合成
    def tts(self, text, voice="zh-CN-XiaoxiaoNeural", output_file="output.mp3"):
        url = f"{self.base_url}/tts"
        payload = {"text": text, "voice": voice}
        resp = requests.post(url, headers=self._headers(), json=payload)

        if resp.status_code == 200:
            with open(output_file, "wb") as f:
                f.write(resp.content)
            return f"语音合成成功，已保存为 {output_file}"
        else:
            return {"error": resp.status_code, "message": resp.text}


    # 3. 查询音色
    def voices(self):
        url = f"{self.base_url}/voices"
        resp = requests.get(url, headers=self._headers())
        return resp.json()

    # 4. 密钥管理
    def keys(self, method="GET", key_data=None):
        url = f"{self.base_url}/keys"
        if method == "GET":
            resp = requests.get(url, headers=self._headers())
        elif method == "POST":
            resp = requests.post(url, headers=self._headers(), json=key_data)
        elif method == "DELETE":
            resp = requests.delete(url, headers=self._headers(), json=key_data)
        else:
            raise ValueError("method 必须是 GET / POST / DELETE")
        return resp.json()


if __name__ == "__main__":
    # ⚠️ 替换为实际地址和密钥
    BASE_URL = "http://154.8.136.179:8000/"
    API_KEY = "bca44a04b07e9c954676d37021e22d02"

    client = TTSClient(BASE_URL, API_KEY)

    print("健康检查:", client.health())
    print(client.tts("最后是“挑战杯”竞赛相关区域。“挑战杯”堪称当代大学生科技创新的“奥林匹克”盛会。青年创新创业基地作为“挑战杯”创新成果孵化转化基地，一方面设置展示专区推介创新成果，另一方面打造孵化专区，为“挑战杯”项目团队提供全方位创业指导与扶持，促进优秀科创成果从赛场走向市场应用。", "zh-CN-XiaoxiaoNeural", "yuyin/audio/9.mp3"))
    #print("音色列表:", client.voices())
    #print("已有密钥:", client.keys("GET"))
