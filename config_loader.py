import json
import os
from typing import List, Dict, Optional

class StreamConfig:
    def __init__(self, name: str, url: str, username: str = "", password: str = "", enabled: bool = True):
        self.name = name
        self.url = url
        self.username = username
        self.password = password
        self.enabled = enabled

    @property
    def has_auth(self) -> bool:
        return bool(self.username and self.password)

class WindowConfig:
    def __init__(self, width: int = 640, height: int = 480, fps_display: bool = True):
        self.width = width
        self.height = height
        self.fps_display = fps_display

class AppConfig:
    def __init__(self):
        self.streams: List[StreamConfig] = []
        self.window = WindowConfig()
        self.log_level = "INFO"

    @classmethod
    def from_file(cls, path: str) -> "AppConfig":
        with open(path, "r", encoding="utf-8-sig") as f:
            data = json.load(f)
        
        config = cls()
        
        for s in data.get("streams", []):
            stream = StreamConfig(
                name=s.get("name", "Unknown"),
                url=s.get("url", ""),
                username=s.get("username", ""),
                password=s.get("password", ""),
                enabled=s.get("enabled", True)
            )
            config.streams.append(stream)
        
        win = data.get("window", {})
        config.window = WindowConfig(
            width=win.get("default_width", 640),
            height=win.get("default_height", 480),
            fps_display=win.get("fps_display", True)
        )
        
        log = data.get("logging", {})
        config.log_level = log.get("level", "INFO")
        
        return config

def get_config_path() -> str:
    return os.path.join(os.path.dirname(__file__), "config.json")
