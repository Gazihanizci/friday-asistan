import os
import yaml
from pathlib import Path
from typing import Dict, Any

class Settings:
    def __init__(self):
        self.workspace_dir = Path(__file__).resolve().parent.parent.parent
        self.config_path = self.workspace_dir / "configs" / "config.yaml"
        self.data_dir = self.workspace_dir / "data"
        self.logs_dir = self.workspace_dir / "logs"

        # Create directories if they do not exist
        self.data_dir.mkdir(exist_ok=True)
        self.logs_dir.mkdir(exist_ok=True)

        self.config = self._load_config()

        # Flattened variables for ease of use
        self.app_name = self.config.get("app", {}).get("name", "FRIDAY")
        self.language = self.config.get("app", {}).get("language", "tr")
        self.version = self.config.get("app", {}).get("version", "0.1.0")

        self.host = self.config.get("server", {}).get("host", "127.0.0.1")
        self.port = self.config.get("server", {}).get("port", 8000)
        self.debug = self.config.get("server", {}).get("debug", True)

        # Replace workspace place holder in DB url
        db_url = self.config.get("database", {}).get("url", "sqlite:///data/friday.db")
        if "sqlite:///data/" in db_url:
            db_path = self.data_dir / "friday.db"
            self.database_url = f"sqlite:///{db_path.as_posix()}"
        else:
            self.database_url = db_url

        self.allowed_permission_level = self.config.get("security", {}).get("allowed_permission_level", "HIGH")
        self.sandbox_enabled = self.config.get("security", {}).get("sandbox_enabled", True)
        self.require_confirmation = self.config.get("security", {}).get("require_confirmation", True)

        self.ai_provider = self.config.get("ai", {}).get("provider", "ollama")
        self.ai_model = self.config.get("ai", {}).get("model", "qwen2.5-coder:7b")
        self.ai_api_url = self.config.get("ai", {}).get("api_url", "http://localhost:11434")
        self.ai_temperature = self.config.get("ai", {}).get("temperature", 0.7)

        self.voice_enabled = self.config.get("voice", {}).get("enabled", False)
        self.whisper_model = self.config.get("voice", {}).get("whisper_model", "base")
        self.tts_voice = self.config.get("voice", {}).get("tts_voice", "tr_TR")

        self.log_level = self.config.get("logging", {}).get("level", "DEBUG")
        self.log_file = self.workspace_dir / self.config.get("logging", {}).get("file_path", "logs/friday.log")

    def _load_config(self) -> Dict[str, Any]:
        if not self.config_path.exists():
            return self._default_config()
        
        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                return yaml.safe_load(f) or self._default_config()
        except Exception:
            return self._default_config()

    def _default_config(self) -> Dict[str, Any]:
        return {
            "app": {"name": "FRIDAY", "language": "tr", "version": "0.1.0"},
            "server": {"host": "127.0.0.1", "port": 8000, "debug": True},
            "database": {"url": "sqlite:///data/friday.db"},
            "security": {"allowed_permission_level": "HIGH", "sandbox_enabled": True, "require_confirmation": True},
            "ai": {"provider": "ollama", "model": "qwen2.5-coder:7b", "api_url": "http://localhost:11434", "temperature": 0.7},
            "voice": {"enabled": False, "whisper_model": "base", "tts_voice": "tr_TR"},
            "logging": {"level": "DEBUG", "file_path": "logs/friday.log"}
        }

settings = Settings()
