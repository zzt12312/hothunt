import requests
from typing import Optional, Dict, Any, List
import os


class OpenClawClient:
    def __init__(self, base_url: str = None):
        self.base_url = base_url or os.getenv('OPENCLAW_BASE_URL', 'http://localhost:8000')

    def get_bilibili_video(self, bvid: str) -> Dict[str, Any]:
        """获取B站视频信息"""
        url = f"{self.base_url}/api/v1/bilibili/video"
        try:
            resp = requests.post(url, json={"bvid": bvid}, timeout=30)
            return resp.json()
        except Exception as e:
            return {"code": 1, "message": str(e), "data": None}

    def get_bilibili_subtitle(self, bvid: str) -> Dict[str, Any]:
        """获取B站视频字幕"""
        url = f"{self.base_url}/api/v1/bilibili/subtitle"
        try:
            resp = requests.post(url, json={"bvid": bvid}, timeout=30)
            return resp.json()
        except Exception as e:
            return {"code": 1, "message": str(e), "data": None}

    def get_xhs_hot(self) -> Dict[str, Any]:
        """获取小红书热点"""
        url = f"{self.base_url}/api/v1/xiaohongshu/hot"
        try:
            resp = requests.post(url, json={}, timeout=30)
            return resp.json()
        except Exception as e:
            return {"code": 1, "message": str(e), "data": None}

    def get_xhs_notes(self, keyword: str, limit: int = 10) -> Dict[str, Any]:
        """获取小红书笔记"""
        url = f"{self.base_url}/api/v1/xiaohongshu/search"
        try:
            resp = requests.post(url, json={"keyword": keyword, "limit": limit}, timeout=30)
            return resp.json()
        except Exception as e:
            return {"code": 1, "message": str(e), "data": None}


# 全局实例
openclaw_client = OpenClawClient()