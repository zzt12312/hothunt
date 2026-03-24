# backend/app/services/minimax.py
import requests
from typing import Optional, Dict, Any
import os


class MiniMaxClient:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv('MINIMAX_API_KEY')
        self.base_url = "https://api.minimax.chat/v1"

    def chat(
        self,
        prompt: str,
        model: str = "abab6.5s-chat",
        temperature: float = 0.7
    ) -> str:
        """文本对话"""
        url = f"{self.base_url}/text/chatcompletion_v2"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature
        }

        resp = requests.post(url, json=data, headers=headers, timeout=60)
        result = resp.json()

        if 'choices' in result and len(result['choices']) > 0:
            return result['choices'][0]['message']['content']
        else:
            raise Exception(f"MiniMax API error: {result}")

    def generate_summary(self, text: str, style: str = "简洁") -> str:
        """生成摘要"""
        prompt = f"""请用{style}的语言总结以下内容，保留关键信息：

{text}

要求：
1. 字数控制在200字以内
2. 提取核心观点
3. 条理清晰"""
        return self.chat(prompt)

    def analyze_hot(self, hot_list: list) -> str:
        """分析热点"""
        import json
        prompt = f"""请分析以下小红书热搜话题，进行分类总结：

{json.dumps(hot_list, ensure_ascii=False)}

请按以下格式输出：
1. 热门话题分类（美妆/美食/数码/生活/情感等）
2. 近期热点趋势分析
3. 最值得关注的内容（3-5条）

要求：语言简洁，分析专业"""
        return self.chat(prompt)


# 全局实例
minimax_client = MiniMaxClient()